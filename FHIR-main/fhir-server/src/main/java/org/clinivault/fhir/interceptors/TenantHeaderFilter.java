package org.clinivault.fhir.interceptors;

import javax.servlet.*;
import javax.servlet.annotation.WebFilter;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.util.logging.Level;
import java.util.logging.Logger;
import javax.naming.InitialContext;
import javax.naming.NamingException;
import javax.sql.DataSource;

/**
 * TenantHeaderFilter - Multi-tenant request interceptor for IBM FHIR Server
 * 
 * This filter enforces tenant isolation by:
 * 1. Validating the presence of X-TENANT header in all incoming requests
 * 2. Setting the PostgreSQL session variable app.current_tenant for RLS
 * enforcement
 * 3. Optionally validating tenant claim from Keycloak JWT token matches header
 * 
 * Deploy this filter in the IBM FHIR Server web application to enable
 * tenant-aware Row Level Security (RLS) policies in Supabase PostgreSQL.
 * 
 * Configuration:
 * - Requires DataSource JNDI name: jdbc/fhirProxyDataSource (or configure
 * below)
 * - X-TENANT header format: alphanumeric + hyphens/underscores only
 * - Rejects requests without valid tenant header with 400 Bad Request
 * 
 * @author CliniVault Team
 * @version 1.0
 */
@WebFilter(filterName = "TenantHeaderFilter", urlPatterns = { "/fhir-server/api/v4/*" }, asyncSupported = true)
public class TenantHeaderFilter implements Filter {

    private static final Logger LOGGER = Logger.getLogger(TenantHeaderFilter.class.getName());

    // Configuration constants
    private static final String TENANT_HEADER_NAME = "X-TENANT";
    private static final String DATASOURCE_JNDI_NAME = "jdbc/fhirProxyDataSource";
    private static final String TENANT_GUC_NAME = "app.current_tenant";
    private static final String TENANT_REGEX = "^[a-zA-Z0-9_-]{1,64}$";

    // Optional: validate tenant claim from JWT matches header
    private static final boolean VALIDATE_JWT_TENANT = true;
    private static final String JWT_TENANT_CLAIM_HEADER = "X-JWT-Tenant"; // Set by OAuth filter

    private DataSource dataSource;

    @Override
    public void init(FilterConfig filterConfig) throws ServletException {
        LOGGER.info("Initializing TenantHeaderFilter for multi-tenant FHIR server");

        // Lookup DataSource from JNDI
        try {
            InitialContext ctx = new InitialContext();
            dataSource = (DataSource) ctx.lookup(DATASOURCE_JNDI_NAME);
            LOGGER.info("Successfully initialized DataSource: " + DATASOURCE_JNDI_NAME);
        } catch (NamingException e) {
            LOGGER.log(Level.SEVERE, "Failed to lookup DataSource: " + DATASOURCE_JNDI_NAME, e);
            throw new ServletException("DataSource initialization failed", e);
        }

        if (dataSource == null) {
            throw new ServletException("DataSource is null after JNDI lookup");
        }
    }

    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {

        HttpServletRequest httpRequest = (HttpServletRequest) request;
        HttpServletResponse httpResponse = (HttpServletResponse) response;

        // Extract tenant header
        String tenantId = httpRequest.getHeader(TENANT_HEADER_NAME);

        // Validate tenant header presence
        if (tenantId == null || tenantId.trim().isEmpty()) {
            LOGGER.warning("Request rejected: Missing " + TENANT_HEADER_NAME + " header");
            sendError(httpResponse, HttpServletResponse.SC_BAD_REQUEST,
                    "Missing required header: " + TENANT_HEADER_NAME);
            return;
        }

        // Sanitize and validate tenant format
        tenantId = tenantId.trim();
        if (!tenantId.matches(TENANT_REGEX)) {
            LOGGER.warning("Request rejected: Invalid tenant format: " + tenantId);
            sendError(httpResponse, HttpServletResponse.SC_BAD_REQUEST,
                    "Invalid tenant identifier format. Must be alphanumeric with hyphens/underscores (1-64 chars)");
            return;
        }

        // Optional: Validate tenant from JWT token matches header
        if (VALIDATE_JWT_TENANT) {
            String jwtTenant = httpRequest.getHeader(JWT_TENANT_CLAIM_HEADER);
            if (jwtTenant != null && !jwtTenant.trim().isEmpty() && !jwtTenant.equals(tenantId)) {
                LOGGER.warning("Request rejected: Tenant mismatch - Header: " + tenantId + ", JWT: " + jwtTenant);
                sendError(httpResponse, HttpServletResponse.SC_FORBIDDEN,
                        "Tenant header does not match authenticated tenant");
                return;
            }
        }

        // Set PostgreSQL session GUC for RLS enforcement
        Connection conn = null;
        PreparedStatement pstmt = null;
        boolean shouldCloseConnection = false;

        try {
            // Get connection from DataSource
            conn = dataSource.getConnection();
            shouldCloseConnection = true;

            // Set app.current_tenant session variable (local to transaction)
            // Using set_config(..., true) makes it local to current transaction
            String sql = "SELECT set_config(?, ?, true)";
            pstmt = conn.prepareStatement(sql);
            pstmt.setString(1, TENANT_GUC_NAME);
            pstmt.setString(2, tenantId);
            pstmt.execute();

            LOGGER.fine("Set tenant context: " + tenantId + " for request: " +
                    httpRequest.getMethod() + " " + httpRequest.getRequestURI());

            // Store connection in request attribute so FHIR server can reuse it
            // This ensures the same connection (with GUC set) is used for all queries
            httpRequest.setAttribute("fhir.tenant.connection", conn);
            httpRequest.setAttribute("fhir.tenant.id", tenantId);
            shouldCloseConnection = false; // Connection will be managed by FHIR server

        } catch (SQLException e) {
            LOGGER.log(Level.SEVERE, "Failed to set tenant context for: " + tenantId, e);
            sendError(httpResponse, HttpServletResponse.SC_INTERNAL_SERVER_ERROR,
                    "Tenant initialization failed");
            if (conn != null && shouldCloseConnection) {
                try {
                    conn.close();
                } catch (SQLException ex) {
                    LOGGER.log(Level.WARNING, "Failed to close connection after error", ex);
                }
            }
            return;
        } finally {
            if (pstmt != null) {
                try {
                    pstmt.close();
                } catch (SQLException e) {
                    LOGGER.log(Level.WARNING, "Failed to close PreparedStatement", e);
                }
            }
        }

        try {
            // Proceed with request processing
            chain.doFilter(request, response);
        } finally {
            // Clean up connection if still present
            Connection tenantConn = (Connection) httpRequest.getAttribute("fhir.tenant.connection");
            if (tenantConn != null) {
                try {
                    tenantConn.close();
                    LOGGER.fine("Closed tenant connection for: " + tenantId);
                } catch (SQLException e) {
                    LOGGER.log(Level.WARNING, "Failed to close tenant connection", e);
                }
            }
        }
    }

    @Override
    public void destroy() {
        LOGGER.info("Destroying TenantHeaderFilter");
        dataSource = null;
    }

    /**
     * Send JSON error response
     */
    private void sendError(HttpServletResponse response, int status, String message)
            throws IOException {
        response.setStatus(status);
        response.setContentType("application/json");
        response.setCharacterEncoding("UTF-8");

        String jsonError = String.format(
                "{\"resourceType\":\"OperationOutcome\",\"issue\":[{\"severity\":\"error\",\"code\":\"security\"," +
                        "\"diagnostics\":\"%s\"}]}",
                message.replace("\"", "\\\""));

        response.getWriter().write(jsonError);
        response.getWriter().flush();
    }
}
