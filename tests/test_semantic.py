
import json

import pytest

from langchain_core.messages import HumanMessage, AIMessage
from src.semantic_engine import SemanticEngine


class MockLLM:

    def __init__(self, response):
        self.response = response
        self.messages = None

    def generate(self, messages):
        self.messages = messages
        return self.response


@pytest.mark.parametrize("intent", [
    "definition",
    "explanation",
    "example",
    "comparison",
    "simplification",
    "step_by_step",
    "detailed",
    "concise",
    "lesson_plan",
    "assessment",
    "out_of_scope",
    "general"
])
def test_valid_intents(intent):

    question = "Explain acids."

    llm = MockLLM(json.dumps({
        "intent": intent,
        "context_type": "standalone",
        "rewritten_question": question
    }))

    result = SemanticEngine(llm).analyze(question)

    assert result["intent"] == intent
    assert result["rewritten_question"] == question


def test_follow_up():

    llm = MockLLM(json.dumps({
        "intent": "example",
        "context_type": "follow_up",
        "rewritten_question":
            "Give an example of neutralisation."
    }))

    history = [
        HumanMessage(content="What is neutralisation?"),
        AIMessage(content="An acid-base reaction.")
    ]

    result = SemanticEngine(llm).analyze(
        "Give me an example of it.",
        history
    )

    assert result["intent"] == "example"
    assert result["context_type"] == "follow_up"
    assert "neutralisation" in result["rewritten_question"]


@pytest.mark.parametrize("context_type", [
    "standalone",
    "topic_switch",
    "ambiguous"
])
def test_preserve_original_question(context_type):

    question = "Explain corrosion."

    llm = MockLLM(json.dumps({
        "intent": "explanation",
        "context_type": context_type,
        "rewritten_question": "Explain acids."
    }))

    result = SemanticEngine(llm).analyze(question)

    assert result["context_type"] == context_type
    assert result["rewritten_question"] == question


@pytest.mark.parametrize("response", [
    "",
    None,
    "Invalid JSON",
    "[]",
    "null",
    "123"
])
def test_invalid_response(response):

    result = SemanticEngine(
        MockLLM(response)
    ).analyze("Explain acids.")

    assert result["intent"] == "general"
    assert result["context_type"] == "standalone"
    assert result["rewritten_question"] == "Explain acids."


def test_invalid_intent():

    llm = MockLLM(json.dumps({
        "intent": "unknown",
        "context_type": "standalone",
        "rewritten_question": "Explain acids."
    }))

    result = SemanticEngine(llm).analyze("Explain acids.")

    assert result["intent"] == "general"


def test_invalid_context_type():

    llm = MockLLM(json.dumps({
        "intent": "definition",
        "context_type": "unknown",
        "rewritten_question": "Explain acids."
    }))

    result = SemanticEngine(llm).analyze("Explain acids.")

    assert result["context_type"] == "standalone"


def test_long_rewrite():

    llm = MockLLM(json.dumps({
        "intent": "example",
        "context_type": "follow_up",
        "rewritten_question": "x" * 5000
    }))

    result = SemanticEngine(llm).analyze(
        "Give another example."
    )

    assert result["rewritten_question"] == (
        "Give another example."
    )


def test_json_code_fence():

    payload = json.dumps({
        "intent": "definition",
        "context_type": "standalone",
        "rewritten_question": "What are acids?"
    })

    response = "```json\n" + payload + "\n```"

    result = SemanticEngine(
        MockLLM(response)
    ).analyze("What are acids?")

    assert result["intent"] == "definition"


def test_history_passed_to_model():

    llm = MockLLM(json.dumps({
        "intent": "example",
        "context_type": "follow_up",
        "rewritten_question": "Give an example of corrosion."
    }))

    history = [
        HumanMessage(content="Explain corrosion.")
    ]

    SemanticEngine(llm).analyze(
        "Give an example.",
        history
    )

    assert "Explain corrosion." in llm.messages[1]["content"]
