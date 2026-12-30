
import re

from vaderSentiment.vaderSentiment import (
    SentimentIntensityAnalyzer
)


class EmotionEngine:

    EMOTION_PATTERNS = {

        "confusion": [
            r"\b(?:do not|don't|cannot|can't) understand\b",
            r"\b(?:do not|don't) get (?:it|this|that)\b",
            r"\b(?:i am|i'm|im|still|so) confused\b",
            r"\b(?:i am|i'm|im) lost\b",
            r"\bmakes? no sense\b",
            r"\bnot making sense\b",
            r"\bnot clear to me\b",
            r"\bwhat am i missing\b",
            r"\bhow does that work\b"
        ],

        "frustration": [
            r"\bfrustrat(?:ed|ing|ion)\b",
            r"\bannoy(?:ed|ing)\b",
            r"\bthis is ridiculous\b",
            r"\bi give up\b",
            r"\bfed up\b",
            r"\bsick of\b",
            r"\btried .* times\b",
            r"\bstill (?:can't|cannot) (?:get|solve|understand)\b",
            r"\bkeep getting .* wrong\b",
            r"\bwhy is this so hard\b"
        ],

        "happiness": [
            r"\bhappy\b",
            r"\bfinally understood\b",
            r"\bfinally got it\b",
            r"\bi get it now\b",
            r"\bi understand now\b",
            r"\bproud of myself\b",
            r"\bi passed\b",
            r"\bi did it\b",
            r"\bthat makes sense now\b"
        ],

        "excitement": [
            r"\bexcited\b",
            r"\bamazing\b",
            r"\bawesome\b",
            r"\bfantastic\b",
            r"\bincredible\b",
            r"\bso cool\b",
            r"\bwow\b",
            r"\bcan't wait\b",
            r"\bcannot wait\b"
        ],

        "sadness": [
            r"\bsad\b",
            r"\bupset\b",
            r"\bunhappy\b",
            r"\bdisappointed\b",
            r"\bfeel terrible\b",
            r"\bfeel awful\b",
            r"\bfeel like a failure\b",
            r"\bi failed\b",
            r"\bfeel hopeless\b"
        ],

        "anxiety": [
            r"\banxious\b",
            r"\bworried\b",
            r"\bnervous\b",
            r"\bstressed\b",
            r"\bscared\b",
            r"\bafraid\b",
            r"\bpanicking\b",
            r"\bwhat if i fail\b",
            r"\bexam stress\b"
        ],

        "gratitude": [
            r"\bthank you\b",
            r"\bthanks\b",
            r"\bthank u\b",
            r"\bthx\b",
            r"\bappreciate (?:it|your help)\b",
            r"\bthat really helped\b",
            r"\bthat was helpful\b"
        ]
    }

    NEGATIVE_EMOTIONS = {
        "confusion",
        "frustration",
        "sadness",
        "anxiety"
    }

    POSITIVE_EMOTIONS = {
        "happiness",
        "excitement",
        "gratitude"
    }

    PRIORITY = [
        "anxiety",
        "sadness",
        "frustration",
        "confusion",
        "excitement",
        "happiness",
        "gratitude"
    ]

    def __init__(self):

        self.analyzer = SentimentIntensityAnalyzer()

    def normalize(self, text):

        text = text.casefold()

        text = text.replace("’", "'")

        text = re.sub(r"\s+", " ", text)

        return text.strip()

    def is_negated(self, text, match):

        preceding_text = text[
            max(0, match.start() - 40):
            match.start()
        ]

        return bool(
            re.search(
                r"\b(?:not|never|no longer|"
                r"isn't|aren't|wasn't|"
                r"don't feel|doesn't feel)"
                r"(?:\s+\w+){0,2}\s*$",
                preceding_text
            )
        )

    def detect_emotions(self, text):

        detected = set()

        for emotion, patterns in (
            self.EMOTION_PATTERNS.items()
        ):

            for pattern in patterns:

                matches = re.finditer(
                    pattern,
                    text
                )

                for match in matches:

                    if not self.is_negated(
                        text,
                        match
                    ):

                        detected.add(emotion)

                        break

        return detected

    def analyze(self, text):

        if not isinstance(text, str):

            text = ""

        normalized = self.normalize(text)

        scores = self.analyzer.polarity_scores(
            text
        )

        compound = scores["compound"]

        detected = self.detect_emotions(
            normalized
        )

        positive = (
            detected & self.POSITIVE_EMOTIONS
        )

        negative = (
            detected & self.NEGATIVE_EMOTIONS
        )

        if compound >= 0.05:

            sentiment = "positive"

        elif compound <= -0.05:

            sentiment = "negative"

        else:

            sentiment = "neutral"

        if positive and negative:

            emotion = "mixed"

        elif detected:

            emotion = next(
                candidate
                for candidate in self.PRIORITY
                if candidate in detected
            )

        else:

            emotion = "neutral"

        if emotion == "mixed":

            sentiment = "mixed"

        intensity = abs(compound)

        if detected:

            intensity = max(
                intensity,
                0.35
            )

        if intensity >= 0.70:

            intensity_label = "high"

        elif intensity >= 0.35:

            intensity_label = "moderate"

        else:

            intensity_label = "low"

        return {
            "emotion": emotion,
            "sentiment": sentiment,
            "compound": compound,
            "intensity": intensity_label,
            "detected_emotions": sorted(detected),
            "scores": scores
        }
