# Keycloak Configuration Guide

## Required Keycloak Settings for CliniDeskUI

### Valid Redirect URIs

In your Keycloak admin console, configure the `CD` client with these redirect URIs:

```
http://localhost:3001/*
http://localhost:3000/*
https://app.docsteth.com/*
```

### Web Origins

Configure allowed web origins:

```
http://localhost:3001
http://localhost:3000
https://app.docsteth.com
```

### Client Configuration

**Client ID:** `CD`  
**Client Protocol:** `openid-connect`  
**Access Type:** `public`  
**Standard Flow Enabled:** `ON`  
**Direct Access Grants Enabled:** `ON`  
**Valid Redirect URIs:** (see above)  
**Web Origins:** (see above)

### CORS Configuration

Ensure Keycloak is configured to allow CORS from:
- `http://localhost:3001` (development)
- `http://localhost:3000` (development)
- `https://app.docsteth.com` (production)

### Realm Settings

**Realm:** `DocSteth`  
**Endpoints:** https://devsecure.docsteth.com/realms/DocSteth

### Testing the Configuration

1. Access the application: `http://localhost:3001`
2. Should redirect to: `https://devsecure.docsteth.com/realms/DocSteth/protocol/openid-connect/auth`
3. After login, redirects back to: `http://localhost:3001/`

### Troubleshooting

**Error: "Invalid parameter: redirect_uri"**
- Solution: Add the redirect URI to Keycloak client configuration
- Make sure wildcards are used: `http://localhost:3001/*`

**Error: "CORS policy"**
- Solution: Add web origin to Keycloak client: `http://localhost:3001`
- Enable CORS in Keycloak realm settings

**Error: "Client not found"**
- Solution: Verify client ID is exactly `CD` (case-sensitive)
- Ensure client is in the `DocSteth` realm

### Current Configuration

Based on your OIDC JSON:

```json
{
  "realm": "DocSteth",
  "auth-server-url": "https://devsecure.docsteth.com/",
  "ssl-required": "external",
  "resource": "CD",
  "public-client": true,
  "confidential-port": 0
}
```

This matches our application configuration. You just need to add the redirect URIs in Keycloak admin console.

### Quick Setup Steps

1. **Login to Keycloak Admin Console:**
   ```
   https://devsecure.docsteth.com/admin
   ```

2. **Navigate to Client Settings:**
   - Select Realm: `DocSteth`
   - Go to: Clients → `CD`

3. **Update Settings:**
   - Valid Redirect URIs: `http://localhost:3001/*`
   - Web Origins: `http://localhost:3001`
   - Click "Save"

4. **Test:**
   - Refresh your application
   - Should redirect to Keycloak login
   - After login, should return to dashboard

### Environment Variables

Ensure your `.env.local` has:

```bash
VITE_DEMO_MODE=false
VITE_KEYCLOAK_URL=https://devsecure.docsteth.com/
VITE_KEYCLOAK_REALM=DocSteth
VITE_KEYCLOAK_CLIENT_ID=CD
```

---

**Note:** After updating Keycloak configuration, no application restart is needed. Just refresh the browser.
