from uuid import uuid4

from src.rag_graph import RAGGraph


def main():

    print("=" * 50)
    print("Educational RAG Chatbot")
    print("=" * 50)

    print("\nInitializing chatbot...")

    chatbot = RAGGraph()

    try:

        thread_id = input(
            "\nEnter conversation ID "
            "(press Enter for new conversation): "
        ).strip()

        if not thread_id:

            thread_id = str(uuid4())

        print(f"\nConversation ID: {thread_id}")

        print("\nChatbot ready!")

        print("\nAvailable commands:")
        print("exit    - Close chatbot")
        print("new     - Start a new conversation")
        print("history - View conversation history")
        print("id      - Show conversation ID")

        while True:

            try:

                question = input("\nYou: ").strip()

                command = question.lower()

                if command == "exit":

                    print("\nChatbot closed.")
                    break

                if command == "new":

                    thread_id = str(uuid4())

                    print("\nNew conversation started.")

                    print(
                        f"Conversation ID: {thread_id}"
                    )

                    continue

                if command == "id":

                    print(
                        f"Conversation ID: {thread_id}"
                    )

                    continue

                if command == "history":

                    history = chatbot.get_history(
                        thread_id
                    )

                    if not history:

                        print("\nNo conversation history.")

                    for message in history:

                        role = (
                            "You"
                            if message.type == "human"
                            else "Chatbot"
                        )

                        print(
                            f"\n{role}: {message.content}"
                        )

                    continue

                response = chatbot.answer(
                    question,
                    thread_id
                )

                print(f"\nChatbot: {response}")

            except ValueError as error:

                print(f"\nInput error: {error}")

            except Exception as error:

                print(f"\nError: {error}")

    except KeyboardInterrupt:

        print("\nChatbot closed.")

    finally:

        chatbot.close()


if __name__ == "__main__":
    main()