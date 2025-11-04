"""Main FastAPI application for PDF table extraction service."""

import logging
from typing import Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, status, Header
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.models import ExtractionResponse, HealthResponse
from app.services import TableExtractionService

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Microservice for extracting tabular data from PDF files using Camelot",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def verify_security_key(x_api_key: Optional[str] = Header(None, alias="X-API-Key")):
    """
    Verify the security key from request headers.
    
    Args:
        x_api_key: API key from X-API-Key header
        
    Raises:
        HTTPException: If security key is required but missing or invalid
    """
    # If security key is configured, validate it
    if settings.security_key:
        if not x_api_key:
            logger.warning("Request rejected: Missing API key")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing API key. Please provide X-API-Key header."
            )
        
        if x_api_key != settings.security_key:
            logger.warning("Request rejected: Invalid API key")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid API key"
            )
    # If no security key configured, allow all requests
    return True


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint to verify service availability.
    
    Returns:
        HealthResponse with service status and version
    """
    return HealthResponse(
        status="healthy",
        version=settings.app_version
    )


@app.post("/extract-tables", response_model=ExtractionResponse, tags=["Extraction"])
async def extract_tables(
    file: UploadFile = File(..., description="Single-page PDF file"),
    x_api_key: Optional[str] = Header(None, alias="X-API-Key")
):
    """
    Extract tabular data from a single-page PDF file.
    
    This endpoint accepts a PDF file and extracts all tables found on the first page.
    Tables with nested headers are flattened into single-level column headers.
    Each table is returned as a CSV string with metadata.
    
    Args:
        file: Uploaded PDF file (max 10MB)
        x_api_key: API key for authentication (required if SECURITY_KEY is set)
        
    Returns:
        ExtractionResponse containing:
        - success: Boolean indicating extraction success
        - message: Status message or error description
        - tables: List of extracted tables as CSV data
        - tables_count: Number of tables extracted
        
    Raises:
        HTTPException: If file validation fails or extraction errors occur
    """
    # Verify security key
    verify_security_key(x_api_key)
    
    # Validate file type
    if not file.content_type == "application/pdf":
        logger.warning(f"Invalid file type uploaded: {file.content_type}")
        return ExtractionResponse(
            success=False,
            message=f"Invalid file type. Expected PDF, got {file.content_type}",
            tables=[],
            tables_count=0
        )
    
    # Validate file size
    try:
        contents = await file.read()
        file_size = len(contents)
        
        if file_size > settings.max_file_size:
            logger.warning(f"File too large: {file_size} bytes")
            return ExtractionResponse(
                success=False,
                message=f"File too large. Maximum size is {settings.max_file_size / (1024*1024)}MB",
                tables=[],
                tables_count=0
            )
        
        if file_size == 0:
            logger.warning("Empty file uploaded")
            return ExtractionResponse(
                success=False,
                message="Empty file uploaded",
                tables=[],
                tables_count=0
            )
        
        logger.info(f"Processing PDF file: {file.filename} ({file_size} bytes)")
        
        # Extract tables from PDF
        tables = TableExtractionService.extract_tables_from_pdf(contents)
        
        if not tables:
            logger.info("No tables found in the PDF")
            return ExtractionResponse(
                success=True,
                message="No tables found in the PDF",
                tables=[],
                tables_count=0
            )
        
        logger.info(f"Successfully extracted {len(tables)} tables")
        return ExtractionResponse(
            success=True,
            message=f"Successfully extracted {len(tables)} table(s)",
            tables=tables,
            tables_count=len(tables)
        )
        
    except Exception as e:
        logger.error(f"Error processing PDF: {str(e)}", exc_info=True)
        return ExtractionResponse(
            success=False,
            message=f"Error extracting tables: {str(e)}",
            tables=[],
            tables_count=0
        )
    finally:
        await file.close()


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint with service information.
    
    Returns:
        Basic service information and links to documentation
    """
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
