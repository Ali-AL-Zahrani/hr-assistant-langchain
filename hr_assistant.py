import os
import time
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load environment variables (GOOGLE_API_KEY, LANGSMITH_* ) from a local .env file.
# LangChain automatically sends traces to LangSmith when LANGSMITH_TRACING=true.
load_dotenv()
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from hr_tools import (
    get_employee_details,
    check_leave_balance,
    generate_interview_questions,
    get_company_policy,
)

# Safety check: make sure the API key is set
if "GOOGLE_API_KEY" not in os.environ:
    raise EnvironmentError(
        "Please set the GOOGLE_API_KEY environment variable before running."
    )

# Register the tools
tools = [
    get_employee_details,
    check_leave_balance,
    generate_interview_questions,
    get_company_policy,
]

# Map tool names to the actual tool objects (used during execution)
tool_map = {t.name: t for t in tools}

# Load the Gemini model and bind the tools
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite", temperature=0)
llm_with_tools = llm.bind_tools(tools)


def _chunk_text(content) -> str:
    """Gemini stream chunks may be a string or a list of parts. Return plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for part in content:
            if isinstance(part, str):
                parts.append(part)
            elif isinstance(part, dict):
                parts.append(part.get("text", ""))
        return "".join(parts)
    return ""


def _execute_tool_calls(ai_msg, messages):
    """Run every tool the model requested and append the results to messages."""
    for call in ai_msg.tool_calls:
        selected_tool = tool_map.get(call["name"])
        if selected_tool is None:
            # Guard against hallucinated / unknown tool names
            result = f"Error: unknown tool '{call['name']}'"
        else:
            result = selected_tool.invoke(call["args"])
        messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))


def run_assistant(user_input: str) -> str:
    """Single-turn, non-streaming run (used for CLI testing)."""
    messages = [HumanMessage(content=user_input)]
    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)

    if not ai_msg.tool_calls:
        return ai_msg.content

    _execute_tool_calls(ai_msg, messages)
    return llm_with_tools.invoke(messages).content


def stream_assistant(message, history):
    """Multi-turn + streaming run (used by the Gradio interface).

    `history` is the past conversation passed in by Gradio as a list of
    {"role": ..., "content": ...} dictionaries. We rebuild it as LangChain
    messages so the model remembers previous turns.
    """
    # 1) Rebuild conversation memory (multi-turn)
    messages = []
    for turn in history:
        role = turn.get("role")
        content = turn.get("content", "")
        if not content:
            continue
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))
    messages.append(HumanMessage(content=message))

    # 2) Resolve any tool calls (one or more rounds, capped for safety)
    ai_msg = llm_with_tools.invoke(messages)
    messages.append(ai_msg)

    rounds = 0
    while ai_msg.tool_calls and rounds < 3:
        _execute_tool_calls(ai_msg, messages)
        ai_msg = llm_with_tools.invoke(messages)
        messages.append(ai_msg)
        rounds += 1

    final_text = _chunk_text(ai_msg.content)

    # If the model kept requesting tools instead of answering, force a plain
    # text answer using the model WITHOUT tools bound, so it must reply in words.
    if not final_text:
        final_text = _chunk_text(llm.invoke(messages).content)

    if not final_text:
        final_text = "Sorry, I couldn't generate a response. Please try again."

    # 3) Stream the final answer word by word (typing effect)
    partial = ""
    for word in final_text.split(" "):
        partial += word + " "
        yield partial.rstrip()
        time.sleep(0.02)


if __name__ == "__main__":
    print(run_assistant("What is the leave balance for employee E12345?"))
    print("-" * 40)
    print(run_assistant("What is the company policy on remote work?"))
