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

        return answer