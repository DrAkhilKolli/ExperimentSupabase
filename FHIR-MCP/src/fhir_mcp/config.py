"""Configuration management for the FHIR-MCP server."""
from typing import Optional, List, Union
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # API Settings
    API_TITLE: str = "FHIR-MCP Server"
    API_DESCRIPTION: str = "FHIR Model Context Protocol (MCP) Server"
    API_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"
    DEBUG: bool = False
    
    # MCP Settings
    MCP_BASE_URL: AnyHttpUrl = AnyHttpUrl("http://localhost:8000")
    
    # FHIR Server
    FHIR_BASE_URL: str = "https://devfhirserver.fhirvault.com/fhir-server/api/v4/"
    FHIR_AUTH_TOKEN: Optional[str] = None
    
    # FHIR Subscription/Webhook Settings
    FHIR_WEBHOOK_SECRET: str = "change-this-webhook-secret"
    FHIR_SUBSCRIPTION_ENABLED: bool = True
    FHIR_SUBSCRIPTION_AUTO_SETUP: bool = True  # Automatically create default subscriptions
    FHIR_SUBSCRIPTION_RESOURCES: List[str] = ["Patient", "Observation", "MedicationRequest", "Encounter"]
    
    # Authentication
    KEYCLOAK_SERVER_URL: str = ""
    KEYCLOAK_REALM: str = ""
    KEYCLOAK_TOKEN_URL: str = ""
    KEYCLOAK_JWKS_URI: str = ""
    KEYCLOAK_CLIENT_ID: str = ""
    KEYCLOAK_CLIENT_SECRET: Optional[str] = None
    JWT_ALGORITHM: str = "RS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60
    
    # CORS Settings
    CORS_ORIGINS: Union[str, List[str]] = ["*"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List[str] = ["*"]
    CORS_ALLOW_HEADERS: List[str] = ["*"]
    
    @field_validator('CORS_ORIGINS', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS_ORIGINS from string or list"""
        if isinstance(v, str):
            # Handle comma-separated string
            return [origin.strip() for origin in v.split(",")]
        return v
    
    # Cache Settings
    SCHEMA_CACHE_SIZE: int = 100
    VALIDATION_CACHE_SIZE: int = 1000
    TOKEN_CACHE_TTL: int = 300  # 5 minutes
    JWKS_CACHE_TTL: int = 3600  # 1 hour
    
    # Terminology Cache Settings
    TERMINOLOGY_CACHE_ENABLED: bool = True
    TERMINOLOGY_L1_CACHE_SIZE: int = 500
    TERMINOLOGY_L1_CACHE_TTL: int = 300  # 5 minutes
    TERMINOLOGY_L2_CACHE_TTL: int = 3600  # 1 hour
    REDIS_URL: Optional[str] = None  # e.g., "redis://localhost:6379/0"
    REDIS_ENABLED: bool = False

    # Context Store Settings
    CONTEXT_STORE_URL: str = "sqlite+aiosqlite:///./context_store.db"
    CONTEXT_STORE_ECHO: bool = False
    CONTEXT_CACHE_TTL_SECONDS: int = 300
    
    # Bulk Operations Settings
    BULK_EXPORT_DIR: str = "/tmp/fhir-bulk/export"
    BULK_IMPORT_DIR: str = "/tmp/fhir-bulk/import"
    BULK_MAX_WORKERS: int = 4
    
    # S3 Storage Settings
    BULK_STORAGE_BACKEND: str = "s3"  # "local" or "s3"
    BULK_S3_BUCKET: Optional[str] = None
    BULK_S3_REGION: Optional[str] = None
    BULK_S3_ACCESS_KEY: Optional[str] = None
    BULK_S3_SECRET_KEY: Optional[str] = None
    BULK_S3_ENDPOINT: Optional[str] = None  # For S3-compatible services (MinIO, etc.)
    BULK_S3_PREFIX: str = "fhir-bulk/"
    BULK_LOCAL_PATH: str = "/tmp/fhir-bulk"
    BULK_ENABLE_ENCRYPTION: bool = True
    
    # CDS Hooks Settings
    CDS_ENABLED: bool = True
    CDS_DEFAULT_RULES_ENABLED: bool = True
    
    # App Settings
    PORT: int = 8080
    AUDIT_LOG_PATH: str = "./audit.log"
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

    def get_cors_origins(self) -> List[str]:
        """Get CORS origins as list, splitting string if needed"""
        if isinstance(self.CORS_ORIGINS, str):
            return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
        return self.CORS_ORIGINS


settings = Settings()
