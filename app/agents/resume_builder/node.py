from typing import Any

from langchain.messages import HumanMessage

from app.agents.resume_builder.agent import resume_builder_agent
from app.types.state import ExecutionState


def _build_prompt(state: ExecutionState) -> str:
    job_posting = state["job_posting"]

    if state["should_retry"]:
        return (
            "The CV you generated for the job posting was reviewed and needs revision.\n\n"
            f"Job posting:\n{job_posting}\n\n"
            f"Reviewer feedback:\n{state['reviewer_feedback']}\n\n"
            f"Previous CV path: {state['generated_cv']}\n\n"
            f"Previous ATS score: {state['ats_score']} / 1.0\n\n"
            "Regenerate a tailored CV that addresses every point in the feedback."
        )

    return (
        "Analyze the following job posting and generate a tailored CV optimized for "
        "applicant tracking systems (ATS).\n\n"
        f"Job posting:\n{job_posting}"
    )


def resume_builder_node(state: ExecutionState) -> dict[str, Any]:
    prompt = _build_prompt(state)

    result = resume_builder_agent.invoke(
        {"messages": [HumanMessage(content=prompt)]},
        config={"configurable": {"thread_id": state["job_posting"]}},
    )

    generated_cv = result["messages"][-1].content

    return {
        "generated_cv": generated_cv,

        # Reset state
        "should_retry": False,
        "reviewer_feedback": None,
    }
