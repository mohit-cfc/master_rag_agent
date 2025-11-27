#!/bin/bash

# Deployment script for Master RAG Agent to Google Cloud Run
# This script builds and deploys the agent as a containerized service

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_success() {
    echo -e "${BLUE}[SUCCESS]${NC} $1"
}

# Banner
echo ""
echo "╔═══════════════════════════════════════════════════════════╗"
echo "║     Master RAG Agent - Cloud Run Deployment             ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""

# Check if required environment variables are set
if [ -z "$GOOGLE_CLOUD_PROJECT" ]; then
    print_error "GOOGLE_CLOUD_PROJECT environment variable is not set"
    echo "Please set it using: export GOOGLE_CLOUD_PROJECT=your-project-id"
    exit 1
fi

if [ -z "$GOOGLE_CLOUD_LOCATION" ]; then
    print_warning "GOOGLE_CLOUD_LOCATION not set, defaulting to us-central1"
    GOOGLE_CLOUD_LOCATION="us-central1"
fi

# Configuration
PROJECT_ID=$GOOGLE_CLOUD_PROJECT
REGION=$GOOGLE_CLOUD_LOCATION
SERVICE_NAME="master-rag-agent"
IMAGE_NAME="gcr.io/${PROJECT_ID}/${SERVICE_NAME}"
MEMORY="2Gi"  # Increased memory for multi-agent system
CPU="2"       # Increased CPU for better performance
MAX_INSTANCES="10"
MIN_INSTANCES="0"
TIMEOUT="600s"  # 10 minutes timeout for long-running operations

print_info "Deployment Configuration:"
echo "  Project ID: $PROJECT_ID"
echo "  Region: $REGION"
echo "  Service Name: $SERVICE_NAME"
echo "  Memory: $MEMORY"
echo "  CPU: $CPU"
echo "  Timeout: $TIMEOUT"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    print_error "gcloud CLI is not installed"
    echo "Please install it from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# Check if user is authenticated
print_info "Checking authentication..."
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q .; then
    print_error "Not authenticated with gcloud"
    echo "Please run: gcloud auth login"
    exit 1
fi
print_success "Authenticated"

# Set the project
print_info "Setting active project..."
gcloud config set project $PROJECT_ID

# Enable required APIs
print_info "Enabling required GCP APIs..."
gcloud services enable \
    cloudbuild.googleapis.com \
    run.googleapis.com \
    artifactregistry.googleapis.com \
    aiplatform.googleapis.com \
    containerregistry.googleapis.com

print_success "APIs enabled"

# Build the container image
print_info "Building container image..."
print_warning "This may take several minutes..."
echo ""

# Get the directory of this script
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

gcloud builds submit \
    --tag $IMAGE_NAME \
    --project $PROJECT_ID \
    --timeout=20m \
    $SCRIPT_DIR

if [ $? -ne 0 ]; then
    print_error "Failed to build container image"
    exit 1
fi

print_success "Container image built successfully: $IMAGE_NAME"
echo ""

# Deploy to Cloud Run
print_info "Deploying to Cloud Run..."

gcloud run deploy $SERVICE_NAME \
    --image $IMAGE_NAME \
    --platform managed \
    --region $REGION \
    --memory $MEMORY \
    --cpu $CPU \
    --timeout $TIMEOUT \
    --max-instances $MAX_INSTANCES \
    --min-instances $MIN_INSTANCES \
    --set-env-vars "GOOGLE_CLOUD_PROJECT=${PROJECT_ID},GOOGLE_CLOUD_LOCATION=${REGION}" \
    --allow-unauthenticated \
    --project $PROJECT_ID

if [ $? -ne 0 ]; then
    print_error "Failed to deploy to Cloud Run"
    exit 1
fi

# Get the service URL
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME \
    --platform managed \
    --region $REGION \
    --project $PROJECT_ID \
    --format 'value(status.url)')

echo ""
echo "╔═══════════════════════════════════════════════════════════╗"
echo "║              🎉 DEPLOYMENT SUCCESSFUL! 🎉                ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""
print_success "Service URL: $SERVICE_URL"
echo ""

# Print usage instructions
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📋 USAGE INSTRUCTIONS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1️⃣  Health Check:"
echo "   curl $SERVICE_URL/health"
echo ""
echo "2️⃣  Create Admin Session:"
echo "   curl -X POST $SERVICE_URL/session \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"user_id\": \"admin1\", \"user_role\": \"admin\"}'"
echo ""
echo "3️⃣  Create User Session:"
echo "   curl -X POST $SERVICE_URL/session \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -d '{\"user_id\": \"user1\", \"user_role\": \"user\"}'"
echo ""
echo "4️⃣  Query as Admin (full access):"
echo "   curl -X POST $SERVICE_URL/query \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -H 'Authorization: Bearer YOUR_ADMIN_TOKEN' \\"
echo "     -d '{\"query\": \"Create a new corpus called test_corpus\"}'"
echo ""
echo "5️⃣  Query as User (query-only):"
echo "   curl -X POST $SERVICE_URL/query \\"
echo "     -H 'Content-Type: application/json' \\"
echo "     -H 'Authorization: Bearer YOUR_USER_TOKEN' \\"
echo "     -d '{\"query\": \"What is in the documents?\"}'"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔍 MONITORING & DEBUGGING"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📊 View logs (live):"
echo "   gcloud run services logs tail $SERVICE_NAME --region $REGION --project $PROJECT_ID"
echo ""
echo "📜 View recent logs:"
echo "   gcloud run services logs read $SERVICE_NAME --region $REGION --project $PROJECT_ID --limit=100"
echo ""
echo "🔧 Redeploy after changes:"
echo "   cd $(dirname $SCRIPT_DIR)"
echo "   ./master_rag_agent/deploy.sh"
echo ""
echo "🗑️  Delete service:"
echo "   gcloud run services delete $SERVICE_NAME --region $REGION --project $PROJECT_ID"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📚 ROLE-BASED ACCESS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🔐 ADMIN Role:"
echo "   ✅ Create/delete corpora"
echo "   ✅ Add/delete documents"
echo "   ✅ List corpora"
echo "   ✅ Query documents"
echo ""
echo "👤 USER Role:"
echo "   ✅ Query documents only"
echo "   ❌ Cannot create/delete/list corpora"
echo "   ❌ Cannot add/delete documents"
echo ""
print_success "Deployment complete! 🚀"
echo ""

