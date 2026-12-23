from unittest.mock import Mock

from langchain_core.messages import HumanMessage

from langgraph.graph import StateGraph, START, END

from src.memory import MemoryManager
from src.query_rewriter import QueryRewriter
from src.state import ChatState


def test_first_question():

    llm = Mock()

    rewriter = QueryRewriter(llm)

    result = rewriter.rewrite(
        "What is pH?",
        []
    )

    assert result == "What is pH?"

    llm.generate.assert_not_called()


def test_follow_up_question():

    llm = Mock()

    llm.generate.return_value = (
        "Give an example of an acid."
    )

    rewriter = QueryRewriter(llm)

    history = [
        HumanMessage(
            content="What are acids?"
        )
    ]

    result = rewriter.rewrite(
        "Give an example.",
        history
    )

    assert result == "Give an example of an acid."

    llm.generate.assert_called_once()


def test_empty_rewrite():

    llm = Mock()

    llm.generate.return_value = ""

    rewriter = QueryRewriter(llm)

    history = [
        HumanMessage(content="What is pH?")
    ]

    result = rewriter.rewrite(
        "Explain it.",
        history
    )

    assert result == "Explain it."


def build_test_graph(memory):

    workflow = StateGraph(ChatState)

    def record_question(state):

        return {
            "messages": [
                HumanMessage(
                    content=state["question"]
                )
            ]
        }

    workflow.add_node(
        "record",
        record_question
    )

    workflow.add_edge(START, "record")
    workflow.add_edge("record", END)

    return workflow.compile(
        checkpointer=memory.get_checkpointer()
    )


def test_persistent_checkpoints(tmp_path):

    db_path = tmp_path / "test.db"

    memory = MemoryManager(db_path)

    try:

        graph = build_test_graph(memory)

        config = memory.get_config("test-session")

        graph.invoke(
            {"question": "What is pH?"},
            config=config
        )

    finally:

        memory.close()

    restored_memory = MemoryManager(db_path)

    try:

        restored_graph = build_test_graph(
            restored_memory
        )

        snapshot = restored_graph.get_state(
            config
        )

        messages = snapshot.values["messages"]

        assert len(messages) == 1

        assert messages[0].content == "What is pH?"

    finally:

        restored_memory.close()


def test_separate_conversations(tmp_path):

    memory = MemoryManager(
        tmp_path / "test.db"
    )

    try:

        graph = build_test_graph(memory)

        config_a = memory.get_config("session-a")

        config_b = memory.get_config("session-b")

        graph.invoke(
            {"question": "What are acids?"},
            config=config_a
        )

        graph.invoke(
            {"question": "What is corrosion?"},
            config=config_b
        )

        history_a = graph.get_state(
            config_a
        ).values["messages"]

        history_b = graph.get_state(
            config_b
        ).values["messages"]

        assert len(history_a) == 1

        assert len(history_b) == 1

        assert history_a[0].content == "What are acids?"

        assert history_b[0].content == "What is corrosion?"

    finally:

        memory.close()