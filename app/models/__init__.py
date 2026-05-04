"""
Pydantic models for the application
"""
from .chat import (
    ChatRequest,
    Message,
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatCompletionChunk,
    ChatCompletionChoice,
    ChatCompletionChunkChoice,
    DeltaMessage,
    Usage
)

from .ingestion import (
    IngestionResponse,
    DirectoryIngestionRequest,
    JobStatusResponse,
    CollectionInfoResponse
)

__all__ = [
    # Chat models
    "ChatRequest",
    "Message",
    "ChatCompletionRequest",
    "ChatCompletionResponse",
    "ChatCompletionChunk",
    "ChatCompletionChoice",
    "ChatCompletionChunkChoice",
    "DeltaMessage",
    "Usage",
    # Ingestion models
    "IngestionResponse",
    "DirectoryIngestionRequest",
    "JobStatusResponse",
    "CollectionInfoResponse"
]
