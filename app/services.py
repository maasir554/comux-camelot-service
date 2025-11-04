"""Service for extracting and processing tables from PDF files."""

import io
import logging
import tempfile
import os
from typing import List, Tuple
import pandas as pd
import camelot

from app.models import TableData

logger = logging.getLogger(__name__)


class TableExtractionService:
    """Handles PDF table extraction and CSV flattening."""
    
    @staticmethod
    def clean_cell_value(value) -> str:
        """
        Clean cell value by removing newlines and extra whitespace.
        
        Args:
            value: Cell value to clean
            
        Returns:
            Cleaned string value
        """
        if pd.isna(value) or value is None:
            return ''
        
        # Convert to string
        str_value = str(value)
        
        # Replace newlines with spaces
        str_value = str_value.replace('\n', ' ').replace('\r', ' ')
        
        # Replace multiple spaces with single space
        str_value = ' '.join(str_value.split())
        
        return str_value.strip()
    
    @staticmethod
    def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean all cell values in the DataFrame.
        
        Args:
            df: DataFrame to clean
            
        Returns:
            Cleaned DataFrame
        """
        # Apply cleaning to all cells
        for col in df.columns:
            df[col] = df[col].apply(TableExtractionService.clean_cell_value)
        
        # Also clean column names
        df.columns = [TableExtractionService.clean_cell_value(col) for col in df.columns]
        
        return df
    
    @staticmethod
    def flatten_multiindex_columns(df: pd.DataFrame) -> Tuple[pd.DataFrame, bool]:
        """
        Flatten multi-level column headers into single-level columns with chained names.
        
        Args:
            df: DataFrame with potentially multi-level columns
            
        Returns:
            Tuple of (flattened DataFrame, has_header boolean)
        """
        has_header = True
        
        # Check if columns are MultiIndex
        if isinstance(df.columns, pd.MultiIndex):
            # Flatten by joining levels with " > ", removing empty strings and duplicates
            flattened_cols = []
            for cols in df.columns.values:
                # Clean each level
                cleaned_parts = [str(col).strip() for col in cols if str(col).strip() and str(col).strip() != 'nan']
                # Remove consecutive duplicates
                unique_parts = []
                for part in cleaned_parts:
                    if not unique_parts or part != unique_parts[-1]:
                        unique_parts.append(part)
                # Join with separator
                flattened_cols.append(' > '.join(unique_parts) if unique_parts else f"col_{len(flattened_cols)+1}")
            df.columns = flattened_cols
        else:
            # Single level columns - check if they look like headers
            first_row_numeric = all(
                pd.api.types.is_numeric_dtype(type(val)) or str(val).replace('.', '').isdigit()
                for val in df.iloc[0] if val
            )
            
            # If first row is numeric and columns are generic, likely no header
            if first_row_numeric and all(isinstance(col, int) or str(col).isdigit() for col in df.columns):
                has_header = False
                df.columns = [f"col_{i+1}" for i in range(len(df.columns))]
        
        return df, has_header
    
    @staticmethod
    def detect_nested_headers(df: pd.DataFrame) -> Tuple[pd.DataFrame, bool]:
        """
        Detect and flatten nested headers in the data rows into a single header row.
        Chains header levels from top to bottom with " > " separator.
        
        Args:
            df: DataFrame to check for nested headers
            
        Returns:
            Tuple of (processed DataFrame, has_header boolean)
        """
        if df.empty or len(df) < 2:
            return df, True
        
        # Check if first few rows might be additional header rows
        # by checking if they contain mostly non-numeric data
        header_rows = []
        for idx in range(min(3, len(df))):
            row = df.iloc[idx]
            non_numeric = sum(
                1 for val in row 
                if val and not (isinstance(val, (int, float)) or str(val).replace('.', '').replace('-', '').isdigit())
            )
            if non_numeric > len(row) * 0.5:  # More than 50% non-numeric
                header_rows.append(idx)
            else:
                break
        
        has_header = True
        
        # If we found nested headers, combine them with existing columns
        if len(header_rows) > 1:
            new_columns = []
            for col_idx in range(len(df.columns)):
                parts = []
                
                # Start with existing column name if it's meaningful
                col_name = str(df.columns[col_idx]).strip()
                if col_name and col_name not in ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9'] and not col_name.isdigit():
                    parts.append(col_name)
                
                # Add each header row value
                for row_idx in header_rows:
                    val = str(df.iloc[row_idx, col_idx]).strip()
                    # Only add if not empty and not duplicate of previous part
                    if val and val != 'nan' and (not parts or val != parts[-1]):
                        parts.append(val)
                
                # Join with separator, or use generic name if empty
                if parts:
                    new_columns.append(' > '.join(parts))
                else:
                    new_columns.append(f"col_{col_idx + 1}")
            
            df.columns = new_columns
            df = df.iloc[len(header_rows):].reset_index(drop=True)
        
        return df, has_header
    
    @staticmethod
    def dataframe_to_csv_string(df: pd.DataFrame, has_header: bool) -> str:
        """
        Convert DataFrame to CSV string.
        
        Args:
            df: DataFrame to convert
            has_header: Whether to include header in CSV
            
        Returns:
            CSV string representation
        """
        output = io.StringIO()
        # Use QUOTE_MINIMAL to only quote fields with special characters
        df.to_csv(output, index=False, header=has_header, lineterminator='\n')
        return output.getvalue()
    
    @classmethod
    def extract_tables_from_pdf(cls, pdf_bytes: bytes) -> List[TableData]:
        """
        Extract all tables from a single-page PDF using multiple extraction methods.
        
        This method uses a hybrid approach similar to the Camelot comparison notebook:
        1. Try 'network' method first (most accurate for complex tables)
        2. Fallback to 'stream' method if network fails
        3. Final fallback to 'lattice' method for bordered tables
        
        Args:
            pdf_bytes: PDF file content as bytes
            
        Returns:
            List of TableData objects containing flattened CSV data
        """
        tables_data = []
        temp_file_path = None
        
        try:
            # Save bytes to temporary file (Camelot requires file path)
            with tempfile.NamedTemporaryFile(mode='wb', suffix='.pdf', delete=False) as temp_file:
                temp_file.write(pdf_bytes)
                temp_file_path = temp_file.name
            
            # Try multiple extraction methods with optimized parameters
            # Based on camelot comparison notebook best practices
            extraction_methods = [
                # Stream with edge tolerance - best for borderless tables
                {'flavor': 'stream', 'kwargs': {'edge_tol': 50, 'row_tol': 2, 'column_tol': 0}},
                # Lattice with background processing - best for tables with clear borders
                {'flavor': 'lattice', 'kwargs': {'process_background': True}},
                # Stream with default params as final fallback
                {'flavor': 'stream', 'kwargs': {}},
            ]
            
            tables = None
            method_used = None
            method_details = None
            
            for method in extraction_methods:
                flavor = method['flavor']
                kwargs = method['kwargs']
                
                try:
                    logger.info(f"Attempting extraction with {flavor} method")
                    if kwargs:
                        logger.debug(f"Using parameters: {kwargs}")
                    
                    tables = camelot.read_pdf(
                        temp_file_path, 
                        pages='1', 
                        flavor=flavor,
                        **kwargs
                    )
                    
                    if len(tables) > 0:
                        method_used = flavor
                        method_details = f"{flavor} with {kwargs}" if kwargs else flavor
                        logger.info(f"Successfully extracted {len(tables)} table(s) using {method_details}")
                        break
                    else:
                        logger.info(f"No tables found with {flavor} method, trying next method")
                        
                except Exception as e:
                    logger.warning(f"Error with {flavor} method: {str(e)}, trying next method")
                    continue
            
            # If no method succeeded
            if tables is None or len(tables) == 0:
                logger.warning("No tables found with any extraction method")
                return tables_data
            
            logger.info(f"Using {method_used} method for final extraction")
            
            for idx, table in enumerate(tables):
                try:
                    # Get DataFrame from Camelot table
                    df = table.df
                    
                    # Skip empty tables (check shape)
                    if df.empty or table.shape[0] == 0 or table.shape[1] == 0:
                        logger.warning(f"Table {idx + 1} is empty, skipping")
                        continue
                    
                    # Clean all cell values (remove newlines and extra whitespace)
                    df = cls.clean_dataframe(df)
                    
                    # Flatten multi-level columns
                    df, has_header = cls.flatten_multiindex_columns(df)
                    
                    # Detect and flatten nested headers in data rows
                    df, has_header = cls.detect_nested_headers(df)
                    
                    # Remove completely empty rows and columns
                    df = df.dropna(how='all', axis=0)
                    df = df.dropna(how='all', axis=1)
                    
                    # Remove rows/columns that are all empty strings
                    df = df.replace('', pd.NA).dropna(how='all', axis=0).dropna(how='all', axis=1).fillna('')
                    
                    if df.empty:
                        logger.warning(f"Table {idx + 1} is empty after cleaning, skipping")
                        continue
                    
                    # Convert to CSV string
                    csv_string = cls.dataframe_to_csv_string(df, has_header)
                    
                    # Create TableData object
                    table_data = TableData(
                        csv_data=csv_string,
                        has_header=has_header,
                        row_count=len(df),
                        column_count=len(df.columns)
                    )
                    
                    tables_data.append(table_data)
                    logger.info(f"Processed table {idx + 1}: {len(df)} rows, {len(df.columns)} columns")
                    
                except Exception as e:
                    logger.error(f"Error processing table {idx + 1}: {str(e)}")
                    continue
            
        except Exception as e:
            logger.error(f"Error extracting tables from PDF: {str(e)}")
            raise
        finally:
            # Clean up temporary file
            if temp_file_path and os.path.exists(temp_file_path):
                try:
                    os.unlink(temp_file_path)
                except Exception as e:
                    logger.warning(f"Failed to delete temporary file: {str(e)}")
        
        return tables_data
