#!/bin/bash
# Cleanup script - Remove temporary session/summary documentation files
# Keep only essential user-facing documentation

set -e

echo "Cleaning up temporary documentation files..."

# Files to remove (temporary session summaries and duplicates)
rm -f 100_PERCENT_FHIR_R4B_COMPLETE.md
rm -f CHECKLIST.md
rm -f CODE_ANALYSIS_REPORT.md
rm -f CODE_REVIEW_REPORT.md
rm -f COMPLETE_FEATURES_SUMMARY.md
rm -f COMPLETE_FHIR_R4B_IMPLEMENTATION_PLAN.md
rm -f COMPLETE_SUMMARY.md
rm -f COMPREHENSIVE_REVIEW_REPORT.md
rm -f CRITICAL_FIXES_SUMMARY.md
rm -f DEPLOYMENT_SUMMARY.md
rm -f ELASTICSEARCH_TERMINOLOGY_SETUP.md
rm -f ENV_CONFIG_SUMMARY.md
rm -f ENV_QUICK_REF.md
rm -f FHIR_COVERAGE_100_PERCENT.md
rm -f FHIR_R4B_COMPLETE_IMPLEMENTATION_SESSION_SUMMARY.md
rm -f FINAL_VALIDATION_RESULTS.md
rm -f IMPLEMENTATION_COMPLETE.md
rm -f IMPLEMENTATION_SUMMARY.md
rm -f INTEGRATION_TEST_PLAN.md
rm -f ISSUE_RESOLUTION_SUMMARY.md
rm -f LARGE_TERMINOLOGY_INTEGRATION_GUIDE.md
rm -f MCP_INTEGRATION_TEST_RESULTS.md
rm -f MISSING_OPERATIONS_IMPLEMENTATION.md
rm -f PHASE1_IMPLEMENTATION_PROGRESS.md
rm -f PHASE1_INTEGRATION_COMPLETE.md
rm -f PHASE1_TEST_RESULTS.md
rm -f PHASE2_PHASE3_INTEGRATION_COMPLETE.md
rm -f PHASE_1_PROGRESS.md
rm -f POST_CRITICAL_FIXES_CHECKLIST.md
rm -f PRODUCTION_READINESS_ASSESSMENT.md
rm -f PRODUCTION_READINESS_REVIEW.md
rm -f QUICK_REFERENCE_REVIEW.md
rm -f READY_FOR_COMMIT.md
rm -f SESSION_ACHIEVEMENT_SUMMARY.md
rm -f SESSION_REVIEW_SUMMARY.md
rm -f SESSION_SUMMARY.md
rm -f SUPABASE_TERMINOLOGY_SERVER_GUIDE.md
rm -f TASK2_FIX_SUMMARY.md
rm -f TERMINOLOGY_IMPLEMENTATION_SUMMARY.md
rm -f TERMINOLOGY_INTEGRATION_COMPARISON.md
rm -f TERMINOLOGY_SERVER_QUICKSTART.md
rm -f TERMINOLOGY_SETUP_COMPLETE.md
rm -f TEST_STATUS_SUMMARY.md
rm -f README_NEW_OPERATIONS.md
rm -f CONTEXT_MEMORY_STATUS.md

# Remove temporary test/validation scripts in root
rm -f test_env_config.py
rm -f run_complete_validation.py
rm -f validate_features.py
rm -f validate_fhir_subscriptions.py
rm -f validate_graphql_subscriptions.py
rm -f validate_new_operations.py
rm -f validate_s3_storage.py

# Remove log files
rm -f audit.log
rm -f test-audit.log
rm -f nohup.out

echo "✓ Cleanup complete!"
echo ""
echo "Kept essential documentation:"
echo "  - README.md (main project README)"
echo "  - QUICK_REFERENCE.md (user quick reference)"
echo "  - TESTING_GUIDE.md (testing documentation)"
echo "  - COMPLETE_VALIDATION_GUIDE.md (validation guide)"
echo ""
echo "Kept terminology-specific documentation:"
echo "  - COMPLETE_TERMINOLOGY_SOLUTION.md (architecture)"
echo "  - TERMINOLOGY_QUICK_START.md (quick start guide)"
echo "  - TERMINOLOGY_DATA_DOWNLOAD_GUIDE.md (download instructions)"
echo "  - TERMINOLOGY_QUICK_REFERENCE.md (quick reference)"
echo "  - INGESTION_SCRIPTS_GUIDE.md (ingestion details)"
echo ""
echo "Kept feature guides:"
echo "  - CDS_INTEGRATION_GUIDE.md"
echo "  - FHIR_SUBSCRIPTIONS_GUIDE.md"
echo "  - GRAPHQL_MUTATIONS_GUIDE.md"
echo "  - GRAPHQL_SUBSCRIPTIONS_GUIDE.md"
echo "  - S3_STORAGE_GUIDE.md"
echo "  - SUBSCRIPTION_IMPLEMENTATION_GUIDE.md"
