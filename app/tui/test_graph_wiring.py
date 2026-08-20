"""Integration test: wire app.tui.worker.run_graph to the real app.graph.

Stubs the model layer (ChatOpenAI / create_agent) so importing app.graph
succeeds without an API key, points the resume-builder agent at a real CV PDF
generated on disk, then runs the TUI worker over the real compiled graph and
asserts the node events and final state flow through correctly.
"""

from __future__ import annotations

import asyncio

# --- Stub the model layer BEFORE app.graph is imported ---------------------

import langchain.agents as _lc_agents
import langchain_openai as _lc_openai
import langchain_openai.chat_models as _lc_openai_models


class _FakeChat:
    """Replaces ChatOpenAI. with_structured_output().invoke(...) for ats/reviewer."""

    def __init__(self, *args, **kwargs):
        pass

    def with_structured_output(self, schema, **kwargs):
        return self

    def invoke(self, messages):
        class _Result:
            ats_score = 0.85
            missing_keywords = []
            approved = True
            issues = []
            suggestions = ["Add a metrics bullet."]
            overall_quality = "Good"

        return _Result()


class _FakeAgent:
    """Replaces the resume_builder agent (create_agent(...))."""

    def __init__(self, cv_path: str) -> None:
        self._cv_path = cv_path

    def invoke(self, inputs, config=None):
        class _Msg:
            content = self._cv_path

        class _Structured:
            generated_cv = self._cv_path

        return {"messages": [_Msg()], "structured_response": _Structured()}


def _fake_create_agent(cv_path: str):
    def _build(model, system_prompt, tools, **kwargs):
        return _FakeAgent(cv_path)

    return _build


_lc_openai.ChatOpenAI = _FakeChat
_lc_openai_models.ChatOpenAI = _FakeChat

# The resume-builder agent is created at import time (langgraph create_agent),
# so build the create_agent stub with a real CV path before app.graph is
# imported.
from app.agents.resume_builder.tools.generate_cv.test import (
    generate_test_cv,
)  # noqa: E402

_CV_PATH = generate_test_cv()
_lc_agents.create_agent = _fake_create_agent(_CV_PATH)

from app.graph import graph  # noqa: E402
from app.tui.worker import run_graph  # noqa: E402


def test_wiring() -> None:
    events: list[tuple[str, dict]] = []

    def emit(kind: str, payload: dict) -> None:
        events.append((kind, payload))

    run_graph("Senior Backend Engineer at a fintech", emit)

    names_started = [
        payload["name"] for kind, payload in events if kind == "task_started"
    ]
    assert "resume_builder" in names_started, "resume_builder node never started"
    assert "ats" in names_started, "ats node never started"
    assert "reviewer" in names_started, "reviewer node never started"

    finished = [(kind, p) for kind, p in events if kind == "finished"]
    assert finished, "no 'finished' event emitted"

    state = finished[-1][1]["state"]
    assert state.get("generated_cv") == _CV_PATH
    assert state.get("ats_score") == 0.85
    assert not finished[-1][1]["stopped"]


def main() -> None:
    test_wiring()
    print("graph wiring test ran")


if __name__ == "__main__":
    main()
