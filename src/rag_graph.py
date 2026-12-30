
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage, AIMessage

from src.state import ChatState
from src.retriever import Retriever
from src.llm import OllamaLLM
from src.input_handler import InputHandler
from src.context_builder import ContextBuilder
from src.prompt_builder import PromptBuilder
from src.query_rewriter import QueryRewriter
from src.semantic_engine import SemanticEngine
from src.emotion_engine import EmotionEngine
from src.emoji_engine import EmojiEngine
from src.memory import MemoryManager
from src.guardrails import Guardrails
from src.evidence_validator import EvidenceValidator
from src.grounding_validator import GroundingValidator
from src.output_handler import OutputHandler
from src.tone_engine import ToneEngine
from src.config import FALLBACK_RESPONSE


class RAGGraph:

    def __init__(self):

        self.retriever = Retriever()
        self.llm = OllamaLLM()

        self.input_handler = InputHandler()
        self.context_builder = ContextBuilder()
        self.prompt_builder = PromptBuilder()

        self.query_rewriter = QueryRewriter(self.llm)
        self.semantic_engine = SemanticEngine(self.llm)

        self.emotion_engine = EmotionEngine()
        self.emoji_engine = EmojiEngine()

        self.guardrails = Guardrails()

        self.evidence_validator = EvidenceValidator(
            self.llm
        )

        self.grounding_validator = GroundingValidator(
            self.llm
        )

        self.output_handler = OutputHandler()
        self.tone_engine = ToneEngine()
        self.memory = MemoryManager()

        self.graph = self.build_graph()

    # Input validation

    def validate_input(self, state):

        question = self.input_handler.process(
            state["question"]
        )

        safe = self.guardrails.is_safe_input(question)

        return {
            "question": question,

            "rejected": not safe,

            "rejection_reason": (
                "" if safe else "Unsafe input"
            ),

            "answer": "",
            "context": "",
            "contextualized_question": "",

            "semantic_intent": "general",
            "context_type": "standalone",

            "emotion": "neutral",
            "sentiment": "neutral",
            "emotion_intensity": "low",
            "sentiment_score": 0.0,
            "detected_emotions": [],

            "retrieved_documents": []
        }

    # Semantic and emotional understanding

    def contextualize(self, state):

        question = state["question"]

        history = state.get("messages", [])

        try:

            analysis = self.semantic_engine.analyze(
                question,
                history
            )

        except Exception as error:

            print(
                "[DEBUG] Semantic analysis failed:",
                str(error),
                flush=True
            )

            analysis = {
                "intent": "general",
                "context_type": "standalone",
                "rewritten_question": question
            }

        intent = analysis["intent"]

        context_type = analysis["context_type"]

        rewritten_question = analysis[
            "rewritten_question"
        ]

        if (
            intent == "general"
            and context_type == "standalone"
            and rewritten_question == question
            and history
        ):

            try:

                rewritten_question = (
                    self.query_rewriter.rewrite(
                        question,
                        history
                    )
                )

            except Exception as error:

                print(
                    "[DEBUG] Query rewriting failed:",
                    str(error),
                    flush=True
                )

                rewritten_question = question

        emotion_analysis = (
            self.emotion_engine.analyze(question)
        )

        safe = self.guardrails.is_safe_input(
            rewritten_question
        )

        print(
            "[DEBUG] Semantic intent:",
            intent,
            flush=True
        )

        print(
            "[DEBUG] Context type:",
            context_type,
            flush=True
        )

        print(
            "[DEBUG] Semantic query:",
            rewritten_question,
            flush=True
        )

        print(
            "[DEBUG] Emotion:",
            emotion_analysis["emotion"],
            flush=True
        )

        print(
            "[DEBUG] Sentiment:",
            emotion_analysis["sentiment"],
            flush=True
        )

        print(
            "[DEBUG] Sentiment score:",
            emotion_analysis["compound"],
            flush=True
        )

        print(
            "[DEBUG] Emotional intensity:",
            emotion_analysis["intensity"],
            flush=True
        )

        return {
            "contextualized_question":
                rewritten_question,

            "semantic_intent": intent,

            "context_type": context_type,

            "emotion":
                emotion_analysis["emotion"],

            "sentiment":
                emotion_analysis["sentiment"],

            "emotion_intensity":
                emotion_analysis["intensity"],

            "sentiment_score":
                emotion_analysis["compound"],

            "detected_emotions":
                emotion_analysis["detected_emotions"],

            "rejected": not safe,

            "rejection_reason": (
                "" if safe else "Unsafe rewritten query"
            )
        }

    # Document retrieval and linking

    def retrieve(self, state):

        question = state["contextualized_question"]

        results = self.retriever.retrieve(
            question,
            top_k=5
        )

        results = self.guardrails.filter_results(
            results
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

        semantic_intent = state.get(
            "semantic_intent",
            "general"
        )

        teaching_query = (
            semantic_intent in {
                "lesson_plan",
                "assessment"
            }
            or any(
                keyword in question.lower()
                for keyword in teaching_keywords
            )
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

                linked_results = (
                    self.guardrails.filter_results(
                        linked_results
                    )
                )

                combined = []
                seen = set()

                for result in linked_results + results:

                    chunk_id = result["metadata"][
                        "chunk_id"
                    ]

                    if chunk_id not in seen:

                        combined.append(result)
                        seen.add(chunk_id)

                results = combined[:8]

        context = self.context_builder.build(results)

        print(
            "[DEBUG] Rewritten question:",
            question,
            flush=True
        )

        print(
            "[DEBUG] Teaching query:",
            teaching_query,
            flush=True
        )

        for result in results:

            print(
                "[DEBUG] Retrieved document:",
                result["metadata"],
                flush=True
            )

        print(
            "[DEBUG] Retrieved context:",
            context,
            flush=True
        )

        print(
            "[DEBUG] Retrieved chunks:",
            len(results),
            flush=True
        )

        return {
            "retrieved_documents": results,

            "context": context,

            "rejected": not bool(results),

            "rejection_reason": (
                "" if results
                else "No relevant documents"
            )
        }

    # Evidence validation

    def validate_evidence(self, state):

        valid = self.evidence_validator.validate(
            state["contextualized_question"],
            state["context"]
        )

        return {
            "rejected": not valid,

            "rejection_reason": (
                "" if valid
                else "Insufficient evidence"
            )
        }

    # Answer generation with adaptive tone

    def generate(self, state):

        messages = self.prompt_builder.build(
            state["contextualized_question"],
            state["context"]
        )

        tone_instructions = (
            self.tone_engine.build_instructions(
                state["question"],

                semantic_intent=state.get(
                    "semantic_intent",
                    "general"
                ),

                emotion=state.get(
                    "emotion",
                    "neutral"
                ),

                emotion_intensity=state.get(
                    "emotion_intensity",
                    "low"
                )
            )
        )

        messages[0]["content"] += (
            "\n\n" + tone_instructions
        )

        response = self.llm.generate(messages)

        if not isinstance(response, str):

            response = FALLBACK_RESPONSE

        if not response.strip():

            response = FALLBACK_RESPONSE

        response = response.strip()

        print(
            "[DEBUG] Generated answer:",
            repr(response),
            flush=True
        )

        return {
            "answer": response
        }

    # Factual grounding validation

    def validate_answer(self, state):

        valid = self.grounding_validator.validate(
            state["contextualized_question"],
            state["answer"],
            state["context"],
            state["retrieved_documents"]
        )

        print(
            "[DEBUG] Grounding validation:",
            valid,
            flush=True
        )

        return {
            "rejected": not valid,

            "rejection_reason": (
                "" if valid
                else "Unsupported answer"
            )
        }

    # Rejected response

    def reject(self, state):

        print(
            "[DEBUG] Rejection reason:",
            state.get("rejection_reason"),
            flush=True
        )

        return {
            "answer": FALLBACK_RESPONSE
        }

    # Final output formatting and emoji adaptation

    def format_output(self, state):

        answer = self.output_handler.format(
            state["answer"],
            state["retrieved_documents"]
        )

        answer = self.emoji_engine.apply(
            answer=answer,

            question=state["question"],

            emotion=state.get(
                "emotion",
                "neutral"
            ),

            intent=state.get(
                "semantic_intent",
                "general"
            )
        )

        return {
            "answer": answer
        }

    # Persistent conversation history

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

    # Conditional routing

    def route(self, state):

        if state.get("rejected", False):

            return "reject"

        return "continue"

    # LangGraph construction

    def build_graph(self):

        workflow = StateGraph(ChatState)

        workflow.add_node(
            "validate_input",
            self.validate_input
        )

        workflow.add_node(
            "contextualize",
            self.contextualize
        )

        workflow.add_node(
            "retrieve",
            self.retrieve
        )

        workflow.add_node(
            "validate_evidence",
            self.validate_evidence
        )

        workflow.add_node(
            "generate",
            self.generate
        )

        workflow.add_node(
            "validate_answer",
            self.validate_answer
        )

        workflow.add_node(
            "reject",
            self.reject
        )

        workflow.add_node(
            "format_output",
            self.format_output
        )

        workflow.add_node(
            "update_history",
            self.update_history
        )

        workflow.add_edge(
            START,
            "validate_input"
        )

        workflow.add_conditional_edges(
            "validate_input",
            self.route,
            {
                "reject": "reject",
                "continue": "contextualize"
            }
        )

        workflow.add_conditional_edges(
            "contextualize",
            self.route,
            {
                "reject": "reject",
                "continue": "retrieve"
            }
        )

        workflow.add_conditional_edges(
            "retrieve",
            self.route,
            {
                "reject": "reject",
                "continue": "validate_evidence"
            }
        )

        workflow.add_conditional_edges(
            "validate_evidence",
            self.route,
            {
                "reject": "reject",
                "continue": "generate"
            }
        )

        workflow.add_edge(
            "generate",
            "validate_answer"
        )

        workflow.add_conditional_edges(
            "validate_answer",
            self.route,
            {
                "reject": "reject",
                "continue": "format_output"
            }
        )

        workflow.add_edge(
            "reject",
            "update_history"
        )

        workflow.add_edge(
            "format_output",
            "update_history"
        )

        workflow.add_edge(
            "update_history",
            END
        )

        return workflow.compile(
            checkpointer=self.memory.get_checkpointer()
        )

    # Public chatbot interface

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

    # Retrieve conversation history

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

    # Close database connection

    def close(self):

        self.memory.close()
