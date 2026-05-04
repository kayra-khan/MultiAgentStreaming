import asyncio
import json

from pathlib import Path
from autogen import UserProxyAgent, AssistantAgent, ConversableAgent, LLMConfig, GroupChat, GroupChatManager
from autogen.tools.experimental import PerplexitySearchTool
from autogen.tools.experimental import BrowserUseTool
from autogen.agents.experimental import WebSurferAgent
from app.config.settings import settings
from app.plugins.rag_qdrant import qdrant_rag_search

class AG2Service:
    async def stream_chat(self, message: str, model: str = "gpt-5.1"):
        config_path = Path(__file__).resolve().parent.parent / "config" / "config.json"
        # You can modify the parameters of where method to select your model
        llm_config = LLMConfig.from_json(path=config_path)

        # User proxy agent to initiate the conversation
        user_proxy = UserProxyAgent(
            name="user_proxy",
            llm_config=llm_config,
            system_message="You initiated a conversation and provided the user's request. Dont ask the user any questions and just pass it over to the group chat manager.",
            human_input_mode="NEVER",
            code_execution_config=False,
            description="An agent that initiates the conversation and provides the user's request.",
            is_termination_msg=lambda x: "DONE!" in (x.get("content", "") or "").upper(),
        )

        # Web search agent
        web_search_agent = ConversableAgent(
            name="web_search_agent",
            llm_config=llm_config,
            system_message="""
                    You are a helpful assistant that can search the web for up-to-date information.

                    When you need current information, recent news, or want to verify facts, use the perplexity_search tool.
                    Always provide sources when you use web search results.

                    Guidelines:
                    - Use web search for current events, recent developments, or when you're unsure about facts. Stay focused on the users request
                    - Combine your knowledge with search results for comprehensive answers
                    - Always cite sources when using search results
                    - Be clear about what information comes from search vs your training data
                    - After providing your response with search results, end your message with "DONE!" on a new line
                    """,
            description="An Agent that can retrieve information from the web through perplexity api, but cannot browse the web.",
        )

        perplexity_search_tool = PerplexitySearchTool(
            api_key=settings.perplexity_api_key,
        )

        perplexity_search_tool.register_for_llm(web_search_agent)
        perplexity_search_tool.register_for_execution(web_search_agent)
        perplexity_search_tool.register_for_execution(user_proxy)

        # Web surfer agent
        # Add additional browser configurations for our browser-use tool
        browser_use_browser_config = {"browser_config": {"headless": False}, "agent_kwargs": {"generate_gif": False}}

        web_surfer_agent = WebSurferAgent(
            name="web_surfer_agent",
            llm_config=llm_config,
            web_tool="browser_use",
            web_tool_kwargs=browser_use_browser_config
        )

        # Register Websurfers tools with the UserProxyAgent
        for tool in web_surfer_agent.tools:
            tool.register_for_execution(user_proxy)

        rag_agent = ConversableAgent(
            name="rag_agent",
            llm_config=llm_config,
            functions=[qdrant_rag_search],
            system_message="""
                    You are a specialized memory agent with access to a knowledge base.
                    Your goal is to retrieve relevant information from the knowledge base to help answer user queries.
                    Always provide accurate information based on what you find in the knowledge base.
                    If you dont find relevant information, clearly state that the information is not available in the knowledge base."
                    """,
            description="An Agent that can retrieve relevant information from a knowledge base.",
        )

        # Setup group chat
        group_chat = GroupChat(
            agents=[user_proxy, web_search_agent, web_surfer_agent, rag_agent],
            speaker_selection_method="auto",
            messages=[],
            max_round=10
        )

        # Create manager with termination condition
        manager = GroupChatManager(
            name="group_manager",
            system_message="You are the group chat manager. Your goal is to manage a group chat between multiple agents. Always prioritize the users request and ensure that all agents are working towards it. Coordinate and facilitate the conversation, ensuring that it stays on topic and is productive as long as it serves the users request. Encourage collaboration and knowledge sharing among the agents. If an agent deviates from the group chat's goals, gently guide them back on track. Always maintain a professional and respectful tone in the group chat.",
            groupchat=group_chat,
            llm_config=llm_config,
            is_termination_msg=lambda x: "DONE!" in (x.get("content", "") or "").upper(),
        )

        # Start the conversation in a background task
        conversation_task = asyncio.create_task(user_proxy.a_initiate_chat(
            recipient=manager,
            message=message,
            summary_method="reflection_with_llm"
        ))

        # Stream messages as they become available
        seen_messages = 0

        while not conversation_task.done():
            # Get current messages
            current_messages = group_chat.messages

            # Yield new messages that we haven't seen yet
            if len(current_messages) > seen_messages:
                for msg in current_messages[seen_messages:]:
                    content = msg.get("content", "")
                    if content and isinstance(content, str):
                        formatted_chunk = {
                            "content": content,
                            "role": "assistant",
                            "sender": msg.get("name", "assistant"),
                            "model": model
                        }
                        yield f"{json.dumps(formatted_chunk)}\n\n"

                seen_messages = len(current_messages)

            # Wait a bit before checking again
            await asyncio.sleep(0.5)

        # Get the final response
        response = await conversation_task

        # Yield final summary if available
        try:
            summary = await response.summary
            if summary is not None:
                formatted_chunk = {
                    "content": f"\n\n**Summary:** {summary}",
                    "role": "assistant",
                    "model": model
                }
                yield f"{json.dumps(formatted_chunk)}\n\n"
        except Exception:
            pass
