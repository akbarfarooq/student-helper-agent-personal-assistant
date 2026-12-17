import os
from datetime import date

from dotenv import load_dotenv
from langchain.agents import create_agent


def get_current_date() -> str:
    """Return today's date in ISO format."""
    return date.today().isoformat()


def build_agent():
    if not os.getenv("GOOGLE_API_KEY"):
        raise RuntimeError(
            "GOOGLE_API_KEY is missing. Add your Gemini API key to the .env file."
        )

    return create_agent(
        model="google_genai:gemini-2.5-flash-lite",
        tools=[get_current_date],
        system_prompt=(
            "You are a helpful student study assistant. Explain concepts clearly "
            "and step by step. Use the date tool when asked about today's date."
        ),
    )


def main() -> None:
    load_dotenv()

    try:
        agent = build_agent()
    except RuntimeError as error:
        raise SystemExit(str(error)) from error

    print("Student Help Agent (type 'exit' to quit)")
    messages = []

    while True:
        try:
            question = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if question.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        if not question:
            continue

        messages.append({"role": "user", "content": question})
        result = agent.invoke({"messages": messages})
        messages = result["messages"]
        print(f"\nAssistant: {messages[-1].content}")


if __name__ == "__main__":
    main()
