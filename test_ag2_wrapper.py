#!/usr/bin/env python3
"""Test script for AG2-based ChatGPT wrapper"""

import asyncio
import json
from app.services.ag2_chatgpt_wrapper import AG2ChatGPTWrapper, AG2ChatGPTWrapperWithTools
from app.models.chat import Message


async def test_basic_chat():
    """Test basic non-streaming chat"""
    print("\n=== Testing Basic Chat (AG2 Wrapper) ===")
    wrapper = AG2ChatGPTWrapper()

    messages = [
        Message(role="user", content="What is 2+2? Give me a very brief answer.")
    ]

    try:
        response = await wrapper.chat(messages)
        print(f"Response: {response}")
    except Exception as e:
        print(f"Error: {e}")


async def test_streaming_chat():
    """Test streaming chat"""
    print("\n=== Testing Streaming Chat (AG2 Wrapper) ===")
    wrapper = AG2ChatGPTWrapper()

    messages = [
        Message(role="user", content="Count from 1 to 5 slowly.")
    ]

    try:
        print("Streaming response:")
        async for chunk in wrapper.stream_chat(messages, "alpmind-artemis-sa-v1-ag2"):
            if chunk.startswith("data: "):
                data = chunk[6:]
                if data != "[DONE]":
                    try:
                        parsed = json.loads(data)
                        if parsed.get("choices") and parsed["choices"][0].get("delta"):
                            content = parsed["choices"][0]["delta"].get("content", "")
                            if content:
                                print(content, end="", flush=True)
                    except json.JSONDecodeError:
                        pass
        print("\n")
    except Exception as e:
        print(f"Error: {e}")


async def test_with_tools():
    """Test AG2 wrapper with tools"""
    print("\n=== Testing AG2 Wrapper with Tools ===")
    wrapper = AG2ChatGPTWrapperWithTools()

    messages = [
        Message(role="user", content="Write and execute a Python script that calculates the factorial of 5.")
    ]

    try:
        result = await wrapper.chat_with_tools(messages, enable_code_execution=True)
        print(f"Response: {result['response']}")
        if result['tool_outputs']:
            print(f"Tool outputs: {result['tool_outputs']}")
    except Exception as e:
        print(f"Error: {e}")


async def test_comparison():
    """Test the converted ChatGPT wrapper (now using AG2)"""
    print("\n=== Testing Converted ChatGPT Wrapper (AG2 Single Agent) ===")

    from app.services.chatgpt_wrapper import ChatGPTWrapper

    messages = [
        Message(role="user", content="What is the capital of France?")
    ]

    # Test the converted wrapper (now using AG2)
    print("Converted ChatGPT Wrapper (using AG2):")
    wrapper = ChatGPTWrapper()
    try:
        response = await wrapper.chat(messages)
        print(f"  Response: {response[:100]}...")
    except Exception as e:
        print(f"  Error: {e}")

    # Test streaming with the converted wrapper
    print("\nStreaming with Converted Wrapper:")
    try:
        print("  Response: ", end="")
        async for chunk in wrapper.stream_chat(messages, "alpmind-artemis"):
            if chunk.startswith("data: "):
                data = chunk[6:]
                if data != "[DONE]":
                    try:
                        parsed = json.loads(data)
                        if parsed.get("choices") and parsed["choices"][0].get("delta"):
                            content = parsed["choices"][0]["delta"].get("content", "")
                            if content:
                                print(content, end="", flush=True)
                    except json.JSONDecodeError:
                        pass
        print()
    except Exception as e:
        print(f"  Error: {e}")


async def main():
    """Run all tests"""
    await test_basic_chat()
    await test_streaming_chat()
    # await test_with_tools()  # Uncomment if Docker is available
    await test_comparison()


if __name__ == "__main__":
    asyncio.run(main())