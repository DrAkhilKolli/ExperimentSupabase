"""
Keycloak Event Listener - Supabase User Sync Service
This service listens to Keycloak events and syncs users to Supabase auth.users table
"""

import os
import json
import asyncio
import asyncpg
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
import uvicorn

# Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@supabase-db:5432/postgres")
KEYCLOAK_WEBHOOK_SECRET = os.getenv("KEYCLOAK_WEBHOOK_SECRET", "your-webhook-secret")
PORT = int(os.getenv("PORT", "8001"))

app = FastAPI(title="Keycloak-Supabase Sync Service")

# Database connection pool
db_pool: Optional[asyncpg.Pool] = None


class KeycloakEvent(BaseModel):
    """Keycloak event model"""
    type: str
    realmId: str
    userId: str
    time: int
    details: Optional[Dict[str, Any]] = None


class KeycloakUserEvent(BaseModel):
    """Keycloak user event model"""
    userId: str
    username: str
    email: Optional[str] = None
    firstName: Optional[str] = None
    lastName: Optional[str] = None
    emailVerified: bool = False
    enabled: bool = True
    roles: list[str] = []
    attributes: Dict[str, Any] = {}


@app.on_event("startup")
async def startup():
    """Initialize database connection pool"""
    global db_pool
    db_pool = await asyncpg.create_pool(
        DATABASE_URL,
        min_size=2,
        max_size=10,
        command_timeout=60
    )
    print("✓ Database connection pool created")


@app.on_event("shutdown")
async def shutdown():
    """Close database connection pool"""
    global db_pool
    if db_pool:
        await db_pool.close()
    print("✓ Database connection pool closed")


def verify_webhook_secret(authorization: Optional[str]) -> bool:
    """Verify webhook secret from Authorization header"""
    if not authorization:
        return False
    
    # Expected format: "Bearer <secret>"
    parts = authorization.split()
    if len(parts) != 2 or parts[0] != "Bearer":
        return False
    
    return parts[1] == KEYCLOAK_WEBHOOK_SECRET


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "keycloak-sync"}


@app.post("/webhook/keycloak/user-register")
async def handle_user_register(
    event: KeycloakUserEvent,
    authorization: Optional[str] = Header(None)
):
    """Handle Keycloak user registration event"""
    if not verify_webhook_secret(authorization):
        raise HTTPException(status_code=401, detail="Invalid webhook secret")
    
    async with db_pool.acquire() as conn:
        try:
            # Call Supabase sync function
            await conn.execute(
                """
                SELECT auth.handle_keycloak_register($1::jsonb)
                """,
                json.dumps(event.dict())
            )
            
            print(f"✓ User registered: {event.username} ({event.userId})")
            
            return {
                "success": True,
                "message": "User registered successfully",
                "userId": event.userId
            }
        except Exception as e:
            print(f"✗ Error registering user: {e}")
            raise HTTPException(status_code=500, detail=str(e))


@app.post("/webhook/keycloak/user-update")
async def handle_user_update(
    event: KeycloakUserEvent,
    authorization: Optional[str] = Header(None)
):
    """Handle Keycloak user update event"""
    if not verify_webhook_secret(authorization):
        raise HTTPException(status_code=401, detail="Invalid webhook secret")
    
    async with db_pool.acquire() as conn:
        try:
            # Call Supabase sync function
            await conn.execute(
                """
                SELECT auth.handle_keycloak_update($1::jsonb)
                """,
                json.dumps(event.dict())
            )
            
            print(f"✓ User updated: {event.username} ({event.userId})")
            
            return {
                "success": True,
                "message": "User updated successfully",
                "userId": event.userId
            }
        except Exception as e:
            print(f"✗ Error updating user: {e}")
            raise HTTPException(status_code=500, detail=str(e))


@app.post("/webhook/keycloak/user-delete")
async def handle_user_delete(
    userId: str,
    authorization: Optional[str] = Header(None)
):
    """Handle Keycloak user deletion event"""
    if not verify_webhook_secret(authorization):
        raise HTTPException(status_code=401, detail="Invalid webhook secret")
    
    async with db_pool.acquire() as conn:
        try:
            # Call Supabase sync function
            await conn.execute(
                """
                SELECT auth.handle_keycloak_delete($1::text)
                """,
                userId
            )
            
            print(f"✓ User deleted: {userId}")
            
            return {
                "success": True,
                "message": "User deleted successfully",
                "userId": userId
            }
        except Exception as e:
            print(f"✗ Error deleting user: {e}")
            raise HTTPException(status_code=500, detail=str(e))


@app.post("/sync/user/{keycloak_user_id}")
async def manual_sync_user(
    keycloak_user_id: str,
    user_data: KeycloakUserEvent,
    authorization: Optional[str] = Header(None)
):
    """Manually sync a user from Keycloak to Supabase"""
    if not verify_webhook_secret(authorization):
        raise HTTPException(status_code=401, detail="Invalid webhook secret")
    
    async with db_pool.acquire() as conn:
        try:
            # Call Supabase sync function
            user_id = await conn.fetchval(
                """
                SELECT auth.sync_keycloak_user(
                    $1::text,
                    $2::text,
                    $3::text,
                    $4::text,
                    $5::text,
                    $6::boolean,
                    $7::text[],
                    $8::jsonb
                )
                """,
                user_data.userId,
                user_data.email,
                user_data.username,
                user_data.firstName,
                user_data.lastName,
                user_data.emailVerified,
                user_data.roles,
                json.dumps(user_data.attributes)
            )
            
            print(f"✓ User synced: {user_data.username} ({user_id})")
            
            return {
                "success": True,
                "message": "User synced successfully",
                "userId": user_id
            }
        except Exception as e:
            print(f"✗ Error syncing user: {e}")
            raise HTTPException(status_code=500, detail=str(e))


@app.get("/sync/all-users")
async def sync_all_users(authorization: Optional[str] = Header(None)):
    """
    Sync all users from Keycloak to Supabase
    This should be called from an admin endpoint or Keycloak directly
    """
    if not verify_webhook_secret(authorization):
        raise HTTPException(status_code=401, detail="Invalid webhook secret")
    
    # This would typically fetch all users from Keycloak Admin API
    # For now, it's a placeholder
    return {
        "success": True,
        "message": "Full sync should be triggered via Keycloak Admin API",
        "note": "Use the manual_sync_user endpoint for individual users"
    }


if __name__ == "__main__":
    print("Starting Keycloak-Supabase Sync Service...")
    print(f"Listening on port {PORT}")
    uvicorn.run(app, host="0.0.0.0", port=PORT)