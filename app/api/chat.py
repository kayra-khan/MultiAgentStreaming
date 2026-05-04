import logging
import json
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from app.models.chat import ChatRequest, ChatCompletionRequest, ChatCompletionResponse, ChatCompletionChunk, Message, ChatCompletionChoice, ChatCompletionChunkChoice, DeltaMessage, Usage
from app.services.ag2_service import AG2Service
from app.services.chatgpt_wrapper import ChatGPTWrapper
from app.plugins.perplexity import perplexity_search
from app.config.settings import settings
from typing import AsyncGenerator, Dict, Any, List

logger = logging.getLogger(__name__)

router = APIRouter()

# OpenAI API compatible endpoints
openai_router = APIRouter()

@openai_router.post("/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """OpenAI-compatible chat completions endpoint"""
    try:
        # Extract the last user message
        last_user_message = next((msg.content for msg in reversed(request.messages) if msg.role == "user"), None)
        if not last_user_message:
            raise HTTPException(status_code=400, detail="No user message found")

        # Determine which model/service to use based on the model parameter
        model_name = request.model.lower()

        # Handle AlpMind models
        if model_name == "alpmind-artemis-sa-v1":
            # Single-agent ChatGPT wrapper
            wrapper = ChatGPTWrapper()
            if request.stream:
                return StreamingResponse(
                    wrapper.stream_chat(request.messages, request.model),
                    media_type="text/event-stream"
                )
            else:
                # Non-streaming response
                response = await wrapper.chat(request.messages)
                return ChatCompletionResponse(
                    model=request.model,
                    choices=[
                        ChatCompletionChoice(
                            index=0,
                            message=Message(role="assistant", content=response),
                            finish_reason="stop"
                        )
                    ],
                    usage=Usage(prompt_tokens=100, completion_tokens=len(response) // 4, total_tokens=100 + len(response) // 4)
                )

        elif model_name == "alpmind-helios-ma-v1":
            # Multi-agent AG2 service
            service = AG2Service()
            if request.stream:
                return StreamingResponse(
                    _stream_ag2_to_openai_format(last_user_message, request.model, service),
                    media_type="text/event-stream"
                )
            else:
                # Non-streaming response
                full_response = ""
                async for chunk in service.stream_chat(last_user_message, request.model):
                    chunk_data = json.loads(chunk.strip())
                    if "content" in chunk_data:
                        full_response += chunk_data.get("content", "")

                return ChatCompletionResponse(
                    model=request.model,
                    choices=[
                        ChatCompletionChoice(
                            index=0,
                            message=Message(role="assistant", content=full_response),
                            finish_reason="stop"
                        )
                    ],
                    usage=Usage(prompt_tokens=100, completion_tokens=len(full_response) // 4, total_tokens=100 + len(full_response) // 4)
                )

        elif model_name == "perplexity":
            result = await perplexity_search(last_user_message)
            return ChatCompletionResponse(
                model=request.model,
                choices=[
                    ChatCompletionChoice(
                        index=0,
                        message=Message(role="assistant", content=result),
                        finish_reason="stop"
                    )
                ],
                usage=Usage(prompt_tokens=100, completion_tokens=len(result) // 4, total_tokens=100 + len(result) // 4)
            )

        else:
            # Default: Use ChatGPT wrapper for any other model
            wrapper = ChatGPTWrapper()
            if request.stream:
                return StreamingResponse(
                    wrapper.stream_chat(request.messages, request.model),
                    media_type="text/event-stream"
                )
            else:
                response = await wrapper.chat(request.messages)
                return ChatCompletionResponse(
                    model=request.model,
                    choices=[
                        ChatCompletionChoice(
                            index=0,
                            message=Message(role="assistant", content=response),
                            finish_reason="stop"
                        )
                    ],
                    usage=Usage(prompt_tokens=100, completion_tokens=len(response) // 4, total_tokens=100 + len(response) // 4)
                )

    except Exception as e:
        logger.error(f"Error in chat completions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


async def _stream_ag2_to_openai_format(message: str, model: str, service: AG2Service) -> AsyncGenerator[str, None]:
    """Convert AG2 streaming format to OpenAI streaming format"""
    try:
        async for chunk in service.stream_chat(message, model):
            # Parse the JSON chunk
            chunk_data = json.loads(chunk.strip())

            if "content" in chunk_data:
                content = chunk_data.get("content", "")
                if isinstance(content, str):
                    openai_chunk = ChatCompletionChunk(
                        model=model,
                        choices=[
                            ChatCompletionChunkChoice(
                                index=0,
                                delta=DeltaMessage(content=content),
                                finish_reason=None
                            )
                        ]
                    )
                    yield f"data: {openai_chunk.model_dump_json()}\n\n"

        # Send the final chunk with finish_reason
        final_chunk = ChatCompletionChunk(
            model=model,
            choices=[
                ChatCompletionChunkChoice(
                    index=0,
                    delta=DeltaMessage(),
                    finish_reason="stop"
                )
            ]
        )
        yield f"data: {final_chunk.model_dump_json()}\n\n"
        yield "data: [DONE]\n\n"

    except Exception as e:
        logger.error(f"Error in streaming AG2: {str(e)}")
        raise


@router.post("/perplexity")
async def chat_perplexity(request: ChatRequest):
    try:
        result = await perplexity_search(request.message)
        return {"response": result}
    except Exception as e:
        logger.error(f"Error in perplexity chat: {str(e)}")
        raise


@router.post("/ag2")
async def chat_autogen(request: ChatRequest):
    try:
        service = AG2Service()
        return StreamingResponse(
            service.stream_chat(request.message, request.model),
            media_type="text/event-stream"
        )
    except Exception as e:
        logger.error(f"Error in ag2 chat: {str(e)}")
        raise

# OpenAI API compatible endpoints
@router.get("/")
async def root():
    return {"message": "ag2 API is running"}

@openai_router.get("/models")
async def list_models():
    """OpenAI-compatible endpoint to list available models"""
    return {
        "object": "list",
        "data": [
            {
                "id": "alpmind-artemis-sa-v1",
                "object": "model",
                "created": 1677610602,
                "owned_by": "organization-owner",
            },
            {
                "id": "alpmind-helios-ma-v1",
                "object": "model",
                "created": 1677610602,
                "owned_by": "organization-owner",
            }
        ]
    }