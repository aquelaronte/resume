import asyncio

from app.tui import app as app_module
from app.tui.app import ChatApp
from app.tui.widgets import AssistantMessage, ErrorMessage

_ORIGINAL_RUN_GRAPH = app_module.run_graph


def _fake_run_graph(job_posting, emit, is_cancelled=lambda: False) -> None:
    emit("task_started", {"name": "resume_builder", "run": 1})
    emit(
        "task_finished",
        {
            "name": "resume_builder",
            "run": 1,
            "error": None,
            "result": {
                "generated_cv": "generated/cv_test.pdf",
                "should_retry": False,
            },
        },
    )
    emit("task_started", {"name": "ats", "run": 1})
    emit(
        "task_finished",
        {
            "name": "ats",
            "run": 1,
            "error": None,
            "result": {
                "ats_score": 0.85,
                "should_retry": False,
                "missing_keywords": [],
            },
        },
    )
    emit("task_started", {"name": "reviewer", "run": 1})
    emit(
        "task_finished",
        {
            "name": "reviewer",
            "run": 1,
            "error": None,
            "result": {
                "suggestions": ["Add a metrics bullet."],
                "issues": [],
                "overall_quality": "Good",
                "should_retry": False,
            },
        },
    )
    emit(
        "finished",
        {
            "state": {
                "job_posting": job_posting,
                "generated_cv": "generated/cv_test.pdf",
                "ats_score": 0.85,
                "missing_keywords": [],
                "overall_quality": "Good",
                "suggestions": ["Add a metrics bullet."],
                "issues": [],
            },
            "stopped": False,
        },
    )


def _fail_run_graph(job_posting, emit, is_cancelled=lambda: False) -> None:
    emit("failed", {"error": "OpenAIError: Missing credentials."})


async def test_chat_flow() -> None:
    app_module.run_graph = _fake_run_graph
    app = ChatApp()
    try:
        async with app.run_test(size=(100, 30)) as pilot:
            assert app.query_one("#chat-log") is not None
            assert app.query_one("#composer") is not None

            composer = app.query_one("#composer")
            composer.focus()
            await pilot.press(*list("Senior Backend Engineer JD"))
            await pilot.press("enter")
            await pilot.pause()

            for _ in range(200):
                if not app._pipeline_running:
                    break
                await pilot.pause()

            assert not app._pipeline_running, "pipeline never finished"
            assert not composer.disabled, "composer should be re-enabled"

            results = [
                msg
                for msg in app.query_one("#chat-log").children
                if isinstance(msg, AssistantMessage)
            ]
            markdown = "\n".join(msg._markdown for msg in results).lower()
            assert "ats score" in markdown, "result message should show ATS score"
    finally:
        app_module.run_graph = _ORIGINAL_RUN_GRAPH


async def test_failure_path() -> None:
    app_module.run_graph = _fail_run_graph
    app = ChatApp()
    try:
        async with app.run_test(size=(100, 30)) as pilot:
            composer = app.query_one("#composer")
            composer.focus()
            await pilot.press(*list("Some job posting"))
            await pilot.press("enter")

            for _ in range(200):
                if not app._pipeline_running:
                    break
                await pilot.pause()

            assert not app._pipeline_running, "pipeline never finished"
            assert not composer.disabled, "composer should be re-enabled"

            errors = [
                msg
                for msg in app.query_one("#chat-log").children
                if isinstance(msg, ErrorMessage)
            ]
            assert errors, "an error message should be shown"
    finally:
        app_module.run_graph = _ORIGINAL_RUN_GRAPH


async def main() -> None:
    await test_chat_flow()
    await test_failure_path()
    print("tui tests passed")


if __name__ == "__main__":
    asyncio.run(main())
