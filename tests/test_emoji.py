
import pytest

from src.emoji_engine import EmojiEngine
from src.config import FALLBACK_RESPONSE


@pytest.fixture
def engine():
    return EmojiEngine()


@pytest.mark.parametrize("emotion, expected", [
    ("happiness", "😊"),
    ("excitement", "🎉"),
    ("gratitude", "🙂"),
    ("neutral", ""),
    ("confusion", ""),
    ("frustration", ""),
    ("sadness", ""),
    ("anxiety", ""),
    ("mixed", "")
])
def test_emoji_selection(engine, emotion, expected):

    result = engine.select_emoji(
        "Explain acids.",
        emotion
    )

    assert result == expected


@pytest.mark.parametrize("intent", [
    "lesson_plan",
    "assessment",
    "out_of_scope"
])
def test_formal_intents(engine, intent):

    result = engine.select_emoji(
        "This is amazing!",
        "excitement",
        intent
    )

    assert result == ""


def test_no_emoji_request(engine):

    result = engine.select_emoji(
        "Explain acids without emojis.",
        "happiness"
    )

    assert result == ""


def test_fallback_preserved(engine):

    result = engine.apply(
        FALLBACK_RESPONSE,
        "Amazing!",
        "excitement"
    )

    assert result == FALLBACK_RESPONSE


def test_emoji_application(engine):

    result = engine.apply(
        "Great work!",
        "I finally understood!",
        "happiness"
    )

    assert result == "Great work! 😊"


def test_duplicate_prevention(engine):

    result = engine.apply(
        "Great work! 😊",
        "I finally understood!",
        "happiness"
    )

    assert result == "Great work! 😊"


def test_invalid_answer(engine):

    result = engine.apply(
        None,
        "Explain acids.",
        "neutral"
    )

    assert result == FALLBACK_RESPONSE


def test_empty_answer(engine):

    result = engine.apply(
        "",
        "Explain acids.",
        "neutral"
    )

    assert result == FALLBACK_RESPONSE
