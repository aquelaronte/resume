from typing import Any

from langchain.messages import HumanMessage

from app.agents.resume_builder.agent import resume_builder_agent
from app.agents.resume_builder.helpers.build_prompt import build_resume_builder_prompt
from app.tools.delete_cv import delete_cv
from app.types.state import ExecutionState


def resume_builder_node(state: ExecutionState) -> dict[str, Any]:
    prompt = build_resume_builder_prompt(state)

    result = resume_builder_agent.invoke(
        {"messages": [HumanMessage(content=prompt)]},
    )

    generated_cv = result["messages"][-1].content

    old_cv = state.get("generated_cv")
    if old_cv and old_cv != generated_cv:
        delete_cv.invoke({"cv_path": old_cv})

    return {
        "generated_cv": generated_cv,
        # Reset state
        "should_retry": False,
        "suggestions": None,
        "issues": None,
        "overall_quality": None,
    }
