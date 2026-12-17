from ollama import Client
from src.config import OLLAMA_HOST, OLLAMA_MODEL


class OllamaLLM:

    def __init__(self):
        self.client = Client(host=OLLAMA_HOST)
        self.model = OLLAMA_MODEL

    def generate(self, messages):
        response = self.client.chat(
            model=self.model,
            messages=messages,
            options={
                "temperature": 0.2
            }
        )

        return response.message.content