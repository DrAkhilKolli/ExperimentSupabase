/**
 * Edge Function: check-fhir-access
 * 
 * Validates Keycloak JWT tokens and checks FHIR access permissions
 * HIPAA-compliant with role-based access control (RBAC)
 * 
 * Environment Variables:
 * - KEYCLOAK_URL: Keycloak realm URL
 * - FHIR_SERVER_URL: HAPI FHIR server URL
 * - JWT_SECRET: JWT secret for validation
 */

import { serve } from 'https://deno.land/std@0.177.0/http/server.ts'
import { create, verify, decode } from 'https://deno.land/x/djwt@v2.9.1/mod.ts'

// HIPAA-compliant roles
const HIPAA_ROLES = {
    FHIR_ADMIN: 'fhir-admin',
    HEALTHCARE_PROVIDER: 'healthcare-provider',
    PATIENT: 'patient',
    SECURITY_OFFICER: 'security-officer',
    PRIVACY_OFFICER: 'privacy-officer'
}

// SMART-on-FHIR scopes
const SMART_SCOPES = [
    'patient/*.read',
    'patient/*.write',
    'user/*.read',
    'user/*.write',
    'fhirUser',
    'launch',
    'launch/patient'
]

interface KeycloakToken {
    sub: string
    email?: string
    name?: string
    realm_access?: {
        roles: string[]
    }
    resource_access?: {
        [key: string]: {
            roles: string[]
        }
    }
    scope?: string
    exp?: number
    iat?: number
}

interface AccessCheckResult {
    allowed: boolean
    user: {
        id: string
        email?: string
        name?: string
        roles: string[]
    }
    fhirAccess: {
        canRead: boolean
        canWrite: boolean
        canAdmin: boolean
    }
    smartScopes: string[]
    message: string
}

/**
 * Validate JWT token from Keycloak
 */
async function validateKeycloakToken(token: string): Promise<KeycloakToken | null> {
    try {
        const keycloakUrl = Deno.env.get('KEYCLOAK_URL') || 'http://keycloak:8080/realms/clini'

        // Fetch Keycloak public keys
        const jwksUrl = `${keycloakUrl}/protocol/openid-connect/certs`
        const jwksResponse = await fetch(jwksUrl)

        if (!jwksResponse.ok) {
            console.error('Failed to fetch JWKS:', jwksResponse.statusText)
            return null
        }

        const jwks = await jwksResponse.json()

        // Decode token to get kid (key ID)
        const [header] = decode(token)
        const kid = (header as any).kid

        // Find matching key
        const key = jwks.keys.find((k: any) => k.kid === kid)
        if (!key) {
            console.error('No matching key found for kid:', kid)
            return null
        }

        // Import key for verification
        const cryptoKey = await crypto.subtle.importKey(
            'jwk',
            key,
            { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' },
            false,
            ['verify']
        )

        // Verify token
        const payload = await verify(token, cryptoKey) as KeycloakToken
        return payload

    } catch (error) {
        console.error('Token validation error:', error)
        return null
    }
}

/**
 * Extract roles from Keycloak token
 */
function extractRoles(token: KeycloakToken): string[] {
    const roles: string[] = []

    // Realm roles
    if (token.realm_access?.roles) {
        roles.push(...token.realm_access.roles)
    }

    // Client roles (fhir-server)
    if (token.resource_access?.['fhir-server']?.roles) {
        roles.push(...token.resource_access['fhir-server'].roles)
    }

    return roles
}

/**
 * Extract SMART scopes from token
 */
function extractSmartScopes(token: KeycloakToken): string[] {
    if (!token.scope) return []

    const scopes = token.scope.split(' ')
    return scopes.filter(scope =>
        SMART_SCOPES.some(smartScope =>
            scope === smartScope || scope.startsWith(smartScope.replace('*', ''))
        )
    )
}

/**
 * Check FHIR access permissions based on roles
 */
function checkFhirAccess(roles: string[]): { canRead: boolean, canWrite: boolean, canAdmin: boolean } {
    const canAdmin = roles.includes(HIPAA_ROLES.FHIR_ADMIN) ||
        roles.includes(HIPAA_ROLES.SECURITY_OFFICER)

    const canWrite = canAdmin ||
        roles.includes(HIPAA_ROLES.HEALTHCARE_PROVIDER) ||
        roles.includes(HIPAA_ROLES.PRIVACY_OFFICER)

    const canRead = canWrite ||
        roles.includes(HIPAA_ROLES.PATIENT)

    return { canRead, canWrite, canAdmin }
}

/**
 * Main handler
 */
serve(async (req: Request) => {
    // CORS headers
    const corsHeaders = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
        'Access-Control-Allow-Methods': 'POST, GET, OPTIONS',
    }

    // Handle preflight
    if (req.method === 'OPTIONS') {
        return new Response('ok', { headers: corsHeaders })
    }

    try {
        // Extract Bearer token
        const authHeader = req.headers.get('Authorization')
        if (!authHeader?.startsWith('Bearer ')) {
            return new Response(
                JSON.stringify({
                    error: 'Missing or invalid Authorization header',
                    message: 'Please provide a valid Bearer token from Keycloak'
                }),
                {
                    status: 401,
                    headers: { ...corsHeaders, 'Content-Type': 'application/json' }
                }
            )
        }

        const token = authHeader.substring(7)

        // Validate token with Keycloak
        const payload = await validateKeycloakToken(token)
        if (!payload) {
            return new Response(
                JSON.stringify({
                    error: 'Invalid token',
                    message: 'Token validation failed. Please obtain a new token from Keycloak.'
                }),
                {
                    status: 401,
                    headers: { ...corsHeaders, 'Content-Type': 'application/json' }
                }
            )
        }

        // Check token expiration
        if (payload.exp && payload.exp < Date.now() / 1000) {
            return new Response(
                JSON.stringify({
                    error: 'Token expired',
                    message: 'Your token has expired. Please obtain a new token from Keycloak.'
                }),
                {
                    status: 401,
                    headers: { ...corsHeaders, 'Content-Type': 'application/json' }
                }
            )
        }

        // Extract roles and scopes
        const roles = extractRoles(payload)
        const smartScopes = extractSmartScopes(payload)
        const fhirAccess = checkFhirAccess(roles)

        // Build response
        const result: AccessCheckResult = {
            allowed: fhirAccess.canRead,
            user: {
                id: payload.sub,
                email: payload.email,
                name: payload.name,
                roles: roles
            },
            fhirAccess,
            smartScopes,
            message: fhirAccess.canRead
                ? 'Access granted to FHIR server'
                : 'Insufficient permissions to access FHIR server'
        }

        return new Response(
            JSON.stringify(result, null, 2),
            {
                status: 200,
                headers: { ...corsHeaders, 'Content-Type': 'application/json' }
            }
        )

    } catch (error) {
        console.error('Error processing request:', error)
        return new Response(
            JSON.stringify({
                error: 'Internal server error',
                message: error.message
            }),
            {
                status: 500,
                headers: { ...corsHeaders, 'Content-Type': 'application/json' }
            }
        )
    }
})
