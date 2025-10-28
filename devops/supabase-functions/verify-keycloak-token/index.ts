// Supabase Edge Function: Verify Keycloak JWT
// This example shows how to verify Keycloak JWTs using JWKS
// Deploy: supabase functions deploy verify-keycloak-token

import { serve } from "https://deno.land/std@0.168.0/http/server.ts"
import { create, verify, decode } from "https://deno.land/x/djwt@v2.8/mod.ts"
import { createRemoteJWKSet, jwtVerify } from "https://deno.land/x/jose@v4.11.0/index.ts"

// Configuration
const KEYCLOAK_URL = Deno.env.get("KEYCLOAK_URL") || "http://keycloak:8080"
const KEYCLOAK_REALM = Deno.env.get("KEYCLOAK_REALM") || "clini"
const JWKS_URL = `${KEYCLOAK_URL}/realms/${KEYCLOAK_REALM}/protocol/openid-connect/certs`

// Cache for JWKS
let jwksCache: any = null
let jwksCacheTime = 0
const JWKS_CACHE_TTL = 3600000 // 1 hour

interface KeycloakToken {
    sub: string
    email?: string
    preferred_username?: string
    realm_access?: {
        roles: string[]
    }
    fhir_patient?: string
    exp: number
    iat: number
    iss: string
}

async function getJWKS() {
    const now = Date.now()

    // Return cached JWKS if still valid
    if (jwksCache && (now - jwksCacheTime) < JWKS_CACHE_TTL) {
        return jwksCache
    }

    // Fetch new JWKS
    console.log("Fetching JWKS from:", JWKS_URL)
    const response = await fetch(JWKS_URL)

    if (!response.ok) {
        throw new Error(`Failed to fetch JWKS: ${response.statusText}`)
    }

    jwksCache = await response.json()
    jwksCacheTime = now

    return jwksCache
}

async function verifyKeycloakToken(token: string): Promise<KeycloakToken> {
    try {
        // Get JWKS
        const JWKS = createRemoteJWKSet(new URL(JWKS_URL))

        // Verify token
        const { payload } = await jwtVerify(token, JWKS, {
            issuer: `${KEYCLOAK_URL}/realms/${KEYCLOAK_REALM}`,
            audience: "authenticated", // or your specific client ID
        })

        return payload as KeycloakToken
    } catch (error) {
        console.error("Token verification failed:", error)
        throw new Error(`Invalid token: ${error.message}`)
    }
}

function extractToken(authHeader: string | null): string | null {
    if (!authHeader) return null

    const parts = authHeader.split(" ")
    if (parts.length !== 2 || parts[0] !== "Bearer") {
        return null
    }

    return parts[1]
}

serve(async (req) => {
    // CORS headers
    const corsHeaders = {
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
    }

    // Handle CORS preflight
    if (req.method === "OPTIONS") {
        return new Response("ok", { headers: corsHeaders })
    }

    try {
        // Extract token from Authorization header
        const authHeader = req.headers.get("Authorization")
        const token = extractToken(authHeader)

        if (!token) {
            return new Response(
                JSON.stringify({ error: "Missing or invalid Authorization header" }),
                {
                    status: 401,
                    headers: { ...corsHeaders, "Content-Type": "application/json" },
                }
            )
        }

        // Verify token
        const payload = await verifyKeycloakToken(token)

        // Extract roles
        const roles = payload.realm_access?.roles || []

        // Build response
        const response = {
            valid: true,
            user: {
                id: payload.sub,
                email: payload.email,
                username: payload.preferred_username,
                roles: roles,
                fhir_patient_id: payload.fhir_patient,
            },
            token_info: {
                issued_at: new Date(payload.iat * 1000).toISOString(),
                expires_at: new Date(payload.exp * 1000).toISOString(),
                issuer: payload.iss,
            },
        }

        return new Response(JSON.stringify(response), {
            headers: { ...corsHeaders, "Content-Type": "application/json" },
        })
    } catch (error) {
        console.error("Error:", error)

        return new Response(
            JSON.stringify({
                error: error.message || "Token verification failed",
                valid: false,
            }),
            {
                status: 401,
                headers: { ...corsHeaders, "Content-Type": "application/json" },
            }
        )
    }
})

/* Example Usage:

  // From frontend
  const response = await fetch('http://localhost:54321/functions/v1/verify-keycloak-token', {
    headers: {
      'Authorization': `Bearer ${keycloakToken}`
    }
  })
  
  const data = await response.json()
  console.log('Token valid:', data.valid)
  console.log('User roles:', data.user.roles)

*/