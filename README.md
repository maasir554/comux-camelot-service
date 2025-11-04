# Comux Camelot Service

A professional FastAPI microservice for extracting tabular data from PDF files using the Camelot library. This service processes single-page PDFs and returns flattened CSV representations of all detected tables.

## Features

- Extract multiple tables from single-page PDF files
- Automatic detection and flattening of nested/multi-level table headers
- CSV output for each extracted table
- Header detection for each table
- Comprehensive error handling and validation
- RESTful API with OpenAPI documentation
- Docker containerization for easy deployment
- Health check endpoint for monitoring

## Technology Stack

- Python 3.11
- FastAPI 0.104.1
- Camelot 0.11.0
- Pandas 2.1.3
- Docker

## Project Structure

```
comux-camelot-service/
|-- app/
|   |-- __init__.py
|   |-- main.py          # FastAPI application and endpoints
|   |-- models.py        # Pydantic models for request/response
|   |-- services.py      # Table extraction and flattening logic
|   |-- config.py        # Application configuration
|-- requirements.txt     # Python dependencies
|-- Dockerfile          # Docker image configuration
|-- docker-compose.yml  # Docker Compose configuration
|-- .dockerignore       # Docker ignore patterns
|-- .gitignore          # Git ignore patterns
|-- README.md           # This file
|-- DEPLOYMENT.md       # Deployment guide
```

## API Documentation

### Base URL

```
http://localhost:8000
```

### Endpoints

#### 1. Health Check

Check service availability and version.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0"
}
```

**Status Codes:**
- `200 OK`: Service is healthy

---

#### 2. Extract Tables

Extract tabular data from a single-page PDF file.

**Endpoint:** `POST /extract-tables`

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body Parameter:
  - `file` (required): PDF file (max 10MB)

**cURL Example:**
```bash
curl -X POST "http://localhost:8000/extract-tables" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sample.pdf"
```

**Success Response:**
```json
{
  "success": true,
  "message": "Successfully extracted 2 table(s)",
  "tables": [
    {
      "csv_data": "col-1 A,col-1 B,col-2 A,col-2 B\nvalue1,value2,value3,value4\n",
      "has_header": true,
      "row_count": 1,
      "column_count": 4
    },
    {
      "csv_data": "Name,Age,City\nJohn,30,NYC\nJane,25,LA\n",
      "has_header": true,
      "row_count": 2,
      "column_count": 3
    }
  ],
  "tables_count": 2
}
```

**No Tables Found Response:**
```json
{
  "success": true,
  "message": "No tables found in the PDF",
  "tables": [],
  "tables_count": 0
}
```

**Error Response:**
```json
{
  "success": false,
  "message": "Invalid file type. Expected PDF, got image/png",
  "tables": [],
  "tables_count": 0
}
```

**Status Codes:**
- `200 OK`: Request processed successfully (check `success` field for extraction result)

**Response Schema:**

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Indicates if extraction was successful |
| `message` | string | Status message or error description |
| `tables` | array | List of extracted tables |
| `tables_count` | integer | Total number of tables extracted |

**Table Object Schema:**

| Field | Type | Description |
|-------|------|-------------|
| `csv_data` | string | Flattened CSV string representation of the table |
| `has_header` | boolean | Indicates if the table has a header row |
| `row_count` | integer | Number of data rows (excluding header) |
| `column_count` | integer | Number of columns after flattening |

---

#### 3. Root

Get basic service information.

**Endpoint:** `GET /`

**Response:**
```json
{
  "service": "Comux Camelot Service",
  "version": "1.0.0",
  "docs": "/docs",
  "health": "/health"
}
```

**Status Codes:**
- `200 OK`: Service information retrieved

---

### Interactive API Documentation

FastAPI provides interactive API documentation:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`

## Table Flattening Logic

The service automatically flattens nested table headers using the following scheme:

### Input Table Structure:
```
         col-1         col-2         col-3
        A   B   C      A   B C      A B C
        [actual data values]
```

### Flattened Output:
```
col-1 A, col-1 B, col-1 C, col-2 A, col-2 B, col-2 C, col-3 A, col-3 B, col-3 C
[data row 1]
[data row 2]
...
```

The flattening process:
1. Detects multi-level column headers
2. Combines header levels with spaces
3. Identifies nested headers in data rows
4. Produces single-level column names
5. Returns clean CSV output

## Validation and Limits

- **File Type:** Only PDF files accepted
- **File Size:** Maximum 10MB per file
- **Pages:** Only the first page is processed
- **Empty Files:** Rejected with appropriate error message

## Error Handling

The service provides detailed error messages for:
- Invalid file types
- Oversized files
- Empty files
- Extraction failures
- No tables found

All errors return a structured response with `success: false` and a descriptive message.

## Local Development

### Prerequisites

- Python 3.11+
- pip

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd comux-camelot-service
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Install system dependencies (for Camelot):
```bash
# macOS
brew install ghostscript

# Ubuntu/Debian
sudo apt-get install ghostscript python3-tk

# Windows
# Download and install Ghostscript from https://www.ghostscript.com/
```

5. Run the service:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

6. Access the API:
- Service: http://localhost:8000
- Documentation: http://localhost:8000/docs

## Docker Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for comprehensive Docker deployment instructions.

## Testing

Test the service with a sample PDF:

```bash
curl -X POST "http://localhost:8000/extract-tables" \
  -F "file=@/path/to/your/sample.pdf" \
  | jq '.'
```

## Environment Variables

Configure the service using environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `ENV` | development | Environment (development/production) |
| `LOG_LEVEL` | info | Logging level (debug/info/warning/error) |

## Logging

The service logs:
- Request processing information
- Table extraction details
- Errors and warnings
- Performance metrics

Log format: `%(asctime)s - %(name)s - %(levelname)s - %(message)s`

## License

Proprietary - Comux

## Support

For issues or questions, please contact the development team.
