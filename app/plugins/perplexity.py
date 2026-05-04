from pydantic import BaseModel, Field
import httpx
from app.config.settings import settings


class PerplexitySearchInput(BaseModel):
    query: str = Field(description="The search query")


async def perplexity_search(query: str) -> str:
    """Search the web using Perplexity AI Sonar"""

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                "https://api.perplexity.ai/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.perplexity_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": settings.perplexity_model,
                    "messages": [
                        {"role": "user", "content": query}
                    ],
                    "temperature": 0.2,
                    "return_citations": True
                }
            )

            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"]
                citations = result.get("citations", [])

                response_text = f"**Search Results:**\n{content}"
                if citations:
                    response_text += f"\n\n**Sources:** {', '.join(citations)}"

                return response_text
            else:
                return f"Search failed: {response.status_code} - {response.text}"

        except Exception as e:
            return f"Search error: {str(e)}"