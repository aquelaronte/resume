from app.agents.ats.helpers.build_prompt import build_ats_prompt
from app.agents.ats.llm import ask_to_ats_llm
from app.helpers.add_retry import add_retry
from app.types.state import ExecutionState


def ats_node(state: ExecutionState) -> dict:
    generated_cv = state["generated_cv"]
    assert generated_cv is not None

    prompt = build_ats_prompt(state["job_posting"], generated_cv)

    result = ask_to_ats_llm(prompt=prompt)

    if result.approved and result.ats_score > 0.7:
        return {"should_retry": False, "ats_score": result.ats_score}

    return {
        "should_retry": True,
        "ats_score": result.ats_score,
        "missing_keywords": result.missing_keywords,
        "retries": add_retry(state["retries"]),
    }
