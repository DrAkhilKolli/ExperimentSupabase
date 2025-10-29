/**
 * Main Edge Function Router
 * Routes requests to specific edge functions
 */

import { serve } from 'https://deno.land/std@0.177.0/http/server.ts'

serve(async (req: Request) => {
    const url = new URL(req.url)
    const path = url.pathname

    try {
        // Route to specific functions based on path
        if (path.startsWith('/check-fhir-access')) {
            // Import and execute check-fhir-access function
            const checkFhirAccess = await import('../check-fhir-access/index.ts')
            return await checkFhirAccess.default(req)
        } else if (path.startsWith('/fhir-proxy') || path.startsWith('/fhir/')) {
            // Import and execute fhir-proxy function
            const fhirProxy = await import('../fhir-proxy/index.ts')
            return await fhirProxy.default(req)
        } else {
            // Return list of available functions
            return new Response(
                JSON.stringify({
                    service: 'CliniVault Edge Functions',
                    version: '1.0.0',
                    functions: [
                        {
                            name: 'check-fhir-access',
                            path: '/check-fhir-access',
                            description: 'Validate Keycloak JWT and check FHIR access permissions'
                        },
                        {
                            name: 'fhir-proxy',
                            path: '/fhir/*',
                            description: 'Proxy FHIR requests with Keycloak authorization'
                        }
                    ],
                    timestamp: new Date().toISOString()
                }),
                {
                    headers: { 'Content-Type': 'application/json' },
                    status: 200
                }
            )
        }
    } catch (error) {
        console.error('Error routing request:', error)
        return new Response(
            JSON.stringify({
                error: 'Internal server error',
                message: error.message
            }),
            {
                headers: { 'Content-Type': 'application/json' },
                status: 500
            }
        )
    }
})
