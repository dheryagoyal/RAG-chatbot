from src.retriever import Retriever


def main():

    print("Loading retriever...")

    retriever = Retriever()

    print("Retriever ready.")

    while True:

        query = input("\nEnter your question: ").strip()

        if query.lower() == "exit":
            break

        if not query:
            continue

        results = retriever.retrieve(
            query,
            top_k=5
        )

        if not results:
            print("No results found.")
            continue

        for index, result in enumerate(results, start=1):

            print("\n" + "=" * 60)

            print(f"Result {index}")

            print(
                f"Similarity score: "
                f"{result['score']:.4f}"
            )

            print(
                f"Source: "
                f"{result['metadata']['source']}"
            )

            print(
                f"Page: "
                f"{result['metadata']['page']}"
            )

            print("\nRetrieved text:\n")

            print(result["text"])


if __name__ == "__main__":
    main()