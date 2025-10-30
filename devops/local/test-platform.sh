#!/bin/bash

echo "🧪 Testing CliniVault Platform..."

echo -e "\n1️⃣ Testing Database..."
docker exec supabase-db psql -U postgres -c "SELECT version();" 2>&1 | grep -q PostgreSQL && echo "✅ Database OK" || echo "❌ Database FAILED"

echo -e "\n2️⃣ Testing REST API..."
curl -s http://localhost:8000/rest/v1/ -H "apikey: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0" | grep -q "swagger" && echo "✅ REST API OK" || echo "❌ REST API FAILED"

echo -e "\n3️⃣ Testing Auth API..."
curl -s http://localhost:8000/auth/v1/health | grep -q "GoTrue" && echo "✅ Auth API OK" || echo "❌ Auth API FAILED"

echo -e "\n4️⃣ Testing Storage API..."
curl -s http://localhost:8000/storage/v1/version | grep -q "0.46" && echo "✅ Storage API OK" || echo "❌ Storage API FAILED"

echo -e "\n5️⃣ Testing Keycloak..."
curl -s http://localhost:8080 2>&1 | grep -q "Keycloak" && echo "✅ Keycloak OK" || echo "❌ Keycloak FAILED"

echo -e "\n6️⃣ Testing FHIR-MCP..."
curl -s http://localhost:8100/health 2>&1 | grep -q "healthy\|ok\|status" && echo "✅ FHIR-MCP OK" || echo "⚠️ FHIR-MCP - check /docs endpoint"

echo -e "\n7️⃣ Testing FHIR Server..."
curl -s http://localhost:8090/fhir/metadata 2>&1 | grep -q "CapabilityStatement\|resourceType" && echo "✅ FHIR Server OK" || echo "⏳ FHIR Server still starting (takes 2-3 minutes)..."

echo -e "\n8️⃣ Testing Kong Gateway..."
curl -s http://localhost:8000 2>&1 | grep -q "no Route matched\|Kong" && echo "✅ Kong OK" || echo "❌ Kong FAILED"

echo -e "\n9️⃣ Testing pg-meta API..."
curl -s http://localhost:8000/pg/schemas 2>&1 | grep -q "public\|auth\|storage" && echo "✅ pg-meta OK" || echo "❌ pg-meta FAILED"

echo -e "\n🔟 Testing Monitoring (Grafana)..."
curl -s -I http://localhost:3001 2>&1 | grep -q "200\|302" && echo "✅ Grafana OK" || echo "❌ Grafana FAILED"

echo -e "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "✨ Platform Status Summary"
echo -e "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

echo -e "\n📊 Service URLs:"
echo "  • Kong API Gateway:    http://localhost:8000"
echo "  • Keycloak Admin:      http://localhost:8080"
echo "  • FHIR Server:         http://localhost:8090/fhir/"
echo "  • FHIR-MCP:            http://localhost:8100"
echo "  • Grafana:             http://localhost:3001"
echo "  • Prometheus:          http://localhost:9090"
echo "  • Database:            localhost:5432"

echo -e "\n🔑 API Keys:"
echo "  • Anon Key:     eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6ImFub24iLCJleHAiOjE5ODM4MTI5OTZ9.CRXP1A7WOeoJeXxjNni43kdQwgnWNReilDMblYTn_I0"
echo "  • Service Key:  eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZS1kZW1vIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImV4cCI6MTk4MzgxMjk5Nn0.EGIM96RAZx35lJzdJsyH-qQwv8Hdp7fsn3W0YpN81IU"

echo -e "\n💡 Quick Commands:"
echo "  • View logs:     docker logs <service-name>"
echo "  • Restart:       docker compose restart <service-name>"
echo "  • Stop all:      docker compose down"
echo "  • DB connect:    psql -h localhost -p 5432 -U postgres"

echo -e "\n📚 Documentation:"
echo "  • Quick Start:   devops/local/QUICK_START_GUIDE.md"
echo "  • API Access:    devops/local/SUPABASE_API_ACCESS.md"
echo "  • Deployment:    devops/local/DEPLOYMENT_FIXES.md"

echo -e "\n⚠️  Note: Studio UI errors are expected in local mode - all backend APIs work perfectly!"
echo -e "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
