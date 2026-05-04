from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # API Settings
    app_name: str = "AutoGen API"
    app_version: str = "1.0.0"
    debug: bool = False

    # OpenAI Settings
    openai_api_key: str
    openai_model: str = "gpt-4o"

    # Perplexity Settings
    perplexity_api_key: str
    perplexity_model: str = "sonar"

    # Azure AI Search Settings
    azure_search_service_name: str = "ergenekon"
    azure_search_admin_key: str
    azure_search_index_name: str = "default"

    # LlamaIndex Settings
    embedding_model: str = "text-embedding-3-large"
    rag_top_k: int = 5
    rag_response_mode: str = "compact"
    llama_cloud_api_key: str  # LlamaParse API key

    # Document Ingestion Settings
    chunk_size: int = 1024
    chunk_overlap: int = 200
    ingestion_batch_size: int = 10
    use_semantic_splitter: bool = True  # Use semantic (True) or sentence (False) splitter
    semantic_breakpoint_threshold: int = 95  # Sensitivity for semantic splitting (90-99)

    # Server Settings
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True

    class Config:
        # Still loads from .env if you want to override sensitive values
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
settings = Settings()