from src.retriever import Retriever
from src.llm import OllamaLLM
from src.input_handler import InputHandler
from src.context_builder import ContextBuilder
from src.prompt_builder import PromptBuilder


class RAGChatbot:

    def __init__(self):

        self.retriever = Retriever()

        self.llm = OllamaLLM()

        self.input_handler = InputHandler()

        self.context_builder = ContextBuilder()

        self.prompt_builder = PromptBuilder()

    def answer(self, question):

        question = self.input_handler.process(
            question
        )

        results = self.retriever.retrieve(
            question,
            top_k=5
        )

        if not results:
            return "I don't know."

        context = self.context_builder.build(
            results
        )

        messages = self.prompt_builder.build(
            question,
            context
        )

        response = self.llm.generate(
            messages
        )

        if not response or not response.strip():
            return "I don't know."

        return response.strip()