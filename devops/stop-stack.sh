#!/bin/bash

# CliniVault Stack Stop Script
# This script stops all services gracefully

set -e

echo "🛑 Stopping CliniVault Stack..."

echo "📋 Current running services:"
docker compose ps

echo ""
echo "🔄 Stopping all services..."
docker compose down

echo ""
echo "📊 Checking for remaining containers..."
docker compose ps

echo ""
echo "✅ CliniVault Stack stopped successfully!"
echo ""
echo "💡 To remove all data volumes, run:"
echo "   docker compose down -v"
echo ""
echo "💡 To remove all images, run:"
echo "   docker compose down --rmi all"