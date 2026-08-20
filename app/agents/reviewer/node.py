from app.agents.reviewer.helpers.build_prompt import build_reviewer_prompt
from app.agents.reviewer.llm import ask_to_reviewer_llm
from app.types.state import ExecutionState


def reviewer_node(state: ExecutionState) -> dict:
    generated_cv = state["generated_cv"]
    assert generated_cv is not None

    prompt = build_reviewer_prompt(
        state["job_posting"], generated_cv, state["ats_score"], state["retries"]
    )

    result = ask_to_reviewer_llm(prompt=prompt)

    return {
        "suggestions": result.suggestions,
        "issues": result.issues,
        "overall_quality": result.overall_quality,
        "should_retry": not result.approved,
    }
