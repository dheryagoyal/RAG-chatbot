class ContextBuilder:

    def build(self, results):

        passages = []

        for index, result in enumerate(results, start=1):

            metadata = result["metadata"]

            passage = (
                f"Source ID: S{index}\n"
                f"Document: {metadata['source']}\n"
                f"Page: {metadata['page']}\n"
                f"Document type: {metadata['document_type']}\n"
                f"Content:\n{result['text']}"
            )

            passages.append(passage)

        return "\n\n".join(passages)