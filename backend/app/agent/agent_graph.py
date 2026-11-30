import re
from typing import Any

from langgraph.graph import StateGraph, END

from app.agent.agent_state import AgentState
from app.models.model_router import model_router
from app.rag.answer_generator import answer_generator
from app.tools.tool_executor import tool_executor


def extract_calculation_expression(question: str):
    expression = question.lower().strip()

    # Handle square root in natural language.
    expression = re.sub(
        r"^(?:please\s+)?(?:calculate\s+)?square root of\s+",
        "sqrt(",
        expression,
    )

    if expression.startswith("sqrt("):
        expression = expression.rstrip("?.! ") + ")"
        expression = expression.replace("))", ")")
        return expression

    # Remove common question prefixes.
    expression = re.sub(
        r"^(?:please\s+)?(?:calculate|compute|evaluate)\s+",
        "",
        expression,
    )

    expression = re.sub(
        r"^(?:what is|what's|how much is)\s+",
        "",
        expression,
    )

    # Convert natural-language operators.
    replacements = [
        (r"\bmultiplied by\b", "*"),
        (r"\bdivided by\b", "/"),
        (r"\btimes\b", "*"),
        (r"\bplus\b", "+"),
        (r"\bminus\b", "-"),
        (r"\bto the power of\b", "**"),
        (r"\bpower of\b", "**"),
    ]

    for pattern, replacement in replacements:
        expression = re.sub(pattern, replacement, expression)

    expression = expression.rstrip("?.! ")
    expression = expression.replace("^", "**")

    return expression.strip()


def classify_request(state: AgentState):
    question = state.get("question", "").strip()
    lowered = question.lower()

    document_keywords = (
        "according to the document",
        "according to the file",
        "in the document",
        "in my documents",
        "uploaded document",
        "from the document",
        "based on the document",
        "compare my documents",
    )

    coding_keywords = (
        "write code", "generate code", "coding",
        "programming", "write a program", "build a program",
        "debug", "fix this code", "refactor",
        "implement", "python code", "javascript code",
        "sql query", "html code", "css code",
        "write a function", "create a function",
        "write a class", "algorithm",
    )

    reasoning_keywords = (
        "reasoning", "think through", "step by step",
        "logical reasoning", "deduce", "prove that",
        "solve this problem", "complex problem",
        "explain why", "reason carefully",
    )

    analysis_keywords = (
        "analyze", "analysis", "evaluate",
        "pros and cons", "trade-offs",
        "assess", "detailed comparison",
        "break down this topic", "strategic analysis",
    )

    creative_keywords = (
        "write a story", "creative story", "creative writing",
        "write a poem", "brainstorm",
        "fictional story", "marketing copy",
        "write a blog",
    )

    expression = extract_calculation_expression(question)

    has_numbers = bool(re.search(r"\d", expression))
    has_operation = bool(
        re.search(
            r"[+*/%()]|(?<!\*)-(?!\*)|\*\*|"
            r"\b(?:sqrt|abs|round|ceil|floor|sin|cos|tan|log|log10)\s*\(",
            expression,
        )
    )

    if any(word in lowered for word in document_keywords):
        task = "document_qa"
        action = "document_qa"

    elif any(word in lowered for word in coding_keywords):
        task = "coding"
        action = "chat"

    elif has_numbers and has_operation:
        task = "calculation"
        action = "calculator"

    elif any(word in lowered for word in reasoning_keywords):
        task = "reasoning"
        action = "chat"

    elif any(word in lowered for word in analysis_keywords):
        task = "analysis"
        action = "chat"

    elif any(word in lowered for word in creative_keywords):
        task = "creative_writing"
        action = "chat"

    else:
        task = "chat"
        action = "chat"

    return {
        "task": task,
        "next_action": action,
        "calculation_expression": expression,
        "status": "classified",
    }

async def normal_chat_node(state: AgentState):
    try:
        messages = [
            {
                "role": "system",
                "content": (
                    "You are SovereignAI, a private on-premise AI assistant. "
                    "Give clear, helpful and accurate answers. "
                    "Do not claim to have accessed company documents "
                    "unless document retrieval was performed."
                ),
            }
        ]

        messages.extend(state.get("conversation_history", []))

        messages.append({
            "role": "user",
            "content": state["question"],
        })

        response = await model_router.chat(
            messages=messages,
            task=state.get("task", "chat"),
            model=state.get("model"),
        )

        answer = response.get("message", {}).get("content", "")

        return {
            "final_answer": answer,
            "grounded": False,
            "status": "completed",
            "errors": [],
        }

    except Exception as exc:
        return {
            "final_answer": "I could not generate a response. Please try again.",
            "status": "failed",
            "errors": [str(exc)],
        }


async def document_qa_node(state: AgentState):
    try:
        result = await answer_generator.answer(
            question=state["question"],
            conversation_history=state.get(
                "conversation_history", []
            ),
            model=state.get("model"),
        )

        return {
            "final_answer": result.get("answer", ""),
            "sources": result.get("sources", []),
            "retrieved_documents": result.get("sources", []),
            "grounded": result.get("grounded", False),
            "status": "completed",
            "errors": [],
        }

    except Exception as exc:
        return {
            "final_answer": (
                "I could not retrieve an answer from the documents."
            ),
            "status": "failed",
            "errors": [str(exc)],
        }


async def calculator_node(state: AgentState):
    try:
        expression = state.get("calculation_expression", "")

        result = await tool_executor.execute(
            tool_name="calculator",
            arguments={
                "expression": expression,
            },
        )

        calculation = result.get("result", {})
        numeric_result = calculation.get("result")

        return {
            "final_answer": f"The answer is {numeric_result}.",
            "tool_name": "calculator",
            "tool_results": [result],
            "grounded": False,
            "status": "completed",
            "errors": [],
        }

    except Exception as exc:
        return {
            "final_answer": (
                "I could not perform that calculation. "
                "Please provide a valid mathematical expression."
            ),
            "status": "failed",
            "errors": [str(exc)],
        }


def route_request(state: AgentState):
    action = state.get("next_action", "chat")

    if action == "document_qa":
        return "document_qa"

    if action == "calculator":
        return "calculator"

    return "chat"


def build_agent_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("classify", classify_request)
    workflow.add_node("chat", normal_chat_node)
    workflow.add_node("document_qa", document_qa_node)
    workflow.add_node("calculator", calculator_node)

    workflow.set_entry_point("classify")

    workflow.add_conditional_edges(
        "classify",
        route_request,
        {
            "chat": "chat",
            "document_qa": "document_qa",
            "calculator": "calculator",
        },
    )

    workflow.add_edge("chat", END)
    workflow.add_edge("document_qa", END)
    workflow.add_edge("calculator", END)

    return workflow.compile()


agent_graph = build_agent_graph()


async def run_agent(
    question: str,
    conversation_id: str | None = None,
    conversation_history: list[dict[str, Any]] | None = None,
    model: str | None = None,
):
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    initial_state = {
        "question": question.strip(),
        "conversation_id": conversation_id,
        "conversation_history": conversation_history or [],
        "model": model,
        "task": "chat",
        "next_action": "chat",
        "sources": [],
        "tool_results": [],
        "errors": [],
        "grounded": False,
        "status": "pending",
    }

    return await agent_graph.ainvoke(initial_state)



