from src.document_loader import load_documents
from src.chunker import chunk_documents
from src.embeddings import EmbeddingEngine
from src.vector_store import VectorStore


def main():

    print("Loading documents...\n")

    documents = load_documents()

    if not documents:
        print("No documents found.")
        return

    print(f"Pages loaded: {len(documents)}")

    print("\nCreating chunks...")

    chunks = chunk_documents(documents)

    print(f"Chunks created: {len(chunks)}")

    if not chunks:
        print("No chunks created.")
        return

    print("\nLoading embedding model...")

    embedding_engine = EmbeddingEngine()

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    print("\nGenerating embeddings...")

    embeddings = embedding_engine.embed_documents(
        texts
    )

    print(f"Embedding shape: {embeddings.shape}")

    print("\nCreating FAISS database...")

    vector_store = VectorStore(
        dimension=embedding_engine.dimension
    )

    vector_store.add_documents(
        embeddings,
        chunks
    )

    vector_store.save()

    print("\nFAISS database created successfully.")

    print(
        f"Total stored vectors: "
        f"{vector_store.index.ntotal}"
    )

    print("Metadata saved successfully.")


if __name__ == "__main__":
    main()