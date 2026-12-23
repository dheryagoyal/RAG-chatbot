import numpy as np

from src.vector_store import VectorStore


def test_add_documents():

    store = VectorStore(dimension=3)

    embeddings = np.array(
        [[1, 0, 0], [0, 1, 0]],
        dtype=np.float32
    )

    documents = [
        {
            "text": "Chemical reactions",
            "metadata": {"source": "chapter1.pdf"}
        },
        {
            "text": "Acids and bases",
            "metadata": {"source": "chapter2.pdf"}
        }
    ]

    store.add_documents(embeddings, documents)

    assert store.index.ntotal == 2
    assert len(store.documents) == 2


def test_similarity_search():

    store = VectorStore(dimension=3)

    embeddings = np.array(
        [[1, 0, 0], [0, 1, 0]],
        dtype=np.float32
    )

    documents = [
        {
            "text": "Chemical reactions",
            "metadata": {"source": "chapter1.pdf"}
        },
        {
            "text": "Acids and bases",
            "metadata": {"source": "chapter2.pdf"}
        }
    ]

    store.add_documents(embeddings, documents)

    query = np.array(
        [[0, 1, 0]],
        dtype=np.float32
    )

    results = store.search(query, top_k=1)

    assert len(results) == 1
    assert results[0]["text"] == "Acids and bases"
    assert np.isclose(results[0]["score"], 1.0)


def test_empty_database():

    store = VectorStore(dimension=3)

    query = np.array(
        [[1, 0, 0]],
        dtype=np.float32
    )

    assert store.search(query) == []