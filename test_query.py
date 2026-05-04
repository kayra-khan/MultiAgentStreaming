"""
Test RAG query after ingestion
"""
import asyncio
from app.plugins.rag_qdrant import get_qdrant_rag


async def test_query():
    print("🔍 Testing RAG Query\n")

    # Initialize RAG
    rag = get_qdrant_rag("test")

    # Check collection first
    info = rag.get_collection_info()
    print(f"Collection: {info.get('collection_name')}")
    print(f"Points: {info.get('points_count')}")
    print(f"Status: {info.get('status')}\n")

    if info.get('points_count', 0) == 0:
        print("⚠️  No documents found in collection. Ingest documents first!\n")
        return

    # Test queries
    queries = [
        "What is this document about?",
        "Summarize the main points",
        "What are the key topics discussed?",
    ]

    for query in queries:
        print(f"❓ Query: {query}")
        print("-" * 60)

        response = await rag.query(query, top_k=3)
        print(f"{response}\n")
        print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(test_query())
