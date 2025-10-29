const express = require('express');
const axios = require('axios');
const jwt = require('jsonwebtoken');
const jwksClient = require('jwks-rsa');
const cors = require('cors');

const app = express();
const PORT = process.env.PORT || 9001;

// Environment variables
const KEYCLOAK_URL = process.env.KEYCLOAK_URL || 'http://keycloak:8080/realms/clini';
const FHIR_SERVER_URL = process.env.FHIR_SERVER_URL || 'http://fhir-server:8080/fhir';

// JWKS client for Keycloak public keys
const jwksClientInstance = jwksClient({
    jwksUri: `${KEYCLOAK_URL}/protocol/openid-connect/certs`,
    cache: true,
    cacheMaxAge: 86400000 // 24 hours
});

// Middleware
app.use(cors());
app.use(express.json());

// Get signing key from JWKS
function getKey(header, callback) {
    jwksClientInstance.getSigningKey(header.kid, (err, key) => {
        if (err) {
            console.error('Error getting signing key:', err);
            return callback(err);
        }
        const signingKey = key.getPublicKey();
        callback(null, signingKey);
    });
}

// JWT validation middleware
async function validateJWT(req, res, next) {
    try {
        const authHeader = req.headers.authorization;

        if (!authHeader || !authHeader.startsWith('Bearer ')) {
            return res.status(401).json({ error: 'Missing or invalid authorization header' });
        }

        const token = authHeader.substring(7);

        // Verify JWT
        jwt.verify(token, getKey, {
            algorithms: ['RS256'],
            issuer: KEYCLOAK_URL
        }, (err, decoded) => {
            if (err) {
                console.error('JWT verification failed:', err.message);
                return res.status(401).json({ error: 'Invalid token', details: err.message });
            }

            // Extract user info and roles
            req.user = {
                sub: decoded.sub,
                email: decoded.email,
                name: decoded.name,
                preferred_username: decoded.preferred_username,
                roles: decoded.realm_access?.roles || [],
                resource_access: decoded.resource_access || {},
                scope: decoded.scope || ''
            };

            console.log(`Authenticated user: ${req.user.preferred_username}, Roles: ${req.user.roles.join(', ')}`);
            next();
        });
    } catch (error) {
        console.error('Authentication error:', error);
        res.status(500).json({ error: 'Internal authentication error' });
    }
}

// Health check endpoint
app.get('/health', (req, res) => {
    res.json({
        status: 'healthy',
        service: 'clinivault-functions-proxy',
        keycloak_url: KEYCLOAK_URL,
        fhir_server_url: FHIR_SERVER_URL,
        timestamp: new Date().toISOString()
    });
});

// Check FHIR access endpoint
app.post('/check-fhir-access', validateJWT, async (req, res) => {
    try {
        const { resourceType, operation } = req.body;

        // Check if user has required FHIR roles
        const hasProviderRole = req.user.roles.includes('healthcare-provider');
        const hasFhirAdminRole = req.user.roles.includes('fhir-admin');
        const hasPatientRole = req.user.roles.includes('patient');

        // Check SMART scopes
        const scopes = req.user.scope.split(' ');
        const hasReadScope = scopes.some(s => s.includes('read'));
        const hasWriteScope = scopes.some(s => s.includes('write'));

        // Determine access
        let canRead = false;
        let canWrite = false;

        if (hasFhirAdminRole) {
            canRead = true;
            canWrite = true;
        } else if (hasProviderRole) {
            canRead = hasReadScope;
            canWrite = hasWriteScope;
        } else if (hasPatientRole) {
            canRead = hasReadScope && scopes.includes('patient/*.read');
            canWrite = false; // Patients typically can't write
        }

        res.json({
            user: req.user.preferred_username,
            roles: req.user.roles,
            scopes: scopes,
            resourceType: resourceType || 'any',
            operation: operation || 'any',
            access: {
                canRead,
                canWrite
            },
            message: canRead || canWrite ? 'Access granted' : 'Access denied'
        });
    } catch (error) {
        console.error('Error checking FHIR access:', error);
        res.status(500).json({ error: 'Internal server error' });
    }
});

// FHIR proxy endpoint
app.all('/fhir/*', validateJWT, async (req, res) => {
    try {
        const fhirPath = req.path.replace('/fhir/', '');
        const fhirUrl = `${FHIR_SERVER_URL}/${fhirPath}`;

        console.log(`Proxying ${req.method} ${fhirUrl} for user ${req.user.preferred_username}`);

        // Check write permissions for POST, PUT, PATCH, DELETE
        if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(req.method)) {
            const hasProviderRole = req.user.roles.includes('healthcare-provider');
            const hasFhirAdminRole = req.user.roles.includes('fhir-admin');
            const scopes = req.user.scope.split(' ');
            const hasWriteScope = scopes.some(s => s.includes('write'));

            if (!hasFhirAdminRole && !(hasProviderRole && hasWriteScope)) {
                return res.status(403).json({
                    error: 'Forbidden',
                    message: 'Insufficient permissions for write operation'
                });
            }
        }

        // Forward request to FHIR server
        const response = await axios({
            method: req.method,
            url: fhirUrl,
            headers: {
                'Content-Type': req.headers['content-type'] || 'application/fhir+json',
                'Accept': req.headers['accept'] || 'application/fhir+json'
            },
            data: req.body,
            params: req.query,
            validateStatus: () => true // Accept any status
        });

        // Forward response
        res.status(response.status)
            .set(response.headers)
            .send(response.data);

    } catch (error) {
        console.error('FHIR proxy error:', error.message);
        res.status(500).json({
            error: 'FHIR proxy error',
            message: error.message
        });
    }
});

// Error handler
app.use((err, req, res, next) => {
    console.error('Unhandled error:', err);
    res.status(500).json({
        error: 'Internal server error',
        message: err.message
    });
});

// Start server
app.listen(PORT, '0.0.0.0', () => {
    console.log(`CliniVault Functions Proxy listening on port ${PORT}`);
    console.log(`Keycloak URL: ${KEYCLOAK_URL}`);
    console.log(`FHIR Server URL: ${FHIR_SERVER_URL}`);
});
