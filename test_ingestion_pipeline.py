from src.document_loader import load_documents
from src.chunker import chunk_documents


def main():
    print("Loading documents...\n")

    documents = load_documents()

    print(f"Total pages loaded: {len(documents)}")

    if not documents:
        print("No readable documents found.")
        return

    print("\nCreating chunks...")

    chunks = chunk_documents(documents)

    print(f"Total chunks created: {len(chunks)}")

    if chunks:
        print("\nSample chunk:\n")
        print(chunks[0]["text"])

        print("\nSample metadata:\n")

        for key, value in chunks[0]["metadata"].items():
            print(f"{key}: {value}")

    print("\nIngestion test completed.")


if __name__ == "__main__":
    main()