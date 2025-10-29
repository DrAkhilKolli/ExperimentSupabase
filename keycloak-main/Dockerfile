# Multi-stage Dockerfile for Keycloak with Custom Themes
FROM quay.io/keycloak/keycloak:23.0 AS builder

# Enable health and metrics support
ENV KC_HEALTH_ENABLED=true
ENV KC_METRICS_ENABLED=true

# Configure database vendor
ENV KC_DB=postgres

# Copy custom themes
COPY themes/ /opt/keycloak/themes/

# Copy custom providers/extensions (if any)
# COPY providers/*.jar /opt/keycloak/providers/

# Copy realm configuration
COPY realms/ /opt/keycloak/data/import/

# Build optimized Keycloak
RUN /opt/keycloak/bin/kc.sh build \
    --db=postgres \
    --features=token-exchange,admin-fine-grained-authz,declarative-user-profile

# Runtime stage
FROM quay.io/keycloak/keycloak:23.0

LABEL maintainer="CliniVault <devops@clinivault.com>"
LABEL description="Keycloak IAM with CliniVault customizations and SMART-on-FHIR support"

# Copy built artifacts from builder
COPY --from=builder /opt/keycloak/ /opt/keycloak/

WORKDIR /opt/keycloak

# Set environment defaults
ENV KC_DB=postgres
ENV KC_HEALTH_ENABLED=true
ENV KC_METRICS_ENABLED=true
ENV KC_PROXY=edge
ENV KC_HOSTNAME_STRICT=false
ENV KC_HTTP_ENABLED=true
ENV KEYCLOAK_ADMIN=admin
ENV KEYCLOAK_ADMIN_PASSWORD=admin

# Expose ports
EXPOSE 8080 8443 9000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=90s --retries=5 \
    CMD curl -f http://localhost:8080/health/ready || exit 1

# Start Keycloak with auto-import
ENTRYPOINT ["/opt/keycloak/bin/kc.sh"]
CMD ["start", "--optimized", "--import-realm"]
