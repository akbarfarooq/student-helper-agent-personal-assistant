import chainlit as cl
from dotenv import load_dotenv

from agent import ask, build_agent, build_planner


@cl.on_chat_start
async def on_chat_start():
    load_dotenv(override=True)

    try:
        agent = build_agent()
        planner = build_planner()
    except Exception as error:
        await cl.Message(content=f"Configuration error: {error}").send()
        return

    cl.user_session.set("agent", agent)
    cl.user_session.set("planner", planner)
    cl.user_session.set("thread_id", cl.context.session.id)

    await cl.Message(
        content=(
            "## Student Helper Agent\n"
            "Ask about class timings, AI terms, study hours, or quizzes.\n\n"
            "To create a typed study plan, start with `plan:`. For example:\n"
            "`plan: Plan LangChain basics, 1 hour per topic`"
        ),
        author="Student Helper",
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    text = message.content.strip()
    if not text:
        return

    agent = cl.user_session.get("agent")
    planner = cl.user_session.get("planner")
    thread_id = cl.user_session.get("thread_id")

    if text.lower().startswith("plan:"):
        request = text.split(":", 1)[1].strip()
        if not request:
            await cl.Message(content="Add a plan description after `plan:`.").send()
            return

        try:
            result = planner.invoke(
                {"messages": [{"role": "user", "content": request}]}
            )
            plan = result["structured_response"]
            response = (
                "## Study Plan\n\n"
                f"**Topics:** {', '.join(plan.topics)}\n\n"
                f"**Hours per topic:** {plan.hours_per_topic:g}\n\n"
                f"**Total hours:** {plan.total_hours:g}\n\n"
                f"**Tip:** {plan.tip}"
            )
            await cl.Message(content=response, author="Student Helper").send()
        except Exception as error:
            await cl.Message(
                content=f"Plan generation failed: {format_error(error)}",
                author="Student Helper",
            ).send()
        return

    try:
        config = {"configurable": {"thread_id": thread_id}}
        response = ask(agent, text, config)
        await cl.Message(content=response, author="Student Helper").send()
    except Exception as error:
        await cl.Message(
            content=format_error(error),
            author="Student Helper",
        ).send()


def format_error(error: Exception) -> str:
    message = str(error)
    if "API key not valid" in message or "API_KEY_INVALID" in message:
        return "Gemini rejected the API key. Add a valid key to `.env` and restart Chainlit."
    return f"Request failed: {message}"
