import importlib, os
import app.services.ag2_service as ag2_service
import asyncio

# Force-reload the edited file
ag2_service = importlib.reload(ag2_service)

async def main():
    # Instantiate AG2Service
    service = ag2_service.AG2Service()
    async for chunk in service.stream_chat("Do a water market analysis", "gpt-5.1"):
        print(chunk, end='', flush=True)

asyncio.run(main())