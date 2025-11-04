# Development Guide

This guide provides information for developers working on the Comux Camelot Service.

## Project Overview

A FastAPI microservice that extracts tabular data from PDF files using Camelot and returns flattened CSV representations.

## Architecture

### Components

1. **API Layer** (`app/main.py`)
   - FastAPI application
   - Endpoint definitions
   - Request/response handling
   - Error management

2. **Service Layer** (`app/services.py`)
   - Table extraction logic
   - Header flattening algorithms
   - CSV conversion
   - Data processing

3. **Models** (`app/models.py`)
   - Pydantic models for validation
   - Request/response schemas
   - Type definitions

4. **Configuration** (`app/config.py`)
   - Environment-based settings
   - Application configuration
   - Constants

## Code Structure

```
app/
├── __init__.py      # Package initialization
├── main.py          # FastAPI app and endpoints
├── models.py        # Pydantic models
├── services.py      # Business logic
└── config.py        # Configuration management
```

## Development Setup

### 1. Clone and Setup

```bash
git clone <repository-url>
cd comux-camelot-service
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Install Pre-commit Hooks (Optional)

```bash
pip install pre-commit black flake8 mypy
pre-commit install
```

### 3. Run in Development Mode

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Code Style

- Follow PEP 8 guidelines
- Use type hints for all function parameters and returns
- Keep functions focused and single-purpose
- Write concise, meaningful comments
- Maximum line length: 100 characters

## Testing

### Manual Testing

Use the provided test script:

```bash
./test_api.sh health
./test_api.sh extract sample.pdf
```

### Using curl

```bash
# Health check
curl http://localhost:8000/health

# Extract tables
curl -X POST "http://localhost:8000/extract-tables" \
  -F "file=@test.pdf" | jq '.'
```

## Adding New Features

### Adding a New Endpoint

1. Define the response model in `app/models.py`:
```python
class NewResponse(BaseModel):
    field1: str
    field2: int
```

2. Add the endpoint in `app/main.py`:
```python
@app.post("/new-endpoint", response_model=NewResponse)
async def new_endpoint():
    # Implementation
    pass
```

### Adding New Service Logic

1. Add methods to `TableExtractionService` in `app/services.py`:
```python
@staticmethod
def new_processing_method(data):
    # Implementation
    pass
```

### Adding Configuration Options

1. Add settings to `app/config.py`:
```python
class Settings(BaseSettings):
    new_setting: str = "default_value"
```

2. Use in code:
```python
from app.config import settings
value = settings.new_setting
```

## Logging

Use the built-in logger:

```python
import logging
logger = logging.getLogger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
```

## Error Handling

Always return structured responses:

```python
return ExtractionResponse(
    success=False,
    message="Error description",
    tables=[],
    tables_count=0
)
```

## Docker Development

### Build and Test Locally

```bash
docker build -t comux-camelot-service:dev .
docker run -p 8000:8000 comux-camelot-service:dev
```

### Debug in Container

```bash
docker run -it comux-camelot-service:dev bash
```

## Performance Considerations

### Current Limitations

- Single-page PDFs only
- Maximum file size: 10MB
- Synchronous processing (no queuing)

### Optimization Ideas

1. Add async processing for large files
2. Implement caching for repeated extractions
3. Add queue system for batch processing
4. Optimize memory usage for large tables

## Future Enhancements

### Potential Features

1. **Multi-page Support**
   - Extract tables from all pages
   - Page-specific extraction

2. **Batch Processing**
   - Accept multiple PDFs
   - Async job queue
   - Status tracking

3. **Advanced Flattening**
   - Configurable flattening strategies
   - Custom separator characters
   - Preserve cell formatting

4. **Export Formats**
   - Excel output
   - JSON output
   - Parquet format

5. **OCR Support**
   - Handle scanned PDFs
   - Image-based table extraction

6. **API Enhancements**
   - Authentication/authorization
   - Rate limiting
   - API versioning

## Dependencies

### Core Dependencies

- **FastAPI**: Web framework
- **Uvicorn**: ASGI server
- **Camelot**: PDF table extraction
- **Pandas**: Data manipulation
- **Pydantic**: Data validation

### System Dependencies

- **Ghostscript**: PDF processing
- **OpenCV**: Image processing
- **Tkinter**: GUI backend (required by Camelot)

## Troubleshooting

### Common Issues

1. **Camelot import error**
   - Ensure Ghostscript is installed
   - Check system dependencies

2. **Table detection issues**
   - Try different Camelot flavors (lattice/stream)
   - Adjust table detection parameters

3. **Memory issues**
   - Reduce max file size
   - Optimize DataFrame operations

## Contributing Guidelines

1. Create a feature branch
2. Make changes with clear commits
3. Test thoroughly
4. Update documentation
5. Submit pull request

## Useful Commands

```bash
# Format code
black app/

# Check code style
flake8 app/

# Type checking
mypy app/

# Run with debug logging
LOG_LEVEL=debug uvicorn app.main:app --reload

# Check dependencies
pip list --outdated

# Update requirements
pip freeze > requirements.txt
```

## Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Camelot Documentation](https://camelot-py.readthedocs.io/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

## Contact

[&copyright] Mohammad Maasir 
