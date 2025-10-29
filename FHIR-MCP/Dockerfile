FROM python:3.11-slim

WORKDIR /app

# Install system dependencies including curl for healthcheck
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories for logs and bulk operations
RUN mkdir -p /var/log/fhir-mcp /tmp/fhir-bulk/export /tmp/fhir-bulk/import

# Expose the port the app runs on
EXPOSE 8080

# Command to run the application
CMD ["uvicorn", "src.fhir_mcp.main:app", "--host", "0.0.0.0", "--port", "8080"]