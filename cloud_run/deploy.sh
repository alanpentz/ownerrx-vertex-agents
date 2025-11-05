#!/bin/bash
#
# Deploy OwnerRx Coaching to Cloud Run
#

set -e  # Exit on error

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "======================================================================"
echo "OwnerRx Coaching - Cloud Run Deployment"
echo "======================================================================"

# Configuration
PROJECT_ID="reflected-gamma-475220-v1"
REGION="us-central1"
SERVICE_NAME="ownerrx-coaching-processor"
IMAGE_NAME="ownerrx-coaching"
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

# Build and push Docker image
echo -e "\n${BLUE}2. Building Docker image...${NC}"
echo "   This may take a few minutes..."

gcloud builds submit --tag "us-central1-docker.pkg.dev/${PROJECT_ID}/gcf-artifacts/${IMAGE_NAME}:latest" \
    --project="${PROJECT_ID}" \
    --region="${REGION}"

if [ $? -ne 0 ]; then
    echo -e "\n${RED}✗ Docker build failed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Docker image built successfully${NC}"

# Deploy to Cloud Run
echo -e "\n${BLUE}3. Deploying to Cloud Run...${NC}"
echo "   Service: $SERVICE_NAME"
echo "   Region: $REGION"
echo ""

gcloud run deploy "$SERVICE_NAME" \
    --image="us-central1-docker.pkg.dev/${PROJECT_ID}/gcf-artifacts/${IMAGE_NAME}:latest" \
    --region="$REGION" \
    --platform=managed \
    --service-account="$SERVICE_ACCOUNT" \
    --memory=1Gi \
    --cpu=1 \
    --timeout=540s \
    --max-instances=10 \
    --min-instances=0 \
    --set-env-vars="GCP_PROJECT=$PROJECT_ID,GCP_LOCATION=$REGION,VERTEX_AI_AGENT_NAME=$AGENT_RESOURCE_NAME,DRIVE_TRANSCRIPTS_FOLDER_ID=$TRANSCRIPTS_FOLDER_ID,DRIVE_PROCESSED_FOLDER_ID=$PROCESSED_FOLDER_ID,DRIVE_LOGS_FOLDER_ID=$LOGS_FOLDER_ID" \
    --allow-unauthenticated \
    --project="$PROJECT_ID"

if [ $? -eq 0 ]; then
    echo -e "\n${GREEN}✓ Deployment successful!${NC}"

    # Get service URL
    SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" --region="$REGION" --project="$PROJECT_ID" --format="value(status.url)")

    echo ""
    echo "======================================================================"
    echo "DEPLOYMENT COMPLETE!"
    echo "======================================================================"
    echo ""
    echo "📝 Service Details:"
    echo "   Name: $SERVICE_NAME"
    echo "   Region: $REGION"
    echo "   URL: $SERVICE_URL"
    echo ""
    echo "🔗 View in Console:"
    echo "   https://console.cloud.google.com/run/detail/$REGION/$SERVICE_NAME?project=$PROJECT_ID"
    echo ""
    echo "✅ Next Steps:"
    echo "   1. Test the service with a sample transcript"
    echo "   2. Upload a transcript to Google Drive to test end-to-end"
    echo "   3. Monitor logs: gcloud run logs read $SERVICE_NAME --region=$REGION"
    echo ""
    echo "💡 Testing Commands:"
    echo "   # Health check:"
    echo "   curl $SERVICE_URL/health"
    echo ""
    echo "   # Process transcript:"
    echo "   curl -X POST $SERVICE_URL \\"
    echo "     -H 'Content-Type: application/json' \\"
    echo "     -d '{\"file_id\":\"FILE_ID\", \"file_name\":\"TestClient_2025-11-03.txt\"}'"
    echo ""
else
    echo -e "\n${RED}✗ Deployment failed${NC}"
    exit 1
fi
