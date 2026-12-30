
from typing import TypedDict, Annotated

from langchain_core.messages import BaseMessage

from langgraph.graph.message import add_messages


class ChatState(TypedDict, total=False):

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]

    question: str

    contextualized_question: str

    semantic_intent: str

    context_type: str

    emotion: str

    sentiment: str

    emotion_intensity: str

    sentiment_score: float

    detected_emotions: list[str]

    retrieved_documents: list[dict]

    context: str

    answer: str

    rejected: bool

    rejection_reason: str
