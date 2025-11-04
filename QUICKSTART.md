# Quick Start Guide

This guide will help you get the Comux Camelot Service running in under 5 minutes.

## Option 1: Docker (Recommended)

### Prerequisites
- Docker and Docker Compose installed

### Steps

1. Navigate to the project directory:
```bash
cd comux-camelot-service
```

2. Start the service:
```bash
docker-compose up -d
```

3. Verify it's running:
```bash
curl http://localhost:8000/health
```

4. Access the API documentation:
```
http://localhost:8000/docs
```

5. Test with a PDF file:
```bash
curl -X POST "http://localhost:8000/extract-tables" \
  -F "file=@your-file.pdf" | jq '.'
```

## Option 2: Local Development

### Prerequisites
- Python 3.11+
- Ghostscript installed

### Steps

1. Create and activate virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the service:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. Access the API:
```
http://localhost:8000/docs
```

## Using the Test Script

The project includes a test script for quick API testing:

```bash
# Test health endpoint
./test_api.sh health

# Test with a PDF file
./test_api.sh extract sample.pdf

# Test all endpoints
./test_api.sh all sample.pdf
```

## Next Steps

- Read the full [README.md](README.md) for detailed API documentation
- Review [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment
- Check the interactive API docs at http://localhost:8000/docs

## Common Issues

### Docker: Port already in use
```bash
# Change the port in docker-compose.yml
ports:
  - "9000:8000"
```

### Local: Module not found
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### macOS: Ghostscript not found
```bash
brew install ghostscript
```

### Ubuntu/Debian: Ghostscript not found
```bash
sudo apt-get install ghostscript python3-tk
```
