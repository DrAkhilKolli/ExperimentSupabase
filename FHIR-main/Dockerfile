# Multi-stage Dockerfile for HAPI FHIR Server
# Stage 1: Build with Maven
FROM maven:3.9-eclipse-temurin-17 AS builder

WORKDIR /build

# Copy Maven wrapper and pom.xml first for better caching
COPY pom.xml .
COPY .mvn .mvn
COPY mvnw .

# Download dependencies (cached layer)
RUN mvn dependency:go-offline -B

# Copy source code
COPY src ./src

# Copy configuration files
COPY devops/fhir-config ./src/main/resources

# Build the application
RUN mvn clean package -DskipTests -B

# Stage 2: Runtime
FROM eclipse-temurin:17-jre

LABEL maintainer="CliniVault <devops@clinivault.com>"
LABEL description="HAPI FHIR R4 Server with Keycloak OAuth2 and Multi-tenancy"

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    bash \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

# Set timezone
ENV TZ=UTC

# Copy built JAR from builder stage
COPY --from=builder /build/target/hapi-fhir-jpaserver-starter-*.jar /app/hapi-fhir-server.jar

# Copy configuration files
COPY --from=builder /build/src/main/resources/application.yml /app/config/application.yml

# Create directories for data and logs
RUN mkdir -p /app/data /app/logs /app/config /app/interceptors

# Create non-root user for security
RUN groupadd -g 1000 fhir && \
    useradd -r -u 1000 -g fhir fhir && \
    chown -R fhir:fhir /app

# Switch to non-root user
USER fhir

# Expose FHIR server port
EXPOSE 8080

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=120s --retries=3 \
    CMD curl -f http://localhost:8080/fhir/metadata || exit 1

# JVM options for production
ENV JAVA_OPTS="-Xms512m -Xmx2048m \
    -XX:+UseG1GC \
    -XX:MaxGCPauseMillis=200 \
    -XX:+HeapDumpOnOutOfMemoryError \
    -XX:HeapDumpPath=/app/logs/heapdump.hprof \
    -Djava.security.egd=file:/dev/./urandom"

# Spring Boot configuration
ENV SPRING_PROFILES_ACTIVE=docker
ENV SPRING_CONFIG_LOCATION=file:/app/config/application.yml

# Start the application
ENTRYPOINT ["sh", "-c", "java $JAVA_OPTS -jar /app/hapi-fhir-server.jar"]
