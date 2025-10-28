"""
Cross-Project Sync Service

Synchronizes data across multiple Supabase projects:
- Keycloak users → App profiles
- FHIR resources → Analytics facts
- App events → Analytics metrics

Supports both webhook-based real-time sync and periodic batch sync.
"""

import asyncio
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import asyncpg
from fastapi import FastAPI, HTTPException, BackgroundTasks, Header
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import httpx
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="CliniVault Cross-Project Sync Service")

# Environment variables
KEYCLOAK_DB_URL = os.getenv("KEYCLOAK_DB_URL")
FHIR_DB_URL = os.getenv("FHIR_DB_URL")
APP_DB_URL = os.getenv("APP_DB_URL")
ANALYTICS_DB_URL = os.getenv("ANALYTICS_DB_URL")
SYNC_INTERVAL = int(os.getenv("SYNC_INTERVAL", "300"))  # 5 minutes
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "change-me")
KEYCLOAK_URL = os.getenv("KEYCLOAK_URL", "http://keycloak:8080")
KEYCLOAK_REALM = os.getenv("KEYCLOAK_REALM", "clini")

# Connection pools
db_pools: Dict[str, asyncpg.Pool] = {}


# ============================================================================
# Models
# ============================================================================

class UserSyncRequest(BaseModel):
    user_id: str = Field(..., description="Keycloak user ID")
    email: str
    username: Optional[str]
    first_name: Optional[str]
    last_name: Optional[str]
    roles: List[str] = []
    user_type: Optional[str] = None  # doctor, nurse, patient, admin
    department: Optional[str] = None
    specialty: Optional[str] = None


class AuthEventRequest(BaseModel):
    user_id: str
    event_type: str  # login, logout, token_refresh, failed_login
    client_id: str
    ip_address: str
    success: bool
    timestamp: Optional[datetime] = None


class FHIRAccessRequest(BaseModel):
    user_id: str
    resource_type: str
    resource_id: str
    operation: str  # READ, CREATE, UPDATE, DELETE
    response_time_ms: int
    success: bool
    timestamp: Optional[datetime] = None


class SyncStatus(BaseModel):
    service: str
    status: str
    last_sync: Optional[datetime]
    records_synced: int
    errors: List[str] = []


# ============================================================================
# Database Connection Management
# ============================================================================

async def init_db_pools():
    """Initialize connection pools for all databases"""
    global db_pools
    
    try:
        db_pools["keycloak"] = await asyncpg.create_pool(
            KEYCLOAK_DB_URL,
            min_size=2,
            max_size=10,
            command_timeout=60
        )
        logger.info("✓ Keycloak DB pool created")
        
        db_pools["fhir"] = await asyncpg.create_pool(
            FHIR_DB_URL,
            min_size=2,
            max_size=10,
            command_timeout=60
        )
        logger.info("✓ FHIR DB pool created")
        
        db_pools["app"] = await asyncpg.create_pool(
            APP_DB_URL,
            min_size=2,
            max_size=10,
            command_timeout=60
        )
        logger.info("✓ App DB pool created")
        
        db_pools["analytics"] = await asyncpg.create_pool(
            ANALYTICS_DB_URL,
            min_size=2,
            max_size=10,
            command_timeout=60
        )
        logger.info("✓ Analytics DB pool created")
        
    except Exception as e:
        logger.error(f"Failed to initialize DB pools: {e}")
        raise


async def close_db_pools():
    """Close all database connection pools"""
    for name, pool in db_pools.items():
        await pool.close()
        logger.info(f"✓ {name} DB pool closed")


# ============================================================================
# User Synchronization (Keycloak → App)
# ============================================================================

async def sync_user_to_app(user_data: UserSyncRequest) -> Dict:
    """Sync user from Keycloak to App database"""
    async with db_pools["app"].acquire() as conn:
        try:
            # Determine user type from roles
            user_type = user_data.user_type
            if not user_type:
                if 'doctor' in user_data.roles:
                    user_type = 'doctor'
                elif 'nurse' in user_data.roles:
                    user_type = 'nurse'
                elif 'patient' in user_data.roles:
                    user_type = 'patient'
                elif 'admin' in user_data.roles:
                    user_type = 'admin'
                else:
                    user_type = 'user'
            
            result = await conn.fetchrow("""
                SELECT profiles.sync_user_from_keycloak($1, $2, $3, $4, $5, $6)
            """, 
                user_data.user_id,
                user_data.email,
                user_data.username,
                user_data.first_name,
                user_data.last_name,
                user_data.roles
            )
            
            logger.info(f"✓ Synced user {user_data.email} to App DB")
            return {"status": "success", "user_id": result[0]}
            
        except Exception as e:
            logger.error(f"Failed to sync user {user_data.email}: {e}")
            raise


async def sync_user_to_analytics(user_data: UserSyncRequest) -> Dict:
    """Sync user from Keycloak to Analytics dimension"""
    async with db_pools["analytics"].acquire() as conn:
        try:
            user_key = await conn.fetchval("""
                SELECT analytics.sync_user_dimension($1, $2, $3, $4, $5)
            """,
                user_data.user_id,
                user_data.email,
                user_data.user_type or 'user',
                user_data.department,
                user_data.specialty
            )
            
            logger.info(f"✓ Synced user {user_data.email} to Analytics DB (key: {user_key})")
            return {"status": "success", "user_key": user_key}
            
        except Exception as e:
            logger.error(f"Failed to sync user {user_data.email} to analytics: {e}")
            raise


# ============================================================================
# Event Synchronization
# ============================================================================

async def load_auth_event(event: AuthEventRequest) -> Dict:
    """Load authentication event to Analytics"""
    async with db_pools["analytics"].acquire() as conn:
        try:
            event_id = await conn.fetchval("""
                SELECT analytics.load_auth_event($1, $2, $3, $4, $5, $6)
            """,
                event.user_id,
                event.event_type,
                event.client_id,
                event.ip_address,
                event.success,
                event.timestamp or datetime.now()
            )
            
            logger.info(f"✓ Loaded auth event {event.event_type} for user {event.user_id}")
            return {"status": "success", "event_id": event_id}
            
        except Exception as e:
            logger.error(f"Failed to load auth event: {e}")
            raise


async def load_fhir_access(access: FHIRAccessRequest) -> Dict:
    """Load FHIR access event to Analytics"""
    async with db_pools["analytics"].acquire() as conn:
        try:
            # Get or create resource dimension
            resource_key = await conn.fetchval("""
                INSERT INTO analytics.dim_fhir_resource (resource_type, resource_id, created_date)
                VALUES ($1, $2, CURRENT_DATE)
                ON CONFLICT (resource_type, resource_id) DO UPDATE
                SET last_sync = NOW()
                RETURNING resource_key
            """, access.resource_type, access.resource_id)
            
            # Get user key
            user_key = await conn.fetchval("""
                SELECT user_key FROM analytics.dim_user WHERE keycloak_user_id = $1
            """, access.user_id)
            
            if not user_key:
                logger.warning(f"User {access.user_id} not found in analytics, skipping FHIR access log")
                return {"status": "skipped", "reason": "user_not_found"}
            
            # Get date key
            timestamp = access.timestamp or datetime.now()
            date_key = await conn.fetchval("""
                SELECT date_key FROM analytics.dim_date WHERE full_date = $1
            """, timestamp.date())
            
            # Insert fact
            access_id = await conn.fetchval("""
                INSERT INTO analytics.fact_fhir_access (
                    date_key, user_key, resource_key, operation, 
                    response_time_ms, success, timestamp
                ) VALUES ($1, $2, $3, $4, $5, $6, $7)
                RETURNING access_id
            """,
                date_key, user_key, resource_key, access.operation,
                access.response_time_ms, access.success, timestamp
            )
            
            logger.info(f"✓ Loaded FHIR access: {access.operation} on {access.resource_type}/{access.resource_id}")
            return {"status": "success", "access_id": access_id}
            
        except Exception as e:
            logger.error(f"Failed to load FHIR access: {e}")
            raise


# ============================================================================
# Batch Synchronization
# ============================================================================

async def batch_sync_users():
    """Batch sync all users from Keycloak to App and Analytics"""
    logger.info("Starting batch user sync...")
    synced = 0
    errors = []
    
    async with db_pools["keycloak"].acquire() as keycloak_conn:
        # Query Keycloak users
        users = await keycloak_conn.fetch("""
            SELECT 
                id,
                email,
                username,
                first_name,
                last_name,
                email_verified
            FROM keycloak.user_entity
            WHERE realm_id = (
                SELECT id FROM keycloak.realm WHERE name = $1
            )
            AND enabled = true
        """, KEYCLOAK_REALM)
        
        for user in users:
            try:
                # Get user roles
                roles = await keycloak_conn.fetch("""
                    SELECT r.name
                    FROM keycloak.user_role_mapping urm
                    JOIN keycloak.keycloak_role r ON urm.role_id = r.id
                    WHERE urm.user_id = $1
                """, user['id'])
                
                role_names = [r['name'] for r in roles]
                
                user_data = UserSyncRequest(
                    user_id=user['id'],
                    email=user['email'],
                    username=user['username'],
                    first_name=user['first_name'],
                    last_name=user['last_name'],
                    roles=role_names
                )
                
                # Sync to App
                await sync_user_to_app(user_data)
                
                # Sync to Analytics
                await sync_user_to_analytics(user_data)
                
                synced += 1
                
            except Exception as e:
                error_msg = f"Failed to sync user {user['email']}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)
    
    logger.info(f"✓ Batch sync completed: {synced} users synced, {len(errors)} errors")
    return {"synced": synced, "errors": errors}


async def batch_sync_fhir_audit():
    """Batch sync FHIR audit logs to Analytics"""
    logger.info("Starting batch FHIR audit sync...")
    synced = 0
    errors = []
    
    # Get last sync time
    async with db_pools["analytics"].acquire() as analytics_conn:
        last_sync = await analytics_conn.fetchval("""
            SELECT MAX(timestamp) FROM analytics.fact_fhir_access
        """)
        
        if not last_sync:
            last_sync = datetime.now() - timedelta(days=1)
    
    async with db_pools["fhir"].acquire() as fhir_conn:
        # Query FHIR audit logs
        audits = await fhir_conn.fetch("""
            SELECT 
                user_id,
                resource_type,
                resource_id,
                operation,
                timestamp,
                details
            FROM fhir.access_audit_log
            WHERE timestamp > $1
            ORDER BY timestamp
            LIMIT 10000
        """, last_sync)
        
        for audit in audits:
            try:
                access = FHIRAccessRequest(
                    user_id=audit['user_id'],
                    resource_type=audit['resource_type'],
                    resource_id=audit['resource_id'],
                    operation=audit['operation'],
                    response_time_ms=0,  # Not tracked in audit log
                    success=True,
                    timestamp=audit['timestamp']
                )
                
                await load_fhir_access(access)
                synced += 1
                
            except Exception as e:
                error_msg = f"Failed to sync FHIR audit {audit['resource_id']}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)
    
    logger.info(f"✓ FHIR audit sync completed: {synced} records synced, {len(errors)} errors")
    return {"synced": synced, "errors": errors}


# ============================================================================
# API Endpoints
# ============================================================================

@app.on_event("startup")
async def startup():
    """Initialize on startup"""
    logger.info("Starting Cross-Project Sync Service...")
    await init_db_pools()
    
    # Start periodic sync tasks
    asyncio.create_task(periodic_sync_task())
    
    logger.info("✓ Service started")


@app.on_event("shutdown")
async def shutdown():
    """Cleanup on shutdown"""
    logger.info("Shutting down...")
    await close_db_pools()


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    status = {
        "status": "healthy",
        "pools": {}
    }
    
    for name, pool in db_pools.items():
        status["pools"][name] = {
            "size": pool.get_size(),
            "free": pool.get_size() - pool.get_idle_size()
        }
    
    return status


@app.post("/sync/user")
async def sync_user_endpoint(
    user: UserSyncRequest,
    authorization: Optional[str] = Header(None)
):
    """Sync a single user to App and Analytics"""
    # Verify webhook secret
    if authorization != f"Bearer {WEBHOOK_SECRET}":
        raise HTTPException(status_code=401, detail="Invalid authorization")
    
    try:
        app_result = await sync_user_to_app(user)
        analytics_result = await sync_user_to_analytics(user)
        
        return {
            "status": "success",
            "app": app_result,
            "analytics": analytics_result
        }
    except Exception as e:
        logger.error(f"User sync failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sync/auth-event")
async def sync_auth_event_endpoint(
    event: AuthEventRequest,
    authorization: Optional[str] = Header(None)
):
    """Log authentication event to Analytics"""
    if authorization != f"Bearer {WEBHOOK_SECRET}":
        raise HTTPException(status_code=401, detail="Invalid authorization")
    
    try:
        result = await load_auth_event(event)
        return result
    except Exception as e:
        logger.error(f"Auth event sync failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sync/fhir-access")
async def sync_fhir_access_endpoint(
    access: FHIRAccessRequest,
    authorization: Optional[str] = Header(None)
):
    """Log FHIR access to Analytics"""
    if authorization != f"Bearer {WEBHOOK_SECRET}":
        raise HTTPException(status_code=401, detail="Invalid authorization")
    
    try:
        result = await load_fhir_access(access)
        return result
    except Exception as e:
        logger.error(f"FHIR access sync failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/sync/batch/users")
async def batch_sync_users_endpoint(
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(None)
):
    """Trigger batch user sync"""
    if authorization != f"Bearer {WEBHOOK_SECRET}":
        raise HTTPException(status_code=401, detail="Invalid authorization")
    
    background_tasks.add_task(batch_sync_users)
    return {"status": "started", "message": "Batch user sync initiated"}


@app.post("/sync/batch/fhir-audit")
async def batch_sync_fhir_endpoint(
    background_tasks: BackgroundTasks,
    authorization: Optional[str] = Header(None)
):
    """Trigger batch FHIR audit sync"""
    if authorization != f"Bearer {WEBHOOK_SECRET}":
        raise HTTPException(status_code=401, detail="Invalid authorization")
    
    background_tasks.add_task(batch_sync_fhir_audit)
    return {"status": "started", "message": "Batch FHIR audit sync initiated"}


@app.get("/sync/status")
async def sync_status():
    """Get sync status for all projects"""
    status = []
    
    # Check app sync
    async with db_pools["app"].acquire() as conn:
        app_count = await conn.fetchval("SELECT COUNT(*) FROM profiles.users")
        app_last_sync = await conn.fetchval("SELECT MAX(updated_at) FROM profiles.users")
        status.append(SyncStatus(
            service="app",
            status="active",
            last_sync=app_last_sync,
            records_synced=app_count
        ))
    
    # Check analytics sync
    async with db_pools["analytics"].acquire() as conn:
        analytics_users = await conn.fetchval("SELECT COUNT(*) FROM analytics.dim_user")
        analytics_events = await conn.fetchval("SELECT COUNT(*) FROM analytics.fact_auth_events")
        analytics_last_sync = await conn.fetchval("SELECT MAX(last_sync) FROM analytics.dim_user")
        status.append(SyncStatus(
            service="analytics",
            status="active",
            last_sync=analytics_last_sync,
            records_synced=analytics_users + analytics_events
        ))
    
    return status


# ============================================================================
# Background Tasks
# ============================================================================

async def periodic_sync_task():
    """Periodic background sync"""
    while True:
        try:
            await asyncio.sleep(SYNC_INTERVAL)
            logger.info("Running periodic sync...")
            
            # Sync users
            await batch_sync_users()
            
            # Sync FHIR audit
            await batch_sync_fhir_audit()
            
            # Refresh analytics metrics
            async with db_pools["analytics"].acquire() as conn:
                await conn.execute("SELECT analytics.refresh_all_metrics()")
            
            logger.info("✓ Periodic sync completed")
            
        except Exception as e:
            logger.error(f"Periodic sync error: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
