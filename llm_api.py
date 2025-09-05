# llm_api.py
import os
import json
import requests

def call_llm(provider: str, model: str, prompt: str, temperature: float = 0.7, max_tokens: int = 1000):
    """
    Calls a large language model from a specified provider.

    Args:
        provider (str): The LLM provider (e.g., "google", "openai", "anthropic", "ollama").
        model (str): The model name to use.
        prompt (str): The input prompt for the model.
        temperature (float): The sampling temperature.
        max_tokens (int): The maximum number of tokens to generate.

    Returns:
        str: The model's response text.
    """

    # print(f"[LLM API] => Provider: {provider}, Model: {model}")

    if provider == "google":
        # Assumes GOOGLE_API_KEY environment variable is set
        api_key = os.environ.get("GOOGLE_API_KEY")
        # Implementation for Google's Generative AI API (e.g., Gemini)
        # This is a placeholder and will need to be implemented
        raise NotImplementedError("Google provider not yet implemented.")

    elif provider == "openai":
        # Assumes OPENAI_API_KEY environment variable is set
        api_key = os.environ.get("OPENAI_API_KEY")
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        data = {
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=data)
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    elif provider == "anthropic":
        # Assumes ANTHROPIC_API_KEY environment variable is set
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        # Implementation for Anthropic's API (e.g., Claude)
        # This is a placeholder and will need to be implemented
        raise NotImplementedError("Anthropic provider not yet implemented.")
        
    elif provider == "ollama":
        # Assumes the Ollama server is running at http://localhost:11434
        data = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens,
            }
        }
        response = requests.post("http://localhost:11434/api/generate", json=data)
        response.raise_for_status()
        # The response from Ollama is a stream of JSON objects, we'll take the last one
        full_response = ""
        for line in response.iter_lines():
            if line:
                full_response = json.loads(line)["response"]
        return full_response

    else:
        raise ValueError(f"Unknown provider: {provider}")
