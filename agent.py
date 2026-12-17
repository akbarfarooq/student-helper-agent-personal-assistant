import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel, Field


SCHEDULE = {
    "python": "Mon & Wed, 7-9 PM",
    "langchain": "Sat, 3-6 PM",
}

GLOSSARY = {
    "agent": "An LLM that uses tools in a loop",
    "tool": "A function the model can call",
    "memory": "Stored context that lets an agent remember earlier conversation",
    "llm": "A large language model that predicts useful text",
}

QUIZZES = {
    "agent": "What is an agent? Answer: an LLM that uses tools in a loop.",
    "tool": "What is a tool? Answer: a function the model can call.",    
}


@tool
def course_schedule(course: str) -> str:
    """Get the class timing for a course, for example 'python' or 'langchain'."""
    return SCHEDULE.get(course.lower(), "Course not found")


@tool
def define_term(term: str) -> str:
    """Explain an AI term in one simple line."""
    return GLOSSARY.get(term.lower(), "Not in glossary")


@tool
def study_hours(topics: int, hours_per_topic: float) -> str:
    """Estimate the total study hours for a plan."""
    total = topics * hours_per_topic
    return f"{total:g} hours in total"


@tool
def quiz_question(topic: str) -> str:
    """Return a simple quiz question for an AI or study topic."""
    return QUIZZES.get(topic.lower(), "No quiz question is available for that topic.")


class StudyPlan(BaseModel):
    topics: list[str] = Field(description="Topics in a practical study order")
    hours_per_topic: float = Field(description="Recommended hours for each topic")
    total_hours: float = Field(description="Total recommended study hours")
    tip: str = Field(description="One short motivating study tip")


SYSTEM_PROMPT = """You are a friendly Agentic AI teacher.
Use the tools for class timings, AI definitions, study-hour estimates, and quizzes.
Keep answers short and simple for beginners.
Remember the student's name and preferences from this conversation."""


def require_api_key() -> None:
    key = os.getenv("GOOGLE_API_KEY", "").strip()
    if not key or key == "your_gemini_api_key_here":
        raise RuntimeError(
            "GOOGLE_API_KEY is missing or still has a placeholder value. "
            "Add a valid key to the .env file."
        )


def build_agent():
    require_api_key()
    model_name = os.getenv("MODEL_NAME", "gemini-3.5-flash-lite").strip()
    return create_agent(
        model=f"google_genai:{model_name}",
        tools=[course_schedule, define_term, study_hours, quiz_question],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=InMemorySaver(),
    )


def build_planner():
    require_api_key()
    model_name = os.getenv("MODEL_NAME", "gemini-2.5-flash-lite").strip()
    return create_agent(
        model=f"google_genai:{model_name}",
        tools=[study_hours],
        system_prompt="You create short, practical study plans.",
        response_format=StudyPlan,
    )


def ask(agent, text: str, config: dict) -> str:
    result = agent.invoke(
        {"messages": [{"role": "user", "content": text}]},
        config,
    )
    content = result["messages"][-1].content
    if isinstance(content, list):
        return "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict)
        ).strip()
    return str(content)


def make_plan(planner, text: str) -> None:
    result = planner.invoke({"messages": [{"role": "user", "content": text}]})
    plan = result["structured_response"]
    print("\nStudy plan:")
    print("  Topics:", ", ".join(plan.topics))
    print("  Hours per topic:", f"{plan.hours_per_topic:g}")
    print("  Total hours:", f"{plan.total_hours:g}")
    print("  Tip:", plan.tip)


def main() -> None:
    load_dotenv(override=True)

    try:
        agent = build_agent()
        planner = build_planner()
    except RuntimeError as error:
        raise SystemExit(str(error)) from error

    config = {"configurable": {"thread_id": "student-1"}}
    print("Student Helper Agent (type 'exit' or 'quit' to stop)")
    print("Type 'plan: <request>' to create a typed study plan.")

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        if not user_input:
            continue

        try:
            if user_input.lower().startswith("plan:"):
                make_plan(planner, user_input.split(":", 1)[1].strip())
            else:
                print(f"\nAssistant: {ask(agent, user_input, config)}")
        except Exception as error:
            message = str(error)
            if "API key not valid" in message or "API_KEY_INVALID" in message:
                print("\nGemini rejected the API key. Add a valid key to .env and try again.")
            else:
                print(f"\nRequest failed: {message}")


if __name__ == "__main__":
    main()
