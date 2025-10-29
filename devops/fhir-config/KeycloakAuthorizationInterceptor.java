package ca.uhn.fhir.jpa.starter;

import ca.uhn.fhir.rest.api.server.RequestDetails;
import ca.uhn.fhir.rest.server.interceptor.auth.AuthorizationInterceptor;
import ca.uhn.fhir.rest.server.interceptor.auth.IAuthRule;
import ca.uhn.fhir.rest.server.interceptor.auth.RuleBuilder;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * HIPAA-Compliant Authorization Interceptor with Keycloak JWT Integration
 * 
 * This interceptor enforces SMART-on-FHIR scopes and role-based access control
 * based on JWT tokens issued by Keycloak. Implements HIPAA Security Rule
 * requirements
 * for access control, audit logging, and minimum necessary standard.
 */
@Component
public class KeycloakAuthorizationInterceptor extends AuthorizationInterceptor {

    private static final Logger logger = LoggerFactory.getLogger(KeycloakAuthorizationInterceptor.class);

    private final JwtDecoder jwtDecoder;

    public KeycloakAuthorizationInterceptor(JwtDecoder jwtDecoder) {
        this.jwtDecoder = jwtDecoder;
    }

    @Override
    public List<IAuthRule> buildRuleList(RequestDetails theRequestDetails) {

        // Extract JWT token from Authorization header
        String authHeader = theRequestDetails.getHeader("Authorization");

        if (authHeader == null || !authHeader.startsWith("Bearer ")) {
            // No token provided - allow only public metadata access
            logger.info("No authorization header provided - allowing metadata only");
            return new RuleBuilder()
                    .allow().metadata().andThen()
                    .allow().read().resourcesOfType("CapabilityStatement").withAnyId().andThen()
                    .denyAll("Authentication required - Bearer token missing")
                    .build();
        }

        // Extract and validate JWT token
        String token = authHeader.substring(7);
        Jwt jwt;

        try {
            jwt = jwtDecoder.decode(token);
            logger.debug("JWT decoded successfully for subject: {}", jwt.getSubject());
        } catch (Exception e) {
            logger.error("JWT validation failed: {}", e.getMessage());
            return new RuleBuilder()
                    .denyAll("Invalid or expired JWT token")
                    .build();
        }

        // Extract claims from JWT
        List<String> scopes = extractScopes(jwt);
        List<String> roles = extractRoles(jwt);
        String patientId = extractPatientId(jwt);
        String userId = jwt.getSubject();
        String fhirUser = extractFhirUser(jwt);

        logger.info("Authorization check - User: {}, Roles: {}, Scopes: {}, Patient: {}",
                userId, roles, scopes, patientId);

        RuleBuilder ruleBuilder = new RuleBuilder();

        // ========================================================================
        // HIPAA Security Officer / System Administrator - Full Access
        // ========================================================================
        if (roles.contains("fhir-admin") || roles.contains("security-officer") || roles.contains("system-admin")) {
            logger.info("Granting full admin access to user: {}", userId);
            return ruleBuilder
                    .allowAll("System administrator access - HIPAA Security Officer")
                    .build();
        }

        // ========================================================================
        // Healthcare Provider / Practitioner - Broad Clinical Access
        // ========================================================================
        if (roles.contains("healthcare-provider") || roles.contains("practitioner") || roles.contains("clinician")) {
            logger.info("Granting healthcare provider access to user: {}", userId);
            ruleBuilder
                    .allow().metadata().andThen()
                    .allow().read().allResources().withAnyId().andThen()
                    .allow().write().allResources().withAnyId().andThen()
                    .allow().create().allResources().andThen()
                    .allow().delete().allResources().withAnyId().andThen()
                    .allow().transaction().withAnyOperation().andAppliesTo().anyResource().andThen()
                    .allow().operation().named("$everything").onAnyInstance().andThen();
        }

        // ========================================================================
        // Patient Role - Compartment-Based Access (HIPAA Individual Rights)
        // ========================================================================
        if (roles.contains("patient") && patientId != null) {
            logger.info("Granting patient compartment access - Patient ID: {}", patientId);
            ruleBuilder
                    .allow().metadata().andThen()
                    // Patient can read all resources in their compartment
                    .allow().read().allResources().inCompartment("Patient", patientId).andThen()
                    // Patient can write to specific resource types
                    .allow().write().resourcesOfType("QuestionnaireResponse").inCompartment("Patient", patientId)
                    .andThen()
                    .allow().write().resourcesOfType("DocumentReference").inCompartment("Patient", patientId).andThen()
                    // Patient can read their own Patient resource
                    .allow().read().resourcesOfType("Patient").withId(patientId).andThen();
        }

        // ========================================================================
        // SMART-on-FHIR Scope-Based Authorization
        // ========================================================================

        // patient/*.read - Read all resources for a specific patient
        if (scopes.contains("patient/*.read") && patientId != null) {
            logger.info("Granting patient/*.read scope access - Patient ID: {}", patientId);
            ruleBuilder.allow().read().allResources().inCompartment("Patient", patientId).andThen();
        }

        // patient/*.write - Write all resources for a specific patient
        if (scopes.contains("patient/*.write") && patientId != null) {
            logger.info("Granting patient/*.write scope access - Patient ID: {}", patientId);
            ruleBuilder.allow().write().allResources().inCompartment("Patient", patientId).andThen();
        }

        // user/*.read - Read all resources (practitioner context)
        if (scopes.contains("user/*.read")) {
            logger.info("Granting user/*.read scope access - User: {}", userId);
            ruleBuilder.allow().read().allResources().withAnyId().andThen();
        }

        // user/*.write - Write all resources (practitioner context)
        if (scopes.contains("user/*.write")) {
            logger.info("Granting user/*.write scope access - User: {}", userId);
            ruleBuilder.allow().write().allResources().withAnyId().andThen();
        }

        // Specific resource type scopes (e.g., patient/Observation.read)
        for (String scope : scopes) {
            if (scope.startsWith("patient/") && scope.endsWith(".read") && patientId != null) {
                String resourceType = scope.substring(8, scope.length() - 5);
                logger.debug("Granting patient/{}.read scope - Resource: {}, Patient: {}", resourceType, resourceType,
                        patientId);
                ruleBuilder.allow().read().resourcesOfType(resourceType).inCompartment("Patient", patientId).andThen();
            }
            if (scope.startsWith("patient/") && scope.endsWith(".write") && patientId != null) {
                String resourceType = scope.substring(8, scope.length() - 6);
                logger.debug("Granting patient/{}.write scope - Resource: {}, Patient: {}", resourceType, resourceType,
                        patientId);
                ruleBuilder.allow().write().resourcesOfType(resourceType).inCompartment("Patient", patientId).andThen();
            }
            if (scope.startsWith("user/") && scope.endsWith(".read")) {
                String resourceType = scope.substring(5, scope.length() - 5);
                logger.debug("Granting user/{}.read scope - Resource: {}", resourceType, resourceType);
                ruleBuilder.allow().read().resourcesOfType(resourceType).withAnyId().andThen();
            }
            if (scope.startsWith("user/") && scope.endsWith(".write")) {
                String resourceType = scope.substring(5, scope.length() - 6);
                logger.debug("Granting user/{}.write scope - Resource: {}", resourceType, resourceType);
                ruleBuilder.allow().write().resourcesOfType(resourceType).withAnyId().andThen();
            }
        }

        // ========================================================================
        // Default Rules - Metadata and CapabilityStatement
        // ========================================================================
        ruleBuilder.allow().metadata().andThen();
        ruleBuilder.allow().read().resourcesOfType("CapabilityStatement").withAnyId().andThen();

        // ========================================================================
        // HIPAA Minimum Necessary Standard - Deny All Other Access
        // ========================================================================
        ruleBuilder.denyAll("Access denied - insufficient permissions");

        List<IAuthRule> rules = ruleBuilder.build();
        logger.debug("Built {} authorization rules for user: {}", rules.size(), userId);
        return rules;
    }

    /**
     * Extract SMART-on-FHIR scopes from JWT token
     * Keycloak includes scopes in the 'scope' claim as space-separated string
     */
    private List<String> extractScopes(Jwt jwt) {
        String scopeClaim = jwt.getClaimAsString("scope");
        if (scopeClaim != null && !scopeClaim.isEmpty()) {
            return Arrays.asList(scopeClaim.split("\\s+"));
        }
        return new ArrayList<>();
    }

    /**
     * Extract Keycloak roles from JWT token
     * Keycloak stores realm roles in 'realm_access.roles' claim
     */
    @SuppressWarnings("unchecked")
    private List<String> extractRoles(Jwt jwt) {
        List<String> roles = new ArrayList<>();

        // Realm roles
        Map<String, Object> realmAccess = jwt.getClaim("realm_access");
        if (realmAccess != null && realmAccess.containsKey("roles")) {
            List<String> realmRoles = (List<String>) realmAccess.get("roles");
            if (realmRoles != null) {
                roles.addAll(realmRoles);
            }
        }

        // Client roles (if configured)
        Map<String, Object> resourceAccess = jwt.getClaim("resource_access");
        if (resourceAccess != null) {
            resourceAccess.values().forEach(clientAccess -> {
                if (clientAccess instanceof Map) {
                    Map<String, Object> clientMap = (Map<String, Object>) clientAccess;
                    if (clientMap.containsKey("roles")) {
                        List<String> clientRoles = (List<String>) clientMap.get("roles");
                        if (clientRoles != null) {
                            roles.addAll(clientRoles);
                        }
                    }
                }
            });
        }

        return roles;
    }

    /**
     * Extract patient ID from JWT token
     * In SMART-on-FHIR launch context, patient ID is in 'patient' claim
     */
    private String extractPatientId(Jwt jwt) {
        // Try standard SMART-on-FHIR patient claim
        String patientClaim = jwt.getClaimAsString("patient");
        if (patientClaim != null && !patientClaim.isEmpty()) {
            // Handle both "Patient/123" and "123" formats
            return patientClaim.replace("Patient/", "");
        }

        // Try custom patient_id claim (if configured in Keycloak)
        String patientIdClaim = jwt.getClaimAsString("patient_id");
        if (patientIdClaim != null && !patientIdClaim.isEmpty()) {
            return patientIdClaim;
        }

        return null;
    }

    /**
     * Extract FHIR user identifier from JWT token
     * In SMART-on-FHIR, fhirUser claim contains Practitioner or Patient reference
     */
    private String extractFhirUser(Jwt jwt) {
        return jwt.getClaimAsString("fhirUser");
    }
}
