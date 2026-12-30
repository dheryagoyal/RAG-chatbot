
import pytest

from src.emotion_engine import EmotionEngine


@pytest.fixture(scope="module")
def engine():
    return EmotionEngine()


@pytest.mark.parametrize("text, expected", [

    # Neutral
    ("Explain neutralisation.", "neutral"),
    ("What are acids?", "neutral"),
    ("Balance this chemical equation.", "neutral"),

    # Confusion
    ("I don't understand this.", "confusion"),
    ("I'm confused about acids.", "confusion"),
    ("I don't get it.", "confusion"),
    ("This makes no sense.", "confusion"),
    ("I am lost.", "confusion"),

    # Frustration
    ("I'm frustrated with this.", "frustration"),
    ("I give up.", "frustration"),
    ("I am fed up.", "frustration"),
    ("I keep getting the answer wrong.", "frustration"),

    # Happiness
    ("I finally understood it!", "happiness"),
    ("I am happy.", "happiness"),
    ("I passed!", "happiness"),
    ("I did it!", "happiness"),

    # Excitement
    ("Wow! This is amazing!", "excitement"),
    ("I'm excited to learn.", "excitement"),
    ("This is awesome!", "excitement"),

    # Sadness
    ("I feel terrible.", "sadness"),
    ("I'm disappointed.", "sadness"),
    ("I failed my exam.", "sadness"),

    # Anxiety
    ("I'm worried about my exam.", "anxiety"),
    ("I feel nervous.", "anxiety"),
    ("What if I fail?", "anxiety"),

    # Gratitude
    ("Thank you for helping.", "gratitude"),
    ("Thanks!", "gratitude"),
    ("I appreciate your help.", "gratitude"),

    # Mixed emotions
    (
        "I'm happy I passed but worried about my exam.",
        "mixed"
    ),
    (
        "Thanks, but I am still confused.",
        "mixed"
    ),

    # Negation
    ("I am not sad.", "neutral"),
    ("I am not worried.", "neutral"),
    ("I'm no longer confused.", "neutral"),

    # Empty input
    ("", "neutral")
])
def test_emotion_classification(engine, text, expected):

    result = engine.analyze(text)

    assert result["emotion"] == expected


def test_positive_sentiment(engine):

    result = engine.analyze(
        "This is absolutely wonderful!"
    )

    assert result["sentiment"] == "positive"


def test_negative_sentiment(engine):

    result = engine.analyze(
        "This is absolutely terrible!"
    )

    assert result["sentiment"] == "negative"


def test_sentiment_score_range(engine):

    result = engine.analyze("I am happy.")

    assert -1.0 <= result["compound"] <= 1.0


def test_emotion_intensity(engine):

    result = engine.analyze(
        "I'm extremely frustrated!"
    )

    assert result["intensity"] in {
        "low",
        "moderate",
        "high"
    }


def test_mixed_emotions(engine):

    result = engine.analyze(
        "I'm happy but worried."
    )

    assert "happiness" in result["detected_emotions"]
    assert "anxiety" in result["detected_emotions"]
    assert result["emotion"] == "mixed"


def test_invalid_input(engine):

    result = engine.analyze(None)

    assert result["emotion"] == "neutral"


def test_case_insensitive(engine):

    result = engine.analyze("I AM CONFUSED!")

    assert result["emotion"] == "confusion"


def test_unicode_apostrophe(engine):

    result = engine.analyze("I don’t understand.")

    assert result["emotion"] == "confusion"
