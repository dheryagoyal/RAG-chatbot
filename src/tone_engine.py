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

        formatting = self.rules["formatting"]

        formatting_instructions = []

        if not formatting["allow_emojis"]:
            formatting_instructions.append(
                "Do not use decorative emojis."
            )

        if not formatting["allow_slang"]:
            formatting_instructions.append(
                "Avoid slang."
            )

        if not formatting["allow_unnecessary_greetings"]:
            formatting_instructions.append(
                "Avoid unnecessary greetings."
            )

        if formatting["preserve_citations"]:
            formatting_instructions.append(
                "Preserve valid source citations."
            )

        if formatting["preserve_scientific_notation"]:
            formatting_instructions.append(
                "Preserve scientific notation."
            )

        formatting_text = "\n".join(
            formatting_instructions
        )

        return f"""
EDUCATIONAL RESPONSE SKILL:

{self.skill}

PERSONALITY:
{self.rules["personality"]}

TONE:
{self.rules["tone"]}

LANGUAGE:
{self.rules["language"]}

RESPONSE STYLE:
{style_instruction}

FORMATTING:
{formatting_text}

IMPORTANT:
These style instructions must never override
evidence requirements, grounding rules,
source citation requirements or the exact
fallback response.
"""