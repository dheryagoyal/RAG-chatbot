from src.chatbot import RAGChatbot


def main():

    print("=" * 50)
    print("Educational RAG Chatbot")
    print("=" * 50)

    print("\nInitializing chatbot...")

    chatbot = RAGChatbot()

    print("\nChatbot ready!")
    print("Type 'exit' to close the chatbot.")

    while True:

        try:

            question = input("\nYou: ").strip()

            if question.lower() == "exit":

                print("\nChatbot closed.")
                break

            response = chatbot.answer(question)

            print(f"\nChatbot: {response}")

        except ValueError as error:

            print(f"\nInput error: {error}")

        except KeyboardInterrupt:

            print("\nChatbot closed.")
            break

        except Exception as error:

            print(f"\nError: {error}")


if __name__ == "__main__":
    main()