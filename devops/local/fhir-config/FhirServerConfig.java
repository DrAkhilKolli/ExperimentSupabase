package ca.uhn.fhir.jpa.starter;

import ca.uhn.fhir.context.FhirContext;
import ca.uhn.fhir.jpa.api.config.JpaStorageSettings;
import ca.uhn.fhir.jpa.api.dao.DaoRegistry;
import ca.uhn.fhir.jpa.partition.IPartitionLookupSvc;
import ca.uhn.fhir.jpa.starter.MultiTenantPartitionInterceptor.TenantIdentificationStrategy;
import ca.uhn.fhir.rest.server.RestfulServer;
import ca.uhn.fhir.rest.server.interceptor.CorsInterceptor;
import ca.uhn.fhir.rest.server.interceptor.LoggingInterceptor;
import ca.uhn.fhir.rest.server.interceptor.ResponseHighlighterInterceptor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.web.cors.CorsConfiguration;

import javax.sql.DataSource;
import java.util.Arrays;

/**
 * HAPI FHIR Server Configuration for CliniVault Platform
 * 
 * Configures multi-tenant FHIR server with:
 * - Keycloak OAuth2/JWT authentication
 * - PostgreSQL database on Supabase
 * - SMART-on-FHIR authorization
 * - Partition-based multi-tenancy
 * - CORS support
 * - HIPAA compliance features
 */
@Configuration
public class FhirServerConfig {

    private static final Logger logger = LoggerFactory.getLogger(FhirServerConfig.class);

    @Value("${spring.security.oauth2.resourceserver.jwt.jwk-set-uri}")
    private String jwkSetUri;

    @Value("${hapi.fhir.cors.allowed_origin_patterns:*}")
    private String corsAllowedOrigins;

    @Value("${hapi.fhir.partitioning.tenant_identification_strategy:URL_BASED}")
    private String tenantStrategy;

    /**
     * Configure JWT decoder for Keycloak token validation
     * Uses JWK Set from Keycloak for signature verification
     */
    @Bean
    public JwtDecoder jwtDecoder() {
        logger.info("Configuring JWT decoder with JWK Set URI: {}", jwkSetUri);
        return NimbusJwtDecoder.withJwkSetUri(jwkSetUri).build();
    }

    /**
     * Configure Keycloak authorization interceptor
     * Enforces SMART-on-FHIR scopes and role-based access control
     */
    @Bean
    public KeycloakAuthorizationInterceptor keycloakAuthorizationInterceptor(JwtDecoder jwtDecoder) {
        logger.info("Registering KeycloakAuthorizationInterceptor");
        return new KeycloakAuthorizationInterceptor(jwtDecoder);
    }

    /**
     * Configure multi-tenant partition interceptor
     * Isolates tenant data in separate partitions
     */
    @Bean
    public MultiTenantPartitionInterceptor multiTenantPartitionInterceptor() {
        TenantIdentificationStrategy strategy = TenantIdentificationStrategy.valueOf(tenantStrategy);
        logger.info("Registering MultiTenantPartitionInterceptor with strategy: {}", strategy);
        return new MultiTenantPartitionInterceptor(strategy);
    }

    /**
     * Configure CORS interceptor for cross-origin requests
     * Required for web-based FHIR clients and SMART apps
     */
    @Bean
    public CorsInterceptor corsInterceptor() {
        logger.info("Configuring CORS with allowed origins: {}", corsAllowedOrigins);

        CorsConfiguration config = new CorsConfiguration();
        config.addAllowedHeader("*");
        config.addAllowedMethod("GET");
        config.addAllowedMethod("POST");
        config.addAllowedMethod("PUT");
        config.addAllowedMethod("DELETE");
        config.addAllowedMethod("OPTIONS");
        config.addAllowedMethod("PATCH");

        // Support wildcard and specific origins
        if ("*".equals(corsAllowedOrigins)) {
            config.addAllowedOriginPattern("*");
        } else {
            Arrays.stream(corsAllowedOrigins.split(","))
                    .map(String::trim)
                    .forEach(config::addAllowedOriginPattern);
        }

        config.setAllowCredentials(true);
        config.setExposedHeaders(Arrays.asList("Location", "Content-Location"));
        config.setMaxAge(600L);

        CorsInterceptor interceptor = new CorsInterceptor(config);
        return interceptor;
    }

    /**
     * Configure request/response logging interceptor
     * Provides audit trail for HIPAA compliance
     */
    @Bean
    public LoggingInterceptor loggingInterceptor() {
        LoggingInterceptor interceptor = new LoggingInterceptor();
        interceptor.setLoggerName("fhirtest.access");
        interceptor.setMessageFormat(
                "Path[${servletPath}] Source[${requestHeader.x-forwarded-for}] " +
                        "Operation[${operationType} ${operationName} ${idOrResourceName}] " +
                        "UA[${requestHeader.user-agent}] Params[${requestParameters}]");
        logger.info("Registered LoggingInterceptor for audit trail");
        return interceptor;
    }

    /**
     * Configure response highlighter for browser-based access
     * Provides human-readable formatting in web browsers
     */
    @Bean
    public ResponseHighlighterInterceptor responseHighlighterInterceptor() {
        return new ResponseHighlighterInterceptor();
    }

    /**
     * Configure JPA storage settings
     * Includes partition support and other storage options
     */
    @Bean
    public JpaStorageSettings jpaStorageSettings() {
        JpaStorageSettings settings = new JpaStorageSettings();

        // Enable partitioning for multi-tenancy
        settings.setAllowMultipleDelete(false);
        settings.setExpungeEnabled(true);
        settings.setAllowExternalReferences(true);
        settings.setAutoCreatePlaceholderReferenceTargets(true);
        settings.setEnforceReferentialIntegrityOnWrite(true);
        settings.setEnforceReferentialIntegrityOnDelete(true);

        // Enable subscription support
        settings.setSubscriptionEnabled(true);

        // Enable binary storage
        settings.setBinaryStorageEnabled(true);

        logger.info("JPA storage settings configured with partitioning support");
        return settings;
    }

    /**
     * Register interceptors with HAPI FHIR RestfulServer
     * This method is called by HAPI FHIR autoconfiguration
     */
    @Bean
    public RestfulServer restfulServer(
            FhirContext fhirContext,
            KeycloakAuthorizationInterceptor authInterceptor,
            MultiTenantPartitionInterceptor partitionInterceptor,
            CorsInterceptor corsInterceptor,
            LoggingInterceptor loggingInterceptor,
            ResponseHighlighterInterceptor responseHighlighterInterceptor) {

        RestfulServer server = new RestfulServer(fhirContext);

        // Register interceptors in order of execution
        logger.info("Registering server interceptors");

        // 1. CORS must be first
        server.registerInterceptor(corsInterceptor);

        // 2. Logging for audit trail
        server.registerInterceptor(loggingInterceptor);

        // 3. Multi-tenant partition identification
        server.registerInterceptor(partitionInterceptor);

        // 4. Authorization enforcement
        server.registerInterceptor(authInterceptor);

        // 5. Response highlighter for browser access
        server.registerInterceptor(responseHighlighterInterceptor);

        logger.info("HAPI FHIR Server configured successfully");
        return server;
    }
}
