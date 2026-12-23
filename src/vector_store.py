import json
import faiss

from src.config import (
    FAISS_INDEX_PATH,
    METADATA_PATH
)


class VectorStore:

    def __init__(self, dimension=384):

        self.dimension = dimension

        self.index = faiss.IndexFlatIP(dimension)

        self.documents = []

    def add_documents(self, embeddings, documents):

        if len(embeddings) != len(documents):

            raise ValueError(
                "Embedding and document counts do not match."
            )

        if embeddings.shape[1] != self.dimension:

            raise ValueError(
                "Incorrect embedding dimension."
            )

        self.index.add(embeddings)

        self.documents.extend(documents)

    def search(self, query_embedding, top_k=5):

        if self.index.ntotal == 0:
            return []

        top_k = min(top_k, self.index.ntotal)

        scores, indices = self.index.search(
            query_embedding,
            top_k
        )

        results = []

        for score, index in zip(scores[0], indices[0]):

            if index < 0:
                continue

            document = self.documents[index]

            results.append({
                "text": document["text"],
                "metadata": document["metadata"],
                "score": float(score)
            })

        return results

    def save(self):

        FAISS_INDEX_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        faiss.write_index(
            self.index,
            str(FAISS_INDEX_PATH)
        )

        with open(
            METADATA_PATH,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.documents,
                file,
                indent=2,
                ensure_ascii=False
            )

    def load(self):

        self.index = faiss.read_index(
            str(FAISS_INDEX_PATH)
        )

        with open(
            METADATA_PATH,
            "r",
            encoding="utf-8"
        ) as file:

            self.documents = json.load(file)

        if self.index.ntotal != len(self.documents):

            raise ValueError(
                "FAISS index and metadata are inconsistent."
            )

        if self.index.d != self.dimension:

            raise ValueError(
                "Stored embedding dimension is incorrect."
            )