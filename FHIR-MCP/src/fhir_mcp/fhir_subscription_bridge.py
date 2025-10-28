"""
Integration between FHIR Subscription Manager and GraphQL Subscriptions.

This module bridges IBM FHIR Server webhook events with GraphQL subscriptions,
enabling AI agents to receive real-time updates from the FHIR server.

Flow:
    IBM FHIR Server --> Webhook --> FHIR Subscription Manager --> This Bridge --> GraphQL Subscriptions --> AI Agents
"""

from loguru import logger

from .fhir_subscription_manager import (
    FHIRSubscriptionManager,
    WebhookEvent,
    get_subscription_manager
)

try:
    from .graphql_subscriptions import (
        get_event_broker,
        publish_resource_created,
        publish_resource_updated,
        publish_resource_deleted,
        publish_notification,
        ResourceEventType
    )
    GRAPHQL_SUBSCRIPTIONS_AVAILABLE = True
except ImportError:
    GRAPHQL_SUBSCRIPTIONS_AVAILABLE = False
    logger.warning("GraphQL subscriptions not available, FHIR events will not be forwarded")


async def forward_fhir_event_to_graphql(webhook_event: WebhookEvent):
    """
    Forward a FHIR webhook event to GraphQL subscriptions.
    
    This allows AI agents subscribed via GraphQL to receive real-time
    updates from the IBM FHIR Server.
    
    Args:
        webhook_event: Webhook event from FHIR server
    """
    if not GRAPHQL_SUBSCRIPTIONS_AVAILABLE:
        logger.warning("Cannot forward event: GraphQL subscriptions not available")
        return
    
    try:
        resource_type = webhook_event.resource_type
        resource_id = webhook_event.resource_id
        resource = webhook_event.resource
        
        # Determine GraphQL event type
        if webhook_event.event_type.value == "create":
            await publish_resource_created(
                resource_type=resource_type,
                resource_id=resource_id,
                resource=resource,
                metadata={
                    "source": "fhir_server",
                    "subscription_id": webhook_event.subscription_id,
                    "timestamp": webhook_event.timestamp.isoformat()
                }
            )
            logger.info(f"Forwarded FHIR create event: {resource_type}/{resource_id}")
            
        elif webhook_event.event_type.value == "update":
            await publish_resource_updated(
                resource_type=resource_type,
                resource_id=resource_id,
                resource=resource,
                metadata={
                    "source": "fhir_server",
                    "subscription_id": webhook_event.subscription_id,
                    "timestamp": webhook_event.timestamp.isoformat()
                }
            )
            logger.info(f"Forwarded FHIR update event: {resource_type}/{resource_id}")
            
        elif webhook_event.event_type.value == "delete":
            await publish_resource_deleted(
                resource_type=resource_type,
                resource_id=resource_id,
                metadata={
                    "source": "fhir_server",
                    "subscription_id": webhook_event.subscription_id,
                    "timestamp": webhook_event.timestamp.isoformat()
                }
            )
            logger.info(f"Forwarded FHIR delete event: {resource_type}/{resource_id}")
        
        # Also publish a notification for critical resources
        if resource_type in ["Observation", "AllergyIntolerance", "Condition"]:
            # Check if it's a critical observation
            is_critical = False
            if resource and resource_type == "Observation":
                interpretation = resource.get("interpretation", [])
                if isinstance(interpretation, list):
                    for interp in interpretation:
                        if isinstance(interp, dict):
                            coding = interp.get("coding", [])
                            if any(c.get("code") in ["HH", "LL", "AA", "H", "L"] for c in coding):
                                is_critical = True
                                break
            
            if is_critical or resource_type in ["AllergyIntolerance", "Condition"]:
                await publish_notification(
                    title=f"New {resource_type} from FHIR Server",
                    message=f"{resource_type} {resource_id} was {webhook_event.event_type.value}d on the FHIR server",
                    severity="warning" if is_critical else "info",
                    resource_type=resource_type,
                    resource_id=resource_id,
                    data={
                        "subscription_id": webhook_event.subscription_id,
                        "event_type": webhook_event.event_type.value
                    }
                )
        
    except Exception as e:
        logger.error(f"Error forwarding FHIR event to GraphQL: {e}")
        raise


async def setup_fhir_to_graphql_bridge():
    """
    Set up the bridge between FHIR Subscription Manager and GraphQL subscriptions.
    
    This registers the forwarding callback with the FHIR subscription manager,
    so all FHIR webhook events are automatically forwarded to GraphQL subscribers.
    
    Call this during application startup.
    """
    if not GRAPHQL_SUBSCRIPTIONS_AVAILABLE:
        logger.warning("Cannot setup bridge: GraphQL subscriptions not available")
        return
    
    manager = get_subscription_manager()
    manager.register_event_callback(forward_fhir_event_to_graphql)
    
    logger.info("✅ FHIR-to-GraphQL bridge established")
    logger.info("   IBM FHIR Server events will be forwarded to AI agents via GraphQL subscriptions")


# Convenience function for startup
async def initialize_fhir_subscriptions(
    setup_defaults: bool = True,
    resource_types: list = None
):
    """
    Initialize FHIR subscription system.
    
    This is a convenience function to set up everything needed for
    FHIR event listening during application startup.
    
    Args:
        setup_defaults: Whether to create default subscriptions
        resource_types: List of specific resource types to subscribe to
                       (if None, uses defaults: Patient, Observation, etc.)
    
    Example:
        >>> # In main.py startup event
        >>> await initialize_fhir_subscriptions(
        ...     setup_defaults=True,
        ...     resource_types=["Patient", "Observation"]
        ... )
    """
    logger.info("🚀 Initializing FHIR Subscription System...")
    
    # 1. Set up the bridge to GraphQL subscriptions
    await setup_fhir_to_graphql_bridge()
    
    # 2. Set up default subscriptions if requested
    if setup_defaults:
        manager = get_subscription_manager()
        
        if resource_types:
            # Subscribe to specific resource types
            from .fhir_subscription_manager import (
                FHIRSubscriptionConfig,
                FHIRSubscriptionChannel,
                ChannelType
            )
            
            for resource_type in resource_types:
                try:
                    config = FHIRSubscriptionConfig(
                        resource_type=resource_type,
                        criteria=f"{resource_type}?_lastUpdated=gt2024-01-01",
                        reason=f"Real-time monitoring of {resource_type} resources",
                        channel=FHIRSubscriptionChannel(
                            type=ChannelType.REST_HOOK,
                            endpoint=f"{manager.base_url}/api/v1/fhir-webhooks/{resource_type.lower()}"
                        )
                    )
                    await manager.create_subscription(config)
                    logger.info(f"✅ Created subscription for {resource_type}")
                except Exception as e:
                    logger.error(f"❌ Failed to create subscription for {resource_type}: {e}")
        else:
            # Use default subscriptions
            try:
                await manager.setup_default_subscriptions()
                logger.info("✅ Default subscriptions created")
            except Exception as e:
                logger.error(f"❌ Failed to create default subscriptions: {e}")
    
    logger.info("✅ FHIR Subscription System initialized")
    logger.info(f"   Webhook endpoint: {get_subscription_manager().base_url}/api/v1/fhir-webhooks/{{resource_type}}")
