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

        if not query.strip():
            return []

        query_embedding = (
            self.embedding_engine.embed_query(query)
        )

        results = self.vector_store.search(
            query_embedding,
            top_k=top_k
        )

        return results