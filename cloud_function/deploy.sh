#!/bin/bash
#
# Deploy OwnerRx Coaching Cloud Function
#

set -e  # Exit on error

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "======================================================================"
echo "OwnerRx Coaching Cloud Function - Deployment"
echo "======================================================================"

# Configuration
PROJECT_ID="reflected-gamma-475220-v1"
REGION="us-central1"
FUNCTION_NAME="ownerrx-process-transcript"
ENTRY_POINT="process_drive_file_http"
RUNTIME="python311"
MEMORY="512MB"
TIMEOUT="540s"  # 9 minutes
SERVICE_ACCOUNT="ownerrx-coaching-agent@${PROJECT_ID}.iam.gserviceaccount.com"

# Read configuration from files
echo -e "\n${BLUE}1. Reading configuration...${NC}"
AGENT_RESOURCE_NAME=$(cat ../config/vertex_ai_agent.txt)
DRIVE_CONFIG=$(cat ../config/drive_folders.json)

# Extract Drive folder IDs from JSON
TRANSCRIPTS_FOLDER_ID=$(echo "$DRIVE_CONFIG" | python3 -c "import sys, json; print(json.load(sys.stdin)['transcripts_folder_id'])")
PROCESSED_FOLDER_ID=$(echo "$DRIVE_CONFIG" | python3 -c "import sys, json; print(json.load(sys.stdin)['processed_folder_id'])")
LOGS_FOLDER_ID=$(echo "$DRIVE_CONFIG" | python3 -c "import sys, json; print(json.load(sys.stdin)['logs_folder_id'])")

echo "   ✓ Agent: ${AGENT_RESOURCE_NAME}"
echo "   ✓ Transcripts Folder: ${TRANSCRIPTS_FOLDER_ID}"
echo "   ✓ Processed Folder: ${PROCESSED_FOLDER_ID}"
echo "   ✓ Logs Folder: ${LOGS_FOLDER_ID}"

# Check if function already exists
echo -e "\n${BLUE}2. Checking existing function...${NC}"
if gcloud functions describe "$FUNCTION_NAME" --region="$REGION" --project="$PROJECT_ID" &>/dev/null; then
    echo "   ⚠ Function exists - will update"
    DEPLOY_CMD="update"
else
    echo "   ✓ New function - will create"
    DEPLOY_CMD="deploy"
fi

# Deploy Cloud Function
echo -e "\n${BLUE}3. Deploying Cloud Function...${NC}"
echo "   Function: $FUNCTION_NAME"
echo "   Region: $REGION"
echo "   Runtime: $RUNTIME"
echo "   Memory: $MEMORY"
echo "   Timeout: $TIMEOUT"
echo ""
echo "   This may take 3-5 minutes..."

gcloud functions deploy "$FUNCTION_NAME" \
    --gen2 \
    --region="$REGION" \
    --runtime="$RUNTIME" \
    --source=. \
    --entry-point="$ENTRY_POINT" \
    --trigger-http \
    --allow-unauthenticated \
    --memory="$MEMORY" \
    --timeout="$TIMEOUT" \
    --service-account="$SERVICE_ACCOUNT" \
    --set-env-vars="GCP_PROJECT=$PROJECT_ID,GCP_LOCATION=$REGION,VERTEX_AI_AGENT_NAME=$AGENT_RESOURCE_NAME,DRIVE_TRANSCRIPTS_FOLDER_ID=$TRANSCRIPTS_FOLDER_ID,DRIVE_PROCESSED_FOLDER_ID=$PROCESSED_FOLDER_ID,DRIVE_LOGS_FOLDER_ID=$LOGS_FOLDER_ID" \
    --project="$PROJECT_ID"

if [ $? -eq 0 ]; then
    echo -e "\n${GREEN}✓ Deployment successful!${NC}"

    # Get function URL
    FUNCTION_URL=$(gcloud functions describe "$FUNCTION_NAME" --region="$REGION" --project="$PROJECT_ID" --format="value(serviceConfig.uri)")

    echo ""
    echo "======================================================================"
    echo "DEPLOYMENT COMPLETE!"
    echo "======================================================================"
    echo ""
    echo "📝 Function Details:"
    echo "   Name: $FUNCTION_NAME"
    echo "   Region: $REGION"
    echo "   URL: $FUNCTION_URL"
    echo ""
    echo "🔗 View in Console:"
    echo "   https://console.cloud.google.com/functions/details/$REGION/$FUNCTION_NAME?project=$PROJECT_ID"
    echo ""
    echo "✅ Next Steps:"
    echo "   1. Test the function with a sample transcript"
    echo "   2. Upload a transcript to Google Drive to test end-to-end"
    echo "   3. Monitor function logs: gcloud functions logs read $FUNCTION_NAME --region=$REGION"
    echo ""
    echo "💡 Testing Command:"
    echo "   curl -X POST $FUNCTION_URL \\"
    echo "     -H 'Content-Type: application/json' \\"
    echo "     -d '{\"file_id\":\"FILE_ID\", \"file_name\":\"TestClient_2025-11-03.txt\"}'"
    echo ""
else
    echo -e "\n${RED}✗ Deployment failed${NC}"
    echo ""
    echo "Troubleshooting:"
    echo "   1. Check logs: gcloud functions logs read $FUNCTION_NAME --region=$REGION"
    echo "   2. Verify IAM permissions for service account"
    echo "   3. Ensure all APIs are enabled:"
    echo "      - Cloud Functions API"
    echo "      - Cloud Build API"
    echo "      - Vertex AI API"
    echo "      - Drive API"
    exit 1
fi
