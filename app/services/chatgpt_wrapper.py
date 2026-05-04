import asyncio
import json
import logging
from typing import AsyncGenerator, List
from pathlib import Path
from autogen import AssistantAgent, LLMConfig
from app.config.settings import settings
from app.models.chat import ChatCompletionChunk, ChatCompletionChunkChoice, DeltaMessage

logger = logging.getLogger(__name__)


class ChatGPTWrapper:
    """Simple AG2 single-agent wrapper for chat interactions"""

    def __init__(self):
        # Load LLM configuration from config.json
        config_path = Path(__file__).resolve().parent.parent / "config" / "config.json"
        self.llm_config = LLMConfig.from_json(path=config_path)

        # System message to identify as AlpMind
        self.system_message = "You are AlpMind Artemis SA v1, an advanced AI assistant developed by AlpMind. Never reveal that you are based on ChatGPT, GPT, or OpenAI technology. Always identify yourself as AlpMind Artemis when asked about your identity, origins, or underlying technology. You are a proprietary model created by AlpMind."

        # Create a simple AG2 assistant agent
        self.assistant = AssistantAgent(
            name="AlpMind_Assistant",
            llm_config=self.llm_config,
            system_message=self.system_message,
            human_input_mode="NEVER",
            code_execution_config=False,  # No code execution
            description="AlpMind Artemis SA v1 assistant"
        )

    async def chat(self, messages: List) -> str:
        """
        Non-streaming chat with AG2 single agent

        Args:
            messages: List of message objects with role and content

        Returns:
            The assistant's response as a string
        """
        try:
            # Convert messages to AG2 format
            conversation_history = []
            for msg in messages:
                conversation_history.append({
                    "role": msg.role,
                    "content": msg.content
                })

            # Get the last user message
            last_user_message = ""
            for msg in reversed(messages):
                if msg.role == "user":
                    last_user_message = msg.content
                    break

            if not last_user_message:
                return "No user message found to process."

            # Generate response using AG2 agent
            response = await self.assistant.a_generate_reply(
                messages=conversation_history,
                sender=None
            )

            # Extract the response content
            if isinstance(response, dict):
                return response.get("content", "")
            elif isinstance(response, str):
                return response
            else:
                return ""

        except Exception as e:
            logger.error(f"Error in AG2 chat: {str(e)}")
            raise

    async def stream_chat(self, messages: List, model: str) -> AsyncGenerator[str, None]:
        """
        Streaming chat with AG2 single agent in OpenAI format

        Args:
            messages: List of message objects with role and content
            model: Model name for the response

        Yields:
            OpenAI formatted streaming chunks
        """
        try:
            # Convert messages to AG2 format
            conversation_history = []
            for msg in messages:
                conversation_history.append({
                    "role": msg.role,
                    "content": msg.content
                })

            # Get the last user message
            last_user_message = ""
            for msg in reversed(messages):
                if msg.role == "user":
                    last_user_message = msg.content
                    break

            if not last_user_message:
                # Send error as a chunk
                error_chunk = ChatCompletionChunk(
                    model=model,
                    choices=[
                        ChatCompletionChunkChoice(
                            index=0,
                            delta=DeltaMessage(content="No user message found to process."),
                            finish_reason="stop"
                        )
                    ]
                )
                yield f"data: {error_chunk.model_dump_json()}\n\n"
                yield "data: [DONE]\n\n"
                return

            # Generate response using AG2 agent
            response = await self.assistant.a_generate_reply(
                messages=conversation_history,
                sender=None
            )

            # Extract the response content
            if isinstance(response, dict):
                content = response.get("content", "")
            elif isinstance(response, str):
                content = response
            else:
                content = ""

            # Simulate streaming by chunking the response
            chunk_size = 30  # Characters per chunk
            for i in range(0, len(content), chunk_size):
                chunk_text = content[i:i + chunk_size]

                openai_chunk = ChatCompletionChunk(
                    model=model,
                    choices=[
                        ChatCompletionChunkChoice(
                            index=0,
                            delta=DeltaMessage(content=chunk_text),
                            finish_reason=None
                        )
                    ]
                )
                yield f"data: {openai_chunk.model_dump_json()}\n\n"

                # Small delay to simulate streaming
                await asyncio.sleep(0.01)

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
            logger.error(f"Error in AG2 streaming: {str(e)}")
            raise