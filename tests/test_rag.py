import pytest

from unittest.mock import Mock

from src.input_handler import InputHandler
from src.context_builder import ContextBuilder
from src.prompt_builder import PromptBuilder
from src.chatbot import RAGChatbot


def test_valid_input():

    handler = InputHandler()

    assert handler.process("  What is pH?  ") == "What is pH?"


def test_empty_input():

    handler = InputHandler()

    with pytest.raises(ValueError):
        handler.process("")


def test_invalid_input():

    handler = InputHandler()

    with pytest.raises(ValueError):
        handler.process(123)


def test_long_input():

    handler = InputHandler()

    with pytest.raises(ValueError):
        handler.process("a" * 4001)


def test_context_builder():

    builder = ContextBuilder()

    results = [
        {
            "text": "Acids turn blue litmus red.",
            "metadata": {
                "source": "chapter2.pdf",
                "page": 1,
                "document_type": "notes"
            }
        }
    ]

    context = builder.build(results)

    assert "Source ID: S1" in context
    assert "chapter2.pdf" in context
    assert "Page: 1" in context
    assert "Acids turn blue litmus red." in context


def test_prompt_builder():

    builder = PromptBuilder()

    messages = builder.build(
        "What do acids do to litmus?",
        "Acids turn blue litmus red."
    )

    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"

    assert "I don't know." in messages[0]["content"]
    assert "Acids turn blue litmus red." in messages[1]["content"]


def create_mock_chatbot():

    chatbot = RAGChatbot.__new__(RAGChatbot)

    chatbot.retriever = Mock()
    chatbot.llm = Mock()

    chatbot.input_handler = InputHandler()
    chatbot.context_builder = ContextBuilder()
    chatbot.prompt_builder = PromptBuilder()

    return chatbot


def test_no_retrieved_context():

    chatbot = create_mock_chatbot()

    chatbot.retriever.retrieve.return_value = []

    assert chatbot.answer("Unknown question") == "I don't know."

    chatbot.llm.generate.assert_not_called()


def test_rag_answer():

    chatbot = create_mock_chatbot()

    chatbot.retriever.retrieve.return_value = [
        {
            "text": "Acids turn blue litmus red.",
            "metadata": {
                "source": "chapter2.pdf",
                "page": 1,
                "document_type": "notes"
            }
        }
    ]

    chatbot.llm.generate.return_value = (
        "Acids turn blue litmus red. [S1]"
    )

    response = chatbot.answer(
        "What do acids do to litmus?"
    )

    assert response == "Acids turn blue litmus red. [S1]"

    chatbot.llm.generate.assert_called_once()

    messages = chatbot.llm.generate.call_args.args[0]

    assert "Acids turn blue litmus red." in messages[1]["content"]