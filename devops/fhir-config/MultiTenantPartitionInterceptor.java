package ca.uhn.fhir.jpa.starter;

import ca.uhn.fhir.interceptor.api.Hook;
import ca.uhn.fhir.interceptor.api.Interceptor;
import ca.uhn.fhir.interceptor.api.Pointcut;
import ca.uhn.fhir.interceptor.model.RequestPartitionId;
import ca.uhn.fhir.rest.api.server.RequestDetails;
import ca.uhn.fhir.rest.server.exceptions.AuthenticationException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

import javax.servlet.http.HttpServletRequest;

/**
 * Multi-Tenant Partition Interceptor for HAPI FHIR Server
 * 
 * Supports two tenant identification strategies:
 * 1. URL-based: /fhir/{tenantId}/Patient/123
 * 2. Header-based: X-Tenant-ID header
 * 
 * Each tenant's data is isolated in a separate partition for data segregation.
 */
@Component
@Interceptor
public class MultiTenantPartitionInterceptor {

    private static final Logger logger = LoggerFactory.getLogger(MultiTenantPartitionInterceptor.class);

    private static final String TENANT_HEADER_NAME = "X-Tenant-ID";
    private static final String DEFAULT_PARTITION_NAME = "DEFAULT";

    // Tenant identification strategy: URL_BASED or HEADER_BASED
    private final TenantIdentificationStrategy strategy;

    public MultiTenantPartitionInterceptor() {
        // Default to URL-based strategy - can be configured via environment variable
        String strategyEnv = System.getenv("HAPI_FHIR_TENANT_STRATEGY");
        this.strategy = (strategyEnv != null && strategyEnv.equals("HEADER_BASED"))
                ? TenantIdentificationStrategy.HEADER_BASED
                : TenantIdentificationStrategy.URL_BASED;

        logger.info("MultiTenantPartitionInterceptor initialized with strategy: {}", strategy);
    }

    public MultiTenantPartitionInterceptor(TenantIdentificationStrategy strategy) {
        this.strategy = strategy;
        logger.info("MultiTenantPartitionInterceptor initialized with strategy: {}", strategy);
    }

    /**
     * Identify and set the tenant partition for incoming requests
     * This hook is invoked before FHIR request processing begins
     */
    @Hook(Pointcut.STORAGE_PARTITION_IDENTIFY_CREATE)
    public RequestPartitionId identifyPartitionForCreate(RequestDetails theRequestDetails) {
        return identifyPartition(theRequestDetails, "CREATE");
    }

    @Hook(Pointcut.STORAGE_PARTITION_IDENTIFY_READ)
    public RequestPartitionId identifyPartitionForRead(RequestDetails theRequestDetails) {
        return identifyPartition(theRequestDetails, "READ");
    }

    /**
     * Core tenant identification logic
     */
    private RequestPartitionId identifyPartition(RequestDetails theRequestDetails, String operation) {
        String tenantId = null;

        try {
            if (strategy == TenantIdentificationStrategy.URL_BASED) {
                tenantId = extractTenantFromUrl(theRequestDetails);
            } else {
                tenantId = extractTenantFromHeader(theRequestDetails);
            }

            // If no tenant identified, use default partition
            if (tenantId == null || tenantId.isEmpty()) {
                logger.debug("{} operation - Using DEFAULT partition (no tenant identified)", operation);
                return RequestPartitionId.fromPartitionName(DEFAULT_PARTITION_NAME);
            }

            // Validate tenant ID format (alphanumeric and hyphens only)
            if (!isValidTenantId(tenantId)) {
                logger.warn("Invalid tenant ID format: {}", tenantId);
                throw new AuthenticationException("Invalid tenant identifier format");
            }

            logger.debug("{} operation - Using tenant partition: {}", operation, tenantId);
            return RequestPartitionId.fromPartitionName(tenantId);

        } catch (Exception e) {
            logger.error("Error identifying tenant partition: {}", e.getMessage(), e);
            // Fail securely - don't allow access if tenant cannot be determined
            throw new AuthenticationException("Failed to identify tenant: " + e.getMessage());
        }
    }

    /**
     * Extract tenant ID from URL path
     * Expects format: /fhir/{tenantId}/ResourceType/id
     * Example: /fhir/tenant-a/Patient/123
     */
    private String extractTenantFromUrl(RequestDetails theRequestDetails) {
        String requestPath = theRequestDetails.getRequestPath();

        if (requestPath == null || requestPath.isEmpty()) {
            return null;
        }

        // Remove leading slash
        if (requestPath.startsWith("/")) {
            requestPath = requestPath.substring(1);
        }

        // Split path into segments
        String[] pathSegments = requestPath.split("/");

        // Expected format: fhir/{tenantId}/...
        // If path starts with "fhir", tenant is second segment
        if (pathSegments.length >= 2 && "fhir".equals(pathSegments[0])) {
            String tenantId = pathSegments[1];
            logger.trace("Extracted tenant from URL: {}", tenantId);
            return tenantId;
        }

        // Alternative format: {tenantId}/ResourceType/...
        // If first segment is not a known FHIR resource type, treat as tenant
        if (pathSegments.length >= 1 && !isFhirResourceType(pathSegments[0])) {
            String tenantId = pathSegments[0];
            logger.trace("Extracted tenant from URL (alternative format): {}", tenantId);
            return tenantId;
        }

        return null;
    }

    /**
     * Extract tenant ID from HTTP header
     * Uses X-Tenant-ID header by default
     */
    private String extractTenantFromHeader(RequestDetails theRequestDetails) {
        String tenantId = theRequestDetails.getHeader(TENANT_HEADER_NAME);

        if (tenantId != null && !tenantId.isEmpty()) {
            logger.trace("Extracted tenant from header {}: {}", TENANT_HEADER_NAME, tenantId);
        }

        return tenantId;
    }

    /**
     * Validate tenant ID format
     * Allow alphanumeric characters, hyphens, and underscores
     */
    private boolean isValidTenantId(String tenantId) {
        if (tenantId == null || tenantId.isEmpty()) {
            return false;
        }

        // Tenant ID must be 1-50 characters, alphanumeric with hyphens/underscores
        return tenantId.matches("^[a-zA-Z0-9_-]{1,50}$");
    }

    /**
     * Check if a path segment is a FHIR resource type
     * This helps distinguish tenant IDs from resource types in URL parsing
     */
    private boolean isFhirResourceType(String segment) {
        // Common FHIR R4 resource types (not exhaustive)
        String[] resourceTypes = {
                "Patient", "Practitioner", "Observation", "Condition", "Encounter",
                "MedicationRequest", "Procedure", "DiagnosticReport", "AllergyIntolerance",
                "Organization", "Location", "Device", "Medication", "Immunization",
                "CarePlan", "Goal", "ServiceRequest", "Appointment", "Slot",
                "Schedule", "DocumentReference", "Binary", "Bundle", "CapabilityStatement",
                "metadata", "$", "_history"
        };

        for (String resourceType : resourceTypes) {
            if (resourceType.equalsIgnoreCase(segment)) {
                return true;
            }
        }

        // Check if it starts with $ (operation) or _ (metadata)
        return segment.startsWith("$") || segment.startsWith("_");
    }

    /**
     * Tenant identification strategy enum
     */
    public enum TenantIdentificationStrategy {
        URL_BASED,
        HEADER_BASED
    }
}
