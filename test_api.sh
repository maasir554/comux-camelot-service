#!/bin/bash

# Comux Camelot Service - API Test Script
# This script provides quick commands to test the API endpoints

BASE_URL="http://localhost:8000"

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Comux Camelot Service - API Testing ===${NC}\n"

# Function to test health endpoint
test_health() {
    echo -e "${BLUE}Testing Health Endpoint...${NC}"
    curl -s "${BASE_URL}/health" | jq '.'
    echo -e "\n"
}

# Function to test root endpoint
test_root() {
    echo -e "${BLUE}Testing Root Endpoint...${NC}"
    curl -s "${BASE_URL}/" | jq '.'
    echo -e "\n"
}

# Function to test table extraction
test_extraction() {
    if [ -z "$1" ]; then
        echo -e "${RED}Error: Please provide a PDF file path${NC}"
        echo "Usage: ./test_api.sh extract /path/to/file.pdf"
        return 1
    fi
    
    if [ ! -f "$1" ]; then
        echo -e "${RED}Error: File not found: $1${NC}"
        return 1
    fi
    
    echo -e "${BLUE}Testing Table Extraction with: $1${NC}"
    curl -s -X POST "${BASE_URL}/extract-tables" \
        -H "accept: application/json" \
        -H "Content-Type: multipart/form-data" \
        -F "file=@$1" | jq '.'
    echo -e "\n"
}

# Main script logic
case "$1" in
    health)
        test_health
        ;;
    root)
        test_root
        ;;
    extract)
        test_extraction "$2"
        ;;
    all)
        test_health
        test_root
        if [ -n "$2" ]; then
            test_extraction "$2"
        fi
        ;;
    *)
        echo "Usage: ./test_api.sh {health|root|extract|all} [pdf_file]"
        echo ""
        echo "Commands:"
        echo "  health              - Test health check endpoint"
        echo "  root                - Test root endpoint"
        echo "  extract <pdf_file>  - Test table extraction with PDF file"
        echo "  all [pdf_file]      - Test all endpoints"
        echo ""
        echo "Examples:"
        echo "  ./test_api.sh health"
        echo "  ./test_api.sh extract sample.pdf"
        echo "  ./test_api.sh all sample.pdf"
        exit 1
        ;;
esac
