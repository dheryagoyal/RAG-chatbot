from src.llm import OllamaLLM


def main():
    llm = OllamaLLM()

    messages = [
        {
            "role": "user",
            "content": "Explain photosynthesis in three sentences."
        }
    ]

    response = llm.generate(messages)

    print("\nChatbot response:")
    print(response)


if __name__ == "__main__":
    main()