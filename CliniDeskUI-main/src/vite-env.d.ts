/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_APP_NAME: string;
  readonly VITE_APP_VERSION: string;
  readonly VITE_NODE_ENV: string;
  
  // Demo Mode (Development Only)
  readonly VITE_DEMO_MODE: string;
  
  // Keycloak OIDC Configuration
  readonly VITE_KEYCLOAK_URL: string;
  readonly VITE_KEYCLOAK_REALM: string;
  readonly VITE_KEYCLOAK_CLIENT_ID: string;
  
  // Backend API Endpoints
  readonly VITE_FHIR_API_URL: string;
  readonly VITE_MCP_API_URL: string;
  readonly VITE_AI_API_URL: string;
  
  // API Configuration
  readonly VITE_API_BASE_URL: string;
  readonly VITE_WS_URL: string;
  readonly VITE_API_TIMEOUT: string;
  
  // Security
  readonly VITE_ENCRYPTION_KEY: string;
  
  // Feature Flags
  readonly VITE_ENABLE_MOCK_DATA: string;
  readonly VITE_ENABLE_AI_FEATURES: string;
  readonly VITE_DEBUG_MODE: string;
  
  // Monitoring
  readonly VITE_LOGROCKET_APP_ID: string;
  readonly VITE_ENABLE_MONITORING: string;
  
  // Session Configuration
  readonly VITE_SESSION_TIMEOUT: string;
  readonly VITE_SESSION_WARNING_TIME: string;
  
  // SSL/TLS
  readonly VITE_FORCE_HTTPS: string;
  readonly VITE_HSTS_MAX_AGE: string;
  
  // CORS
  readonly VITE_CORS_ORIGIN: string;
  
  // Rate Limiting
  readonly VITE_RATE_LIMIT_REQUESTS: string;
  readonly VITE_RATE_LIMIT_WINDOW: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
