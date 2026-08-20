from typing import Any

from langchain.messages import HumanMessage

from app.agents.resume_builder.agent import resume_builder_agent
from app.agents.resume_builder.helpers.build_prompt import build_resume_builder_prompt
from app.helpers.add_retry import add_retry
from app.types.state import ExecutionState


def resume_builder_node(state: ExecutionState) -> dict[str, Any]:
    prompt = build_resume_builder_prompt(state)

    result = resume_builder_agent.invoke(
        {"messages": [HumanMessage(content=prompt)]},
    )

    generated_cv = result["structured_response"].generated_cv

    return {
        "generated_cv": generated_cv,
        # Reset state
        "should_retry": False,
        "suggestions": None,
        "issues": None,
        "overall_quality": None,
        "retries": add_retry(state["retries"]),
    }
