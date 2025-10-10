#!/bin/bash

# Study Notes AI - Development Setup Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}📚 Study Notes AI - Development Setup${NC}"
echo "======================================"

# Check that uv is installed
if ! uv --version  > /dev/null 2>&1; then
    echo -e "${RED}❌ uv is not installed. Follow the instructions at https://docs.astral.sh/uv/getting-started/installation/.${NC}"
    echo -e "${BLUE} If on Mac/Linux run: curl -LsSf https://astral.sh/uv/install.sh | sh ${NC}"
    exit 1
fi

case "${1:-help}" in
    setup)
        echo -e "${YELLOW}🚀 Setting up development environment...${NC}"
        uv sync --all-packages
        uv run pre-commit install
        cp backend/.env.example backend/.env
        cp frontend/.env.example frontend/.env
        ;;

    run-backend)
        echo -e "${YELLOW}⚙️  Running the backend...${NC}"
        uv run --directory backend fastapi dev app/main.py
        ;;

    run-frontend)
        echo -e "${YELLOW}🌐  Running the frontend...${NC}"
        uv run --directory frontend streamlit run app.py
        ;;

    test-backend)
        echo -e "${YELLOW}🧪 Testing backend...${NC}"
        uv run --directory backend pytest tests
        ;;

    test-backend-cov)
        echo -e "${YELLOW}📊 Testing backend with coverage reporting...${NC}"
        uv run pytest backend --cov
        ;;

    test-frontend)
        echo -e "${YELLOW}🧪 Testing frontend...${NC}"
        uv run --directory frontend pytest
        ;;

    test-frontend-cov)
        echo -e "${YELLOW}📊 Testing frontend with coverage reporting...${NC}"
        uv run --directory frontend pytest --cov
        ;;

    build-backend)
        echo -e "${YELLOW}🐳 Building backend docker image...${NC}"
        docker build --target production --tag studynotes-api --no-cache -f backend/Dockerfile .
        ;;

    build-backend)
        echo -e "${YELLOW}🐳 Building backend docker image...${NC}"
        docker build --target production --tag studynotes-api --no-cache -f backend/Dockerfile .
        ;;

    wipe)
        echo -e "${RED}🚨 DANGER: This command will detonate 💣 the entire system. .${NC}"
        echo -e "${RED}There is no going back once this is done.${NC}"
        echo ""

        # Ask for confirmation, allowing for case-insensitive input
        read -r -p "Are you absolutely sure you want to proceed? (yes/no) " response

        # Use a case statement to handle different responses
        case "$response" in
            [yY][eE][sS]|[yY])
                echo "Confirmation received. Proceeding with hard reset..."

                rm -f ./data/db.sqlite3
                rm -rf ./data/chroma
                ;;
            *)
                echo "Action aborted. No changes were made."
                exit 1
                ;;
        esac

        echo "Hard reset complete. 🔄 Restart the server if is running."
        ;;

    help|--help|-h)
        echo -e "${BLUE}Available commands:${NC}"
        echo "  setup             - 🚀 Sets up the development environment"
        echo "  run-frontend      - 🌐 Run the frontend"
        echo "  run-backend       - ⚙️ Run the backend"
        echo "  test-frontend     - 🧪 Run frontend tests"
        echo "  test-frontend-cov - 📊 Run frontend tests with coverage"
        echo "  test-backend      - 🧪 Run backend tests"
        echo "  test-backend-cov  - 📊 Run backend tests with coverage"
        echo "  build-backend     - 🐳 Build the backend docker image"
        echo "  wipe              - 💣 Removes the SQLite database & Chroma local storage"
        echo "  help              - ❓ Show this help message (default)"
        echo ""
        echo -e "${BLUE}Usage examples:${NC}"
        echo "  ./dev.sh setup"
        echo "  ./dev.sh run-backend"
        ;;

    *)
        echo -e "${RED}❌ Unknown command: $1${NC}"
        echo -e "${YELLOW}Use './dev.sh help' to see available commands${NC}"
        exit 1
        ;;
esac
