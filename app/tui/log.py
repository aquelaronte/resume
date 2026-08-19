from typing import Any

from textual.containers import VerticalScroll

from app.tui.widgets import (
    AssistantMessage,
    ErrorMessage,
    NodeStatus,
    UserMessage,
)

WELCOME_MARKDOWN = """\
**Resume Tailor** — chat interface for the CV pipeline.

Paste a job posting below and press **Enter**. The pipeline will:

1. **Resume builder** — generate a tailored CV PDF
2. **ATS scan** — score keyword coverage against the job posting
3. **Reviewer** — review CV quality and request revisions if needed

**Enter** sends · **Shift+Enter** new line · **Ctrl+C** stops a run · **q** quits
"""

NODE_LABELS = {
    "resume_builder": "Resume builder",
    "ats": "ATS scan",
    "reviewer": "Reviewer",
}

NODE_ACTIVITY = {
    "resume_builder": "Tailoring your CV…",
    "ats": "Scanning for ATS keywords…",
    "reviewer": "Reviewing CV quality…",
}


def status_label(name: str, run: int) -> tuple[str, str]:
    label = NODE_LABELS.get(name, name)
    if run > 1:
        label = f"{label} · round {run}"
    return label, NODE_ACTIVITY.get(name, "Working…")


def status_summary(name: str, error: str | None, result: dict) -> str:
    label = NODE_LABELS.get(name, name)
    if error:
        return f"[b]{label}[/b]  [red]{error}[/red]"
    if name == "resume_builder":
        path = result.get("generated_cv") or "?"
        return f"[b]{label}[/b]  generated [b]{path}[/b]"
    if name == "ats":
        score = result.get("ats_score")
        score_txt = f"{score:.2f}" if isinstance(score, (int, float)) else "?"
        missing = result.get("missing_keywords") or []
        if result.get("should_retry"):
            return (
                f"[b]{label}[/b]  score [b]{score_txt}[/b] — "
                f"missing {', '.join(missing) or '—'} ([yellow]retrying[/yellow])"
            )
        return f"[b]{label}[/b]  score [b]{score_txt}[/b] — passed"
    if name == "reviewer":
        quality = result.get("overall_quality") or "?"
        n_suggestions = len(result.get("suggestions") or [])
        n_issues = len(result.get("issues") or [])
        note = (
            " ([yellow]revision requested[/yellow])"
            if result.get("should_retry")
            else ""
        )
        return (
            f"[b]{label}[/b]  quality [b]{quality}[/b] · "
            f"{n_suggestions} suggestions · {n_issues} issues{note}"
        )
    return f"[b]{label}[/b]"


def result_markdown(state: dict[str, Any], stopped: bool) -> str:
    lines: list[str] = []
    if stopped:
        lines.append(
            "**Pipeline stopped early:** the ATS/review loop exceeded the maximum "
            "number of retries."
        )

    cv = state.get("generated_cv")
    lines.append(f"**CV path:** `{cv or '—'}`")

    score = state.get("ats_score")
    if isinstance(score, (int, float)):
        passed = score >= 0.7
        lines.append(
            f"**ATS score:** `{score:.2f} / 1.0` ({'passed' if passed else 'below 0.7'})"
        )

    missing = state.get("missing_keywords") or []
    if missing:
        lines.append(f"**Missing keywords:** {', '.join(missing)}")

    quality = state.get("overall_quality")
    if quality:
        lines.append(f"**Reviewer quality:** {quality}")

    suggestions = state.get("suggestions") or []
    if suggestions:
        lines.append("**Suggestions:**")
        lines.extend(f"- {s}" for s in suggestions)

    issues = state.get("issues") or []
    if issues:
        lines.append("**Issues:**")
        lines.extend(f"- {i}" for i in issues)

    return "\n\n".join(lines)


class ChatLog(VerticalScroll):
    """Scrollable list of chat messages and node status rows."""

    def __init__(self) -> None:
        super().__init__(id="chat-log")
        self._status_rows: dict[tuple[str, int], NodeStatus] = {}

    def clear_chat(self) -> None:
        self._status_rows.clear()
        for child in list(self.children):
            child.remove()

    def welcome(self) -> None:
        self.mount(AssistantMessage(WELCOME_MARKDOWN))
        self._scroll_to_bottom(animate=False)

    def add_user_message(self, text: str) -> None:
        self.mount(UserMessage(text))
        self._scroll_to_bottom()

    def add_result(self, state: dict[str, Any], stopped: bool) -> None:
        self.mount(AssistantMessage(result_markdown(state, stopped)))
        self._scroll_to_bottom()

    def add_error(self, error: str) -> None:
        self.mount(ErrorMessage(error))
        self._scroll_to_bottom()

    def task_started(self, name: str, run: int) -> None:
        label, activity = status_label(name, run)
        row = NodeStatus(label, activity)
        self.mount(row)
        self._status_rows[(name, run)] = row
        self._scroll_to_bottom()

    def task_finished(
        self,
        name: str,
        run: int,
        error: str | None,
        result: dict,
    ) -> None:
        row = self._status_rows.pop((name, run), None)
        if row is None:
            return
        row.complete(status_summary(name, error, result), ok=error is None)
        self._scroll_to_bottom()

    def _scroll_to_bottom(self, *, animate: bool = True) -> None:
        self.scroll_end(animate=animate)
