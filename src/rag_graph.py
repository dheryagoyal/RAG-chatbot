from langgraph.graph import StateGraph, START, END

from langchain_core.messages import (
    HumanMessage,
    AIMessage
)

from src.state import ChatState
from src.retriever import Retriever
from src.llm import OllamaLLM
from src.input_handler import InputHandler
from src.context_builder import ContextBuilder
from src.prompt_builder import PromptBuilder
from src.query_rewriter import QueryRewriter
from src.memory import MemoryManager


class RAGGraph:

    def __init__(self):

        self.retriever = Retriever()

        self.llm = OllamaLLM()

        self.input_handler = InputHandler()

        self.context_builder = ContextBuilder()

        self.prompt_builder = PromptBuilder()

        self.query_rewriter = QueryRewriter(
            self.llm
        )

        self.memory = MemoryManager()

        self.graph = self.build_graph()

    def contextualize(self, state):

        question = self.input_handler.process(
            state["question"]
        )

        history = state.get("messages", [])

        rewritten_question = (
            self.query_rewriter.rewrite(
                question,
                history
            )
        )

        return {
            "contextualized_question": rewritten_question
        }

    def retrieve(self, state):

        question = state["contextualized_question"]

        results = self.retriever.retrieve(
            question,
            top_k=5
        )

        teaching_keywords = (
            "lesson plan",
            "learning objective",
            "learning outcome",
            "classroom",
            "teaching",
            "teach",
            "assessment",
            "misconception",
            "prerequisite"
        )

        teaching_query = any(
            keyword in question.lower()
            for keyword in teaching_keywords
        )

        if results and teaching_query:

            chapter_id = results[0]["metadata"].get(
                "chapter_id"
            )

            if chapter_id:

                linked_results = (
                    self.retriever.retrieve_linked(
                        question,
                        chapter_id=chapter_id,
                        document_type="lesson_plan",
                        top_k=3
                    )
                )

                combined = []
                seen = set()

                for result in linked_results + results:

                    chunk_id = result["metadata"]["chunk_id"]

                    if chunk_id not in seen:

                        combined.append(result)
                        seen.add(chunk_id)

                results = combined[:8]

        context = self.context_builder.build(results)

        return {
            "retrieved_documents": results,
            "context": context
        }
    
    def generate(self, state):

        if not state["retrieved_documents"]:

            return {
                "answer": "I don't know."
            }

        messages = self.prompt_builder.build(
            state["contextualized_question"],
            state["context"]
        )

        response = self.llm.generate(messages)

        if not response or not response.strip():

            response = "I don't know."

        return {
            "answer": response.strip()
        }

    def update_history(self, state):

        return {
            "messages": [
                HumanMessage(
                    content=state["question"]
                ),
                AIMessage(
                    content=state["answer"]
                )
            ]
        }

    def build_graph(self):

        workflow = StateGraph(ChatState)

        workflow.add_node(
            "contextualize",
            self.contextualize
        )

        workflow.add_node(
            "retrieve",
            self.retrieve
        )

        workflow.add_node(
            "generate",
            self.generate
        )

        workflow.add_node(
            "update_history",
            self.update_history
        )

        workflow.add_edge(
            START,
            "contextualize"
        )

        workflow.add_edge(
            "contextualize",
            "retrieve"
        )

        workflow.add_edge(
            "retrieve",
            "generate"
        )

        workflow.add_edge(
            "generate",
            "update_history"
        )

        workflow.add_edge(
            "update_history",
            END
        )

        return workflow.compile(
            checkpointer=self.memory.get_checkpointer()
        )

    def answer(self, question, thread_id):

        question = self.input_handler.process(
            question
        )

        config = self.memory.get_config(
            thread_id
        )

        result = self.graph.invoke(
            {
                "question": question
            },
            config=config
        )

        return result["answer"]

    def get_history(self, thread_id):

        config = self.memory.get_config(
            thread_id
        )

        snapshot = self.graph.get_state(
            config
        )

        return snapshot.values.get(
            "messages",
            []
        )

    def close(self):

        self.memory.close()