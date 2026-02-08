"""
Test script to verify Ollama connection.
Run this to diagnose Ollama issues: python test_ollama.py
"""
import httpx
import json


def test_ollama():
    print("=" * 50)
    print("Testing Ollama Connection")
    print("=" * 50)
    print()

    ollama_url = "http://localhost:11434"

    # Test 1: Check if Ollama is running
    print("1. Checking if Ollama is running...")
    try:
        response = httpx.get(f"{ollama_url}/api/tags", timeout=5.0)
        if response.status_code == 200:
            print("   ✓ Ollama is running")
            data = response.json()
            models = data.get('models', [])
            print(f"   ✓ Found {len(models)} models:")
            for model in models:
                print(f"      - {model['name']}")
        else:
            print(f"   ✗ Ollama returned status code: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ✗ Cannot connect to Ollama: {e}")
        print(f"   Make sure Ollama is running on {ollama_url}")
        return False

    print()

    # Test 2: Test generation with llama3.2:latest
    print("2. Testing text generation with llama3.2:latest...")
    try:
        payload = {
            "model": "llama3.2:latest",
            "prompt": "Say 'Hello, I am working!' and nothing else.",
            "stream": False
        }

        response = httpx.post(
            f"{ollama_url}/api/generate",
            json=payload,
            timeout=30.0
        )

        if response.status_code == 200:
            result = response.json()
            print("   ✓ Generation successful!")
            print(f"   Response: {result.get('response', '')}")
        else:
            print(f"   ✗ Generation failed with status: {response.status_code}")
            print(f"   Error: {response.text}")
            return False

    except Exception as e:
        print(f"   ✗ Generation error: {e}")
        return False

    print()

    # Test 3: Check if model from .env exists
    print("3. Checking model configuration from .env...")
    try:
        with open('backend/.env', 'r') as f:
            env_content = f.read()
            for line in env_content.split('\n'):
                if line.startswith('OLLAMA_MODEL='):
                    configured_model = line.split('=')[1].strip()
                    print(f"   Configured model: {configured_model}")

                    # Check if this model exists
                    model_names = [m['name'] for m in models]
                    if configured_model in model_names:
                        print(f"   ✓ Model '{configured_model}' is available")
                    else:
                        print(f"   ✗ Model '{configured_model}' not found!")
                        print(f"   Available models: {', '.join(model_names)}")
                        print(f"   Suggestion: Update OLLAMA_MODEL in backend/.env")
                        return False
    except Exception as e:
        print(f"   ✗ Error reading .env: {e}")

    print()
    print("=" * 50)
    print("All tests passed! Ollama is ready.")
    print("=" * 50)
    return True


if __name__ == "__main__":
    success = test_ollama()
    if not success:
        print()
        print("Please fix the issues above and try again.")
        exit(1)
