import json
import re

from src.config import (
    TONE_SKILL_PATH,
    TONE_RULES_PATH
)


class ToneEngine:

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
    def build_instructions(self, question):

        style = self.detect_style(question)

        style_instruction = self.rules[
            "response_styles"
        ][style]

        return f"""
RESPONSE STYLE:

- Be clear, professional and educational.
- Use language suitable for Class 10 students.
- Avoid slang, emojis and unnecessary greetings.
- {style_instruction}
- Use plain text for chemical equations.
- Avoid unnecessary repetition.

Accuracy and grounding rules take priority
over response style.

If the reference material cannot answer the
question, respond exactly:

I don't know.
"""