from typing import List, Optional
from pydantic import BaseModel, Field


class TableData(BaseModel):
    """Represents a single extracted table with its CSV data."""
    
    csv_data: str = Field(..., description="Flattened CSV string representation of the table")
    has_header: bool = Field(..., description="Indicates if the table has a header row")
    row_count: int = Field(..., description="Number of data rows (excluding header)")
    column_count: int = Field(..., description="Number of columns after flattening")


class ExtractionResponse(BaseModel):
    """Response model for PDF table extraction."""
    
    success: bool = Field(..., description="Indicates if extraction was successful")
    message: str = Field(..., description="Status message or error description")
    tables: List[TableData] = Field(default_factory=list, description="List of extracted tables as CSV data")
    tables_count: int = Field(0, description="Total number of tables extracted")


class HealthResponse(BaseModel):
    """Health check response model."""
    
    status: str = Field(..., description="Service health status")
    version: str = Field(..., description="API version")
