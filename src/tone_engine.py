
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

    EMOTIONAL_INSTRUCTIONS = {

        "neutral": (
            "Maintain a clear and professional "
            "educational tone."
        ),

        "confusion": (
            "Respond patiently. Explain difficult "
            "concepts using simpler language and "
            "smaller logical steps. Do not assume "
            "the student already understands."
        ),

        "frustration": (
            "Briefly acknowledge the difficulty. "
            "Remain calm, patient and constructive. "
            "Break the explanation into manageable "
            "steps without sounding patronizing."
        ),

        "happiness": (
            "Respond warmly and acknowledge the "
            "student's progress when appropriate."
        ),

        "excitement": (
            "Use a positive and enthusiastic "
            "educational tone without exaggeration."
        ),

        "sadness": (
            "Use a gentle and supportive tone. "
            "Avoid judgment, excessive enthusiasm "
            "and dismissive statements."
        ),

        "anxiety": (
            "Use a calm and reassuring tone. "
            "Present information in manageable steps. "
            "Do not make unrealistic promises."
        ),

        "gratitude": (
            "Acknowledge appreciation naturally "
            "and remain helpful."
        ),

        "mixed": (
            "Recognize the combination of positive "
            "and negative emotions when appropriate. "
            "Maintain a balanced, supportive tone."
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

    # Rule-based response style detection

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

    # Semantic and emotional response adaptation

    def build_instructions(
        self,
        question,
        semantic_intent=None,
        emotion="neutral",
        emotion_intensity="low"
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

        emotional_instruction = (
            self.EMOTIONAL_INSTRUCTIONS.get(
                emotion,
                self.EMOTIONAL_INSTRUCTIONS[
                    "neutral"
                ]
            )
        )

        if emotion_intensity == "high":

            intensity_instruction = (
                "Be especially considerate of the "
                "user's expressed emotional state, "
                "without making assumptions about them."
            )

        else:

            intensity_instruction = (
                "Keep emotional acknowledgment "
                "natural and proportionate."
            )

        return f"""
RESPONSE STYLE:

- Be clear, professional and educational.
- Use language suitable for Class 10 students.
- Avoid slang and unnecessary greetings.
- Do not generate emojis yourself.
- {style_instruction}
- {semantic_instruction}
- Respect explicit user formatting and length requests.
- Use plain text for chemical equations.
- Avoid unnecessary repetition.

EMOTIONAL ADAPTATION:

- {emotional_instruction}
- {intensity_instruction}
- Do not explicitly label or diagnose the user's emotions.
- Do not invent personal information about the user.
- Keep the educational question as the primary focus.

Accuracy and grounding rules take priority
over response style and emotional adaptation.

If the reference material cannot answer the
question, respond exactly:

I don't know.
"""
