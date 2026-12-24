class ContextBuilder:

    def build(self, results):

        passages = []

        for index, result in enumerate(results, start=1):

            metadata = result["metadata"]

            passage = (
                f"Source ID: S{index}\n"
                f"Document: {metadata['source']}\n"
                f"Page: {metadata.get('page') or 'Not applicable'}\n"
                f"Document type: {metadata['document_type']}\n"
                f"Chapter: {metadata.get('chapter_title', 'Unknown')}\n"
                f"Chapter ID: {metadata.get('chapter_id', 'Unknown')}\n"
                f"Origin: {metadata.get('origin', 'Unknown')}\n"
                f"Content:\n{result['text']}"
            )

            passages.append(passage)

        return "\n\n".join(passages)