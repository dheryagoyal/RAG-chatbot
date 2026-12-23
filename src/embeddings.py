import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingEngine:

    def __init__(self):

        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2",
            device="cpu"
        )

        self.dimension = (
            self.model.get_sentence_embedding_dimension()
        )

    def embed_documents(self, texts):

        embeddings = self.model.encode(
            texts,
            batch_size=32,
            show_progress_bar=True,
            normalize_embeddings=True,
            convert_to_numpy=True
        )

        return np.ascontiguousarray(
            embeddings,
            dtype=np.float32
        )

    def embed_query(self, query):

        embedding = self.model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True
        )

        return np.ascontiguousarray(
            embedding,
            dtype=np.float32
        )