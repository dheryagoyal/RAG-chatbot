
import json
import re

from src.config import (
    TONE_SKILL_PATH,
    TONE_RULES_PATH
)


class ToneEngine:

    SEMANTIC_STYLE_MAP = {
        "definition": "definition",
        "explanation": "default",
        "example": "default",
        "comparison": "comparison",
        "simplification": "default",
        "step_by_step": "step_by_step",
        "detailed": "detailed",
        "concise": "concise",
        "lesson_plan": "lesson_plan",
        "assessment": "default"
    }

    SEMANTIC_INSTRUCTIONS = {
        "definition": (
            "Begin with a clear definition."
        ),

        "explanation": (
            "Explain the concept logically and clearly."
        ),

        "example": (
            "Provide relevant examples supported "
            "by the reference material."
        ),

        "comparison": (
            "Clearly explain similarities and "
            "differences where relevant."
        ),

        "simplification": (
            "Use simpler vocabulary and short sentences. "
            "Explain difficult terms without changing "
            "their scientific meaning."
        ),

        "step_by_step": (
            "Break the explanation into logical, "
            "numbered steps."
        ),

        "detailed": (
            "Provide a thorough explanation using "
            "the available reference material."
        ),

        "concise": (
            "Keep the answer short and direct."
        ),

        "lesson_plan": (
            "Organize the lesson using supported "
            "objectives, teaching activities and assessments."
        ),

        "assessment": (
            "Provide relevant assessment questions "
            "or activities grounded in the reference material."
        )
    }

    def __init__(self):

        self.skill = TONE_SKILL_PATH.read_text(
            encoding="utf-8-sig"
        )

        self.rules = json.loads(
            TONE_RULES_PATH.read_text(
                encoding="utf-8-sig"
            )
        )

    def detect_style(self, question):

        question = question.casefold()

        if re.search(
            r"\b(briefly|short answer|concise|"
            r"in short|one sentence)\b",
            question
        ):
            return "concise"

        if re.search(
            r"\b(lesson plan|learning objectives?|"
            r"classroom activit(?:y|ies)|"
            r"teaching strategy|assessment)\b",
            question
        ):
            return "lesson_plan"

        if re.search(
            r"\b(step.by.step|each step|"
            r"procedure|how to balance)\b",
            question
        ):
            return "step_by_step"

        if re.search(
            r"\b(compare|comparison|difference|"
            r"distinguish|versus)\b",
            question
        ):
            return "comparison"

        if re.search(
            r"\b(in detail|detailed|elaborate|"
            r"thoroughly)\b",
            question
        ):
            return "detailed"

        if re.search(
            r"\b(what is|what are|define|"
            r"definition)\b",
            question
        ):
            return "definition"

        return "default"

    def build_instructions(
        self,
        question,
        semantic_intent=None
    ):

        rule_style = self.detect_style(question)

        semantic_style = self.SEMANTIC_STYLE_MAP.get(
            semantic_intent,
            "default"
        )

        if rule_style != "default":

            style = rule_style

        else:

            style = semantic_style

        style_instruction = self.rules[
            "response_styles"
        ][style]

        semantic_instruction = (
            self.SEMANTIC_INSTRUCTIONS.get(
                semantic_intent,
                ""
            )
        )

        return f"""
RESPONSE STYLE:

- Be clear, professional and educational.
- Use language suitable for Class 10 students.
- Avoid slang, emojis and unnecessary greetings.
- {style_instruction}
- {semantic_instruction}
- Respect explicit user formatting and length requests.
- Use plain text for chemical equations.
- Avoid unnecessary repetition.

Accuracy and grounding rules take priority
over response style.

If the reference material cannot answer the
question, respond exactly:

I don't know.
"""
