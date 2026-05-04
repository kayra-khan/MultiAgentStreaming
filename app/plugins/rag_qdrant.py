"""
Qdrant RAG (Retrieval-Augmented Generation) Plugin

This module provides a production-ready RAG service using Qdrant as the vector store.
It integrates with the document ingestion pipeline to enable semantic search and
question-answering over ingested documents.

Key Features:
    - Semantic search over Qdrant vector collections
    - Automatic LLM-based answer generation
    - Source attribution with similarity scores
    - Multi-tenant support with isolated collections
    - Integration with AG2/AutoGen agents

Architecture:
    Query → Embeddings → Vector Search (Qdrant) → LLM Synthesis → Answer + Sources

Usage:
     rag = QdrantRAG(tenant_id="my_tenant")
     answer = await rag.query("What are the key terms in the contract?")
     print(answer)

Integration with AG2 Agents:
     from app.plugins.rag_qdrant import qdrant_rag_search
     # Use in AutoGen agent
     rag_agent = ConversableAgent(
         name="rag_agent",
         functions=[qdrant_rag_search],

    )

Author: AlpMind AI
License: MIT
"""
import logging
from typing import Optional

from llama_index.core import VectorStoreIndex, Settings
from llama_index.embeddings.openai import OpenAIEmbedding
from llama_index.llms.openai import OpenAI
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.core import StorageContext
from qdrant_client import QdrantClient

from app.config.settings import settings

logger = logging.getLogger(__name__)


class QdrantRAG:
    """
    RAG service for semantic search and question-answering over Qdrant collections.

    This service provides the query interface for documents ingested via the
    DocumentIngestionService. It performs semantic search over the vector store
    and uses an LLM to synthesize natural language answers with source attribution.

    Query Flow:
        1. User question → embeddings
        2. Vector similarity search in Qdrant
        3. Retrieve top-k most relevant document chunks
        4. LLM synthesizes answer from retrieved chunks
        5. Return answer with source attribution

    Attributes:
        tenant_id (str): Unique identifier for tenant isolation
        collection_name (str): Qdrant collection name
        client (QdrantClient): Qdrant database client
        vector_store (QdrantVectorStore): LlamaIndex wrapper for Qdrant
        index (VectorStoreIndex): Query interface over the vector store

    Example:
         # Initialize RAG service
         rag = QdrantRAG(tenant_id="legal_firm_123")

         # Check collection status
         info = rag.get_collection_info()
         print(f"Collection has {info['points_count']} documents")

         # Query the knowledge base
         answer = await rag.query(
             "What are the liability clauses in the contract?",
             top_k=5
         )
         print(answer)  # Includes answer + sources

    Integration Example:
         # Use with AG2/AutoGen agents
         from app.plugins.rag_qdrant import qdrant_rag_search

         rag_agent = ConversableAgent(
             name="knowledge_agent",
             functions=[qdrant_rag_search],
             system_message="You search the knowledge base to answer questions."
         )
    """

    def __init__(self, tenant_id: str = "tenant_123", collection_name: Optional[str] = None):
        self.tenant_id = tenant_id
        self.collection_name = collection_name or f"{tenant_id}_docs"

        # Configure global settings
        Settings.embed_model = OpenAIEmbedding(
            api_key=settings.openai_api_key,
            model=settings.embedding_model
        )
        Settings.llm = OpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model
        )

        # Initialize Qdrant client
        self.client = QdrantClient(
            url="https://qdrant.container.alpmind.ai:443"
        )

        # Initialize vector store
        self.vector_store = QdrantVectorStore(
            client=self.client,
            collection_name=self.collection_name
        )

        # Initialize index
        self.index = None
        self._initialize_index()

    def _initialize_index(self):
        """Initialize or load the vector store index"""
        try:
            storage_context = StorageContext.from_defaults(vector_store=self.vector_store)
            self.index = VectorStoreIndex.from_vector_store(
                self.vector_store,
                storage_context=storage_context
            )
            logger.info(f"Successfully initialized Qdrant RAG with collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Qdrant RAG: {str(e)}")
            raise

    async def query(self, question: str, top_k: int = None) -> str:
        """
        Query the RAG system

        Args:
            question: The query string
            top_k: Number of top results to return (default from settings)

        Returns:
            Response string with sources
        """
        try:
            if not self.index:
                return "RAG system not properly initialized"

            top_k = top_k or settings.rag_top_k

            # Create query engine
            query_engine = self.index.as_query_engine(
                similarity_top_k=top_k,
                response_mode=settings.rag_response_mode
            )

            # Execute query
            response = query_engine.query(question)

            # Format response with sources
            result = f"{response.response}"

            # Add sources if available
            if hasattr(response, 'source_nodes') and response.source_nodes:
                sources = []
                for node in response.source_nodes:
                    if hasattr(node, 'metadata') and node.metadata:
                        source = node.metadata.get('source', 'Unknown')
                        score = getattr(node, 'score', None)
                        if score:
                            sources.append(f"{source} (score: {score:.3f})")
                        else:
                            sources.append(source)

                if sources:
                    unique_sources = list(dict.fromkeys(sources))  # Preserve order, remove duplicates
                    result += f"\n\n**Sources:**\n" + "\n".join(f"- {s}" for s in unique_sources)

            return result

        except Exception as e:
            logger.error(f"Error in RAG query: {str(e)}")
            return f"RAG query error: {str(e)}"

    def get_collection_info(self) -> dict:
        """Get information about the Qdrant collection"""
        try:
            collection_info = self.client.get_collection(self.collection_name)
            return {
                "collection_name": self.collection_name,
                "vectors_count": collection_info.vectors_count if hasattr(collection_info, 'vectors_count') else collection_info.points_count,
                "points_count": collection_info.points_count,
                "indexed_vectors_count": collection_info.indexed_vectors_count if hasattr(collection_info, 'indexed_vectors_count') else None,
                "status": collection_info.status.name if hasattr(collection_info.status, 'name') else "active"
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {str(e)}")
            return {
                "collection_name": self.collection_name,
                "status": "error",
                "error": str(e)
            }


# Global instance
_qdrant_rag_instance: Optional[QdrantRAG] = None


def get_qdrant_rag(tenant_id: str = "tenant_123") -> QdrantRAG:
    """Get or create the Qdrant RAG instance"""
    global _qdrant_rag_instance
    if _qdrant_rag_instance is None or _qdrant_rag_instance.tenant_id != tenant_id:
        _qdrant_rag_instance = QdrantRAG(tenant_id=tenant_id)
    return _qdrant_rag_instance


async def qdrant_rag_search(query: str, tenant_id: str = "tenant_123") -> str:
    """
    RAG search function for integration with AG2 agents

    Args:
        query: The search query
        tenant_id: Tenant identifier for multi-tenancy

    Returns:
        Search results as string
    """
    try:
        rag = get_qdrant_rag(tenant_id)
        return await rag.query(query)
    except Exception as e:
        logger.error(f"Qdrant RAG search error: {str(e)}")
        return f"RAG search error: {str(e)}"