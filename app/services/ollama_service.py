import requests
import os


class OllamaService:
    def __init__(self):
        self.host = os.getenv("OLLAMA_HOST", "http://ollama:11434")
        self.default_model = os.getenv("OLLAMA_MODEL", "tinyllama")

    def generate_response(self, prompt, system_prompt=None, model=None):
        """
        Generate a response from Ollama

        Args:
            prompt: The user message/prompt
            system_prompt: System prompt to guide the bot's behavior
            model: The model to use (defaults to tinyllama)

        Returns:
            The generated response text
        """
        if model is None:
            model = self.default_model

        url = f"{self.host}/api/generate"

        # Prepare the full prompt with system context
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\nUser: {prompt}\n\nAssistant:"

        payload = {"model": model, "prompt": full_prompt, "stream": False}

        try:
            response = requests.post(url, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "").strip()
        except requests.exceptions.RequestException as e:
            print(f"Error communicating with Ollama: {e}")
            return "Error: Unable to connect to AI service. Please ensure Ollama is running."
        except Exception as e:
            print(f"Unexpected error: {e}")
            return "Error: An unexpected error occurred."

    def check_model_exists(self, model):
        """Check if a model is available in Ollama"""
        url = f"{self.host}/api/tags"
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            models = response.json().get("models", [])
            return any(m.get("name") == model for m in models)
        except Exception as e:
            print(f"Error checking models: {e}")
            return False

    def pull_model(self, model):
        """Pull a model if it doesn't exist"""
        url = f"{self.host}/api/pull"
        payload = {"name": model}
        try:
            response = requests.post(url, json=payload, timeout=300)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"Error pulling model: {e}")
            return False
