from src.embeddings import EmbeddingEngine
from src.vector_store import VectorStore


class Retriever:

    def __init__(self):

        self.embedding_engine = EmbeddingEngine()

        self.vector_store = VectorStore(
            dimension=self.embedding_engine.dimension
        )

        self.vector_store.load()

    def retrieve(self, query, top_k=5):

        if not query.strip() or top_k <= 0:
            return []

        query_embedding = (
            self.embedding_engine.embed_query(query)
        )

        results = self.vector_store.search(
            query_embedding,
            top_k=top_k
        )

        return results

    def retrieve_linked(
        self,
        query,
        chapter_id,
        document_type=None,
        top_k=3
    ):

        if not query.strip() or not chapter_id or top_k <= 0:
            return []

        query_embedding = (
            self.embedding_engine.embed_query(query)
        )

        results = self.vector_store.search(
            query_embedding,
            top_k=self.vector_store.index.ntotal
        )

        linked_results = []

        for result in results:

            metadata = result["metadata"]

            if metadata.get("chapter_id") != chapter_id:
                continue

            if document_type is not None:

                if metadata.get("document_type") != document_type:
                    continue

            linked_results.append(result)

            if len(linked_results) >= top_k:
                break

        return linked_results