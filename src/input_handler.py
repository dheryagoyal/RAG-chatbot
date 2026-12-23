class InputHandler:

    def process(self, question):

        if not isinstance(question, str):
            raise ValueError("Question must be text.")

        question = question.strip()

        if not question:
            raise ValueError("Question cannot be empty.")

        if len(question) > 4000:
            raise ValueError("Question is too long.")

        return question