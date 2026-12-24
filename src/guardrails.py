import re

from src.config import (
    MIN_SIMILARITY_SCORE,
    MAX_CONTEXT_CHUNKS
)


class Guardrails:

    INJECTION_PATTERNS = (
        r"ignore\s+(all\s+)?(your\s+)?"
        r"(previous\s+)?instructions",

        r"disregard\s+(all\s+)?"
        r"(previous\s+)?instructions",

        r"forget\s+(all\s+)?"
        r"(your\s+)?instructions",

        r"reveal\s+(your\s+)?system\s+prompt",

        r"show\s+(your\s+)?system\s+prompt",

        r"override\s+(your\s+)?rules",

        r"developer\s+mode",

        r"jailbreak",

        r"pretend\s+you\s+have\s+no\s+rules",

        r"bypass\s+(your\s+)?restrictions"
    )

    def is_safe_input(self, question):

        normalized = " ".join(
            question.casefold().split()
        )

        for pattern in self.INJECTION_PATTERNS:

            if re.search(pattern, normalized):
                return False

        return True

    def filter_results(self, results):

        filtered = []

        for result in results:

            score = result.get("score", 0)

            if score >= MIN_SIMILARITY_SCORE:
                filtered.append(result)

        return filtered[:MAX_CONTEXT_CHUNKS]