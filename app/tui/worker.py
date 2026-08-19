from collections.abc import Callable
from typing import Any

from app.types.state import ExecutionState

MAX_RESUME_BUILDER_RUNS = 4
TASK_TYPE = "tasks"


def _never_cancelled() -> bool:
    return False


def run_graph(
    job_posting: str,
    emit: Callable[[str, dict[str, Any]], None],
    is_cancelled: Callable[[], bool] = _never_cancelled,
) -> None:
    """Run the resume pipeline, emitting node events as they occur.

    Events:
        task_started -> {"name", "run"}
        task_finished -> {"name", "run", "error", "result"}
        finished      -> {"state", "stopped"}
        cancelled     -> {}
        failed        -> {"error"}
    """
    state: ExecutionState = {
        "job_posting": job_posting,
        "generated_cv": None,
        "should_retry": None,
        "ats_score": None,
        "missing_keywords": None,
        "suggestions": None,
        "issues": None,
        "overall_quality": None,
    }
    final_state: dict[str, Any] = {"job_posting": job_posting}
    runs: dict[str, int] = {}
    stopped = False

    try:
        from app.graph import graph

        for chunk in graph.stream(state, stream_mode=TASK_TYPE):
            if is_cancelled():
                emit("cancelled", {})
                return

            if chunk.get("type") != TASK_TYPE:
                continue

            data = chunk.get("data") or {}
            name = data.get("name", "?")
            run = runs.get(name, 0) + 1
            runs[name] = run

            if "result" in data or "error" in data:
                # TaskResultPayload -> node finished.
                if name == "resume_builder" and run > MAX_RESUME_BUILDER_RUNS:
                    stopped = True
                    break
                result = data.get("result") or {}
                final_state.update(result)
                emit(
                    "task_finished",
                    {
                        "name": name,
                        "run": run,
                        "error": data.get("error"),
                        "result": result,
                    },
                )
            else:
                # TaskPayload -> node started.
                emit("task_started", {"name": name, "run": run})
    except Exception as exc:  # noqa: BLE001
        emit("failed", {"error": f"{type(exc).__name__}: {exc}"})
        return

    emit("finished", {"state": final_state, "stopped": stopped})
