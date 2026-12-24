import re

from src.config import FALLBACK_RESPONSE


class OutputHandler:

    def format(self, answer, results):

        if not isinstance(answer, str):
            return FALLBACK_RESPONSE

        answer = answer.strip()

        if not answer:
            return FALLBACK_RESPONSE

        if answer == FALLBACK_RESPONSE:
            return FALLBACK_RESPONSE

        citations = re.findall(
            r"\[S(\d+)\]",
            answer
        )

        if not citations:
            return FALLBACK_RESPONSE

        sources = []
        seen = set()

        for citation in citations:

            source_number = int(citation)

            if not 1 <= source_number <= len(results):
                return FALLBACK_RESPONSE

            if source_number in seen:
                continue

            seen.add(source_number)

            metadata = results[
                source_number - 1
            ]["metadata"]

            source = metadata.get(
                "source",
                "Unknown document"
            )

            page = metadata.get("page")

            origin = metadata.get(
                "origin",
                "Unknown"
            )

            reference = f"[S{source_number}] {source}"

            if page is not None:
                reference += f", page {page}"

            reference += f" ({origin})"

            sources.append(reference)

        return (
            answer
            + "\n\nSources:\n"
            + "\n".join(sources)
        )