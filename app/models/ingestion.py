"""
Pydantic Models for Document Ingestion API

This module defines the request and response models for the document ingestion
endpoints. These models provide type safety, validation, and automatic OpenAPI
documentation generation.

Models:
    - IngestionResponse: Response for file/directory ingestion operations
    - DirectoryIngestionRequest: Request body for batch directory ingestion
    - JobStatusResponse: Response for job status queries
    - CollectionInfoResponse: Response for Qdrant collection statistics

All models are exported from app.models for centralized access:
    >>> from app.models import IngestionResponse, DirectoryIngestionRequest
    >>> response = IngestionResponse(job_id="123", status="completed", ...)

Author: AlpMind AI
License: MIT
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class IngestionResponse(BaseModel):
    """
    Response model for document ingestion operations.

    Returned by both single file upload and directory ingestion endpoints.
    Provides job tracking information and ingestion statistics.

    Attributes:
        job_id (str): Unique identifier for tracking this ingestion job
        status (str): Job status - "completed", "processing", or "failed"
        message (str, optional): Human-readable status message
        files_processed (int, optional): Number of files successfully processed
        nodes_created (int, optional): Number of vector nodes created (chunks)
        collection (str, optional): Qdrant collection name where data was stored

    Example Response:
        {
            "job_id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "completed",
            "message": "File 'contract.pdf' ingested successfully",
            "files_processed": 1,
            "nodes_created": 42,
            "collection": "tenant_123_docs"
        }
    """
    job_id: str
    status: str
    message: Optional[str] = None
    files_processed: Optional[int] = None
    nodes_created: Optional[int] = None
    collection: Optional[str] = None


class DirectoryIngestionRequest(BaseModel):
    """
    Request model for batch directory ingestion.

    Allows ingesting multiple documents from a directory with filtering
    by file extension and optional metadata attachment.

    Attributes:
        directory_path (str): Absolute or relative path to the directory
        tenant_id (str): Tenant identifier for multi-tenant isolation (default: "tenant_123")
        file_extensions (List[str], optional): File extensions to process.
            Defaults to common formats supported by LlamaParse:
            [".pdf", ".docx", ".doc", ".pptx", ".ppt", ".xlsx", ".xls",
             ".txt", ".rtf", ".odt", ".html", ".htm", ".xml"]
        recursive (bool): Whether to search subdirectories (default: True)
        metadata (dict, optional): Additional metadata to attach to all documents
            Example: {"project": "legal_2025", "department": "contracts"}

    Example Request:
        {
            "directory_path": "./legal_documents",
            "tenant_id": "legal_firm_123",
            "file_extensions": [".pdf", ".docx"],
            "recursive": true,
            "metadata": {
                "project": "merger_acquisition",
                "confidential": true
            }
        }

    Note:
        - All processed files will be tagged with tenant_id for isolation
        - Metadata is merged with automatic fields (source, ingested_at, etc.)
        - LlamaParse supports 15+ formats including images with OCR
    """
    directory_path: str = Field(..., description="Path to directory containing documents")
    tenant_id: str = Field(default="tenant_123", description="Tenant identifier for multi-tenancy")
    file_extensions: Optional[List[str]] = Field(
        default=[
            # Documents
            ".pdf", ".docx", ".doc", ".pptx", ".ppt",
            # Spreadsheets & Data
            ".xlsx", ".xls", ".csv", ".tsv",
            # Text formats
            ".txt", ".rtf", ".odt", ".md", ".rst",
            # Web & Markup
            ".html", ".htm", ".xml", ".json", ".yaml", ".yml",
            # Images (OCR)
            ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif",
            # Code & Config
            ".py", ".js", ".java", ".cpp", ".c", ".cs", ".go", ".rb",
            # Email
            ".eml", ".msg"
        ],
        description="File extensions to process. LlamaParse supports 90+ formats - just add any extension!"
    )
    recursive: bool = Field(default=True, description="Search subdirectories recursively")
    metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Additional metadata to attach to all documents in this batch"
    )


class JobStatusResponse(BaseModel):
    """
    Response model for ingestion job status queries.

    Provides real-time status and progress information for ingestion jobs.
    Useful for tracking long-running batch operations.

    Attributes:
        job_id (str): Unique job identifier
        status (str): Current status - "processing", "completed", or "failed"
        file (str, optional): File path for single file ingestion jobs
        directory (str, optional): Directory path for batch ingestion jobs
        started_at (str, optional): ISO 8601 timestamp when job started
        completed_at (str, optional): ISO 8601 timestamp when job completed
        progress (int, optional): Progress percentage (0-100) for single file jobs
        files_processed (int, optional): Number of files processed so far
        files_total (int, optional): Total number of files in batch job
        nodes_created (int, optional): Total vector nodes created
        error (str, optional): Error message if status is "failed"

    Example Response (In Progress):
        {
            "job_id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "processing",
            "directory": "./legal_documents",
            "started_at": "2025-01-17T10:30:00Z",
            "progress": 50,
            "files_processed": 5,
            "files_total": 10
        }

    Example Response (Completed):
        {
            "job_id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "completed",
            "directory": "./legal_documents",
            "started_at": "2025-01-17T10:30:00Z",
            "completed_at": "2025-01-17T10:45:00Z",
            "files_processed": 10,
            "files_total": 10,
            "nodes_created": 523
        }
    """
    job_id: str
    status: str
    file: Optional[str] = None
    directory: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    progress: Optional[int] = None
    files_processed: Optional[int] = None
    files_total: Optional[int] = None
    nodes_created: Optional[int] = None
    error: Optional[str] = None


class CollectionInfoResponse(BaseModel):
    """
    Response model for Qdrant collection statistics.

    Provides information about the vector collection including document counts
    and indexing status. Useful for monitoring collection health and size.

    Attributes:
        collection_name (str): Name of the Qdrant collection
        vectors_count (int): Total number of vectors in the collection
        points_count (int): Total number of points (same as vectors_count in most cases)
        indexed_vectors_count (int, optional): Number of indexed vectors (for monitoring)
        status (str): Collection status - typically "green", "yellow", or "red"

    Example Response:
        {
            "collection_name": "tenant_123_docs",
            "vectors_count": 1523,
            "points_count": 1523,
            "indexed_vectors_count": 1523,
            "status": "green"
        }

    Status Meanings:
        - "green": Collection is healthy and fully operational
        - "yellow": Collection is operational but with warnings
        - "red": Collection has errors or is unavailable
    """
    collection_name: str
    vectors_count: int
    points_count: int
    indexed_vectors_count: Optional[int] = None
    status: str
