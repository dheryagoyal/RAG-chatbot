
import re

from src.config import FALLBACK_RESPONSE


class EmojiEngine:

    EMOTION_EMOJIS = {
        "happiness": "😊",
        "excitement": "🎉",
        "gratitude": "🙂"
    }

    BLOCKED_INTENTS = {
        "lesson_plan",
        "assessment",
        "out_of_scope"
    }

    BLOCKED_EMOTIONS = {
        "confusion",
        "frustration",
        "sadness",
        "anxiety",
        "mixed",
        "neutral"
    }

    def select_emoji(
        self,
        question,
        emotion,
        intent="general"
    ):

        question = question.casefold()

        if intent in self.BLOCKED_INTENTS:

            return ""

        if emotion in self.BLOCKED_EMOTIONS:

            return ""

        if re.search(
            r"\b(?:no emojis?|without emojis?|"
            r"don't use emojis?|formal|professional)\b",
            question
        ):

            return ""

        return self.EMOTION_EMOJIS.get(
            emotion,
            ""
        )

    def apply(
        self,
        answer,
        question,
        emotion,
        intent="general"
    ):

        if not isinstance(answer, str):

            return FALLBACK_RESPONSE

        answer = answer.strip()

        if not answer:

            return FALLBACK_RESPONSE

        if answer == FALLBACK_RESPONSE:

            return answer

        emoji = self.select_emoji(
            question,
            emotion,
            intent
        )

        if not emoji:

            return answer

        if emoji in answer:

            return answer

        return f"{answer} {emoji}"
