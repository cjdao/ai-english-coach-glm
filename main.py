import sys

from src.config import Config
from src.llm import create_llm_provider


def main():
    config_path = sys.argv[1] if len(sys.argv) > 1 else "config.yaml"
    config = Config(config_path)

    llm = create_llm_provider(config.llm)

    print(f"AI English Coach")
    print(f"LLM: {config.llm.get('provider')} / {config.llm.get('model')}")
    print(f"Context limit: {llm.get_context_limit()} tokens")
    print(f"Type 'quit' to exit.\n")

    messages = []
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("Goodbye!")
            break

        messages.append({"role": "user", "content": user_input})

        try:
            response = llm.chat(messages)
            print(f"\nCoach: {response.content}\n")
            messages.append({"role": "assistant", "content": response.content})
        except Exception as e:
            print(f"\n[Error] {e}\n")
            messages.pop()


if __name__ == "__main__":
    main()
