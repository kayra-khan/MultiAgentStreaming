#!/usr/bin/env python3
"""Test OpenAI-compatible endpoint with AnythingLLM integration"""

import requests
import json
import sseclient

# Test configuration
BASE_URL = "http://localhost:8000/v1"  # Your API base URL
API_KEY = "your-api-key-here"  # Optional if not required

def test_list_models():
    """Test listing available models"""
    response = requests.get(f"{BASE_URL}/models")
    print("Available models:")
    print(json.dumps(response.json(), indent=2))
    return response.json()

def test_chat_completion(model_id, message, stream=False):
    """Test chat completion endpoint"""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"  # If needed
    }

    data = {
        "model": model_id,
        "messages": [
            {"role": "user", "content": message}
        ],
        "stream": stream
    }

    print(f"\n{'='*50}")
    print(f"Testing model: {model_id}")
    print(f"Message: {message}")
    print(f"Streaming: {stream}")
    print(f"{'='*50}\n")

    if stream:
        # Streaming response
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=data,
            stream=True
        )

        client = sseclient.SSEClient(response)
        for event in client.events():
            if event.data != "[DONE]":
                chunk = json.loads(event.data)
                if chunk['choices'][0]['delta'].get('content'):
                    print(chunk['choices'][0]['delta']['content'], end='', flush=True)
        print("\n")
    else:
        # Non-streaming response
        response = requests.post(
            f"{BASE_URL}/chat/completions",
            headers=headers,
            json=data
        )
        result = response.json()
        print("Response:")
        print(result['choices'][0]['message']['content'])

    return response

def test_anythingllm_format():
    """Test the exact format AnythingLLM expects"""
    print("\nTesting AnythingLLM compatible format:")

    # Configuration for AnythingLLM
    config = {
        "Base URL": BASE_URL,
        "API Key": API_KEY,  # Optional
        "Model Selection": {
            "Multi-Agent": "AlpMind Helios MA v1",
            "Simple Wrapper": "AlpMind Artemis SA v1"
        }
    }

    print("\nAnythingLLM Configuration:")
    print(json.dumps(config, indent=2))

    # Test both models
    test_message = "What is the weather like today?"

    # Test Helios MA (multi-agent)
    test_chat_completion("AlpMind Helios MA v1", test_message, stream=True)

    # Test Artemis SA (simple wrapper)
    test_chat_completion("AlpMind Artemis SA v1", test_message, stream=False)

if __name__ == "__main__":
    # Test model listing
    models = test_list_models()

    # Test chat completions with different models
    test_anythingllm_format()

    print("\n✅ OpenAI compatibility tests completed!")
    print("\nTo use with AnythingLLM:")
    print("1. Go to AnythingLLM Settings > LLM Provider")
    print("2. Select 'Custom OpenAI' or 'Generic OpenAI'")
    print(f"3. Set Base URL: {BASE_URL}")
    print("4. Set API Key (if required)")
    print("5. Select model: 'AlpMind Helios MA v1' or 'AlpMind Artemis SA v1'")