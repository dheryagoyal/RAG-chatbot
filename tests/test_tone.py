from src.tone_engine import ToneEngine


def test_definition_style():

    engine = ToneEngine()

    assert engine.detect_style(
        "What is oxidation?"
    ) == "definition"


def test_comparison_style():

    engine = ToneEngine()

    assert engine.detect_style(
        "Compare acids and bases."
    ) == "comparison"


def test_step_by_step_style():

    engine = ToneEngine()

    assert engine.detect_style(
        "Explain balancing step by step."
    ) == "step_by_step"


def test_detailed_style():

    engine = ToneEngine()

    assert engine.detect_style(
        "Explain corrosion in detail."
    ) == "detailed"


def test_lesson_plan_style():

    engine = ToneEngine()

    assert engine.detect_style(
        "Create a lesson plan for pH."
    ) == "lesson_plan"


def test_concise_style():

    engine = ToneEngine()

    assert engine.detect_style(
        "Briefly explain rancidity."
    ) == "concise"


def test_default_style():

    engine = ToneEngine()

    assert engine.detect_style(
        "Explain oxidation."
    ) == "default"

def test_grounding_priority():

    engine = ToneEngine()

    instructions = engine.build_instructions(
        "What is oxidation?"
    )

    assert "grounding rules" in instructions

    assert "I don't know." in instructions

    assert "source citations" in instructions

    assert "[S1]" in instructions
