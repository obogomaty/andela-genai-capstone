#!/bin/bash

# Frontend Production Deployment Script
set -e

echo "🚀 Starting frontend production deployment..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
IMAGE_NAME="study-notes-ai-frontend"
CONTAINER_NAME="study-notes-frontend"
FRONTEND_DIR="./frontend-react"

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker and try again."
    exit 1
fi

# Navigate to frontend directory
if [ ! -d "$FRONTEND_DIR" ]; then
    print_error "Frontend directory not found: $FRONTEND_DIR"
    exit 1
fi

print_status "Building production frontend image..."

# Build the Docker image
docker build -t $IMAGE_NAME:latest $FRONTEND_DIR

if [ $? -eq 0 ]; then
    print_status "✅ Frontend image built successfully!"
else
    print_error "❌ Failed to build frontend image"
    exit 1
fi

# Stop and remove existing container if it exists
if [ "$(docker ps -aq -f name=$CONTAINER_NAME)" ]; then
    print_warning "Stopping existing container..."
    docker stop $CONTAINER_NAME
    docker rm $CONTAINER_NAME
fi

# Run the container
print_status "Starting frontend container..."
docker run -d \
    --name $CONTAINER_NAME \
    --restart unless-stopped \
    -p 80:80 \
    $IMAGE_NAME:latest

if [ $? -eq 0 ]; then
    print_status "✅ Frontend container started successfully!"
    print_status "🌐 Frontend is now available at: http://localhost"
    print_status "🏥 Health check available at: http://localhost/health"
else
    print_error "❌ Failed to start frontend container"
    exit 1
fi

# Show container status
docker ps -f name=$CONTAINER_NAME

print_status "🎉 Frontend deployment completed!"
echo ""
echo "Commands for managing the frontend:"
echo "  View logs:    docker logs $CONTAINER_NAME"
echo "  Stop:         docker stop $CONTAINER_NAME"
echo "  Restart:      docker restart $CONTAINER_NAME"
echo "  Remove:       docker rm $CONTAINER_NAME"
