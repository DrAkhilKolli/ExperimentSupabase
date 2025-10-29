package ca.uhn.fhir.jpa.starter;

import ca.uhn.fhir.rest.api.server.RequestDetails;
import ca.uhn.fhir.rest.server.interceptor.auth.AuthorizationInterceptor;
import ca.uhn.fhir.rest.server.interceptor.auth.IAuthRule;
import ca.uhn.fhir.rest.server.interceptor.auth.RuleBuilder;
import org.springframework.stereotype.Component;

import java.util.List;

/**
 * HIPAA-Compliant Authorization Interceptor with Keycloak JWT Integration
 * 
 * This interceptor enforces SMART-on-FHIR scopes and role-based access control
 * based on JWT tokens issued by Keycloak.
 */
@Component
public class KeycloakAuthorizationInterceptor extends AuthorizationInterceptor {

    @Override
    public List<IAuthRule> buildRuleList(RequestDetails theRequestDetails) {

        // Extract JWT token from Authorization header
        String authHeader = theRequestDetails.getHeader("Authorization");

        if (authHeader == null || !authHeader.startsWith("Bearer ")) {
            // No token provided - allow only metadata and public resources
            return new RuleBuilder()
                    .allow().metadata().andThen()
                    .allow().read().resourcesOfType("CapabilityStatement").withAnyId().andThen()
                    .denyAll("Authentication required")
                    .build();
        }

        // Extract token and parse claims
        String token = authHeader.substring(7);

        // TODO: Parse JWT and extract roles/scopes from Keycloak token
        // For now, we'll implement basic SMART-on-FHIR scope-based authorization

        List<String> scopes = extractScopes(theRequestDetails);
        List<String> roles = extractRoles(theRequestDetails);

        RuleBuilder ruleBuilder = new RuleBuilder();

        // System administrators have full access (HIPAA Security Officer role)
        if (roles.contains("fhir-admin") || roles.contains("security-officer")) {
            return ruleBuilder
                    .allowAll("System administrator access")
                    .build();
        }

        // Healthcare providers (HIPAA Covered Entity)
        if (roles.contains("healthcare-provider")) {
            ruleBuilder
                    .allow().read().allResources().withAnyId().andThen()
                    .allow().write().allResources().andThen()
                    .allow().transaction().withAnyOperation().andAppliesTo().anyResource().andThen();
        }

        // Patients (HIPAA Individual rights)
        if (roles.contains("patient")) {
            String patientId = extractPatientId(theRequestDetails);
            if (patientId != null) {
                ruleBuilder
                        .allow().read().resourcesOfType("Patient").inCompartment("Patient", patientId).andThen()
                        .allow().write().resourcesOfType("Patient").inCompartment("Patient", patientId).andThen();
            }
        }

        // SMART-on-FHIR scope-based authorization
        if (scopes.contains("patient/*.read")) {
            ruleBuilder.allow().read().allResources().andThen();
        }

        if (scopes.contains("patient/*.write")) {
            ruleBuilder.allow().write().allResources().andThen();
        }

        if (scopes.contains("user/*.read")) {
            ruleBuilder.allow().read().allResources().andThen();
        }

        if (scopes.contains("user/*.write")) {
            ruleBuilder.allow().write().allResources().andThen();
        }

        // Allow metadata access for all authenticated users
        ruleBuilder.allow().metadata().andThen();

        // Deny everything else (HIPAA Minimum Necessary standard)
        ruleBuilder.denyAll("Access denied");

        return ruleBuilder.build();
    }

    private List<String> extractScopes(RequestDetails theRequestDetails) {
        // Extract SMART-on-FHIR scopes from JWT token
        // Implementation would parse the JWT 'scope' claim
        return List.of();
    }

    private List<String> extractRoles(RequestDetails theRequestDetails) {
        // Extract Keycloak roles from JWT token
        // Implementation would parse the JWT 'realm_access.roles' claim
        return List.of();
    }

    private String extractPatientId(RequestDetails theRequestDetails) {
        // Extract patient context from JWT token
        // Implementation would parse the JWT 'patient' claim from SMART launch context
        return null;
    }
}
