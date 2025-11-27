#!/bin/bash

# Test script for Authorization System
# Tests both USER and ADMIN roles locally

set -e

echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║     Master RAG Agent - Authorization Test               ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if we're in the right directory and navigate to parent if needed
if [ -f "agent.py" ]; then
    # We're inside master_rag_agent, go to parent
    echo -e "${YELLOW}ℹ️  Detected we're inside master_rag_agent directory${NC}"
    echo -e "${YELLOW}ℹ️  Changing to parent directory for adk web...${NC}"
    cd ..
fi

# Verify we can see master_rag_agent
if [ ! -d "master_rag_agent" ]; then
    echo -e "${RED}❌ Error: master_rag_agent directory not found${NC}"
    echo "Please run this script from:"
    echo "  1. The master_rag_agent directory itself, OR"
    echo "  2. The parent directory containing master_rag_agent"
    exit 1
fi

echo -e "${GREEN}✓${NC} Found master_rag_agent directory"
echo ""

echo -e "${BLUE}📋 Test Options:${NC}"
echo ""
echo "  1. Test as USER (read-only) - Port 8000"
echo "  2. Test as ADMIN (full access) - Port 8001"
echo "  3. Run both simultaneously (Port 8000 and 8001)"
echo "  4. Show current environment"
echo "  5. Exit"
echo ""

read -p "Choice [1-5]: " choice

case $choice in
    1)
        echo ""
        echo -e "${GREEN}🚀 Starting agent as USER role${NC}"
        echo -e "${YELLOW}Port: 8000${NC}"
        echo -e "${YELLOW}Role: user (read-only)${NC}"
        echo ""
        echo -e "${GREEN}✅ Can do:${NC}"
        echo "  • Query documents (ONLY if you know the corpus name)"
        echo ""
        echo -e "${RED}❌ Cannot do:${NC}"
        echo "  • List corpora (cannot see what's available)"
        echo "  • Create/delete corpora"
        echo "  • Add/delete documents"
        echo ""
        echo "Access at: http://localhost:8000"
        echo ""
        echo "Press Ctrl+C to stop..."
        echo ""
        
        USER_ROLE=user USER_ID=test_user USER_EMAIL=user@test.com adk web master_rag_agent --port 8000
        ;;
    
    2)
        echo ""
        echo -e "${GREEN}🚀 Starting agent as ADMIN role${NC}"
        echo -e "${YELLOW}Port: 8001${NC}"
        echo -e "${YELLOW}Role: admin (full access)${NC}"
        echo ""
        echo -e "${GREEN}✅ Can do:${NC}"
        echo "  • Everything - full access"
        echo "  • Create/delete corpora"
        echo "  • Add/delete documents"
        echo "  • List and query"
        echo ""
        echo "Access at: http://localhost:8001"
        echo ""
        echo "Press Ctrl+C to stop..."
        echo ""
        
        USER_ROLE=admin USER_ID=test_admin USER_EMAIL=admin@test.com adk web master_rag_agent --port 8001
        ;;
    
    3)
        echo ""
        echo -e "${GREEN}🚀 Starting both USER and ADMIN agents${NC}"
        echo ""
        echo -e "${BLUE}USER agent:${NC}"
        echo "  • Port: 8000"
        echo "  • URL: http://localhost:8000"
        echo "  • Role: user (read-only)"
        echo ""
        echo -e "${BLUE}ADMIN agent:${NC}"
        echo "  • Port: 8001"
        echo "  • URL: http://localhost:8001"
        echo "  • Role: admin (full access)"
        echo ""
        echo "Press Ctrl+C to stop both..."
        echo ""
        
        # Start user agent in background
        USER_ROLE=user USER_ID=test_user USER_EMAIL=user@test.com adk web master_rag_agent --port 8000 &
        USER_PID=$!
        
        # Wait a bit
        sleep 2
        
        # Start admin agent in background
        USER_ROLE=admin USER_ID=test_admin USER_EMAIL=admin@test.com adk web master_rag_agent --port 8001 &
        ADMIN_PID=$!
        
        echo -e "${GREEN}✅ Both agents started!${NC}"
        echo ""
        echo "Test scenarios:"
        echo "  1. Go to http://localhost:8000 (USER) and try to create a corpus"
        echo "     → Should be denied"
        echo "  2. Go to http://localhost:8001 (ADMIN) and create the same corpus"
        echo "     → Should succeed"
        echo "  3. Go back to http://localhost:8000 (USER) and try to query"
        echo "     → Should work"
        echo ""
        
        # Wait for both processes
        wait $USER_PID $ADMIN_PID
        ;;
    
    4)
        echo ""
        echo -e "${BLUE}Current Environment:${NC}"
        echo ""
        echo "USER_ROLE     = ${USER_ROLE:-[not set - will default to 'user']}"
        echo "USER_ID       = ${USER_ID:-[not set - will default to 'test_user']}"
        echo "USER_EMAIL    = ${USER_EMAIL:-[not set]}"
        echo ""
        echo "To set for current shell:"
        echo "  export USER_ROLE=admin"
        echo "  export USER_ID=your_username"
        echo "  export USER_EMAIL=your@email.com"
        echo ""
        ;;
    
    5)
        echo "Goodbye!"
        exit 0
        ;;
    
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

