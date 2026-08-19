from textual.containers import Horizontal, Vertical
from textual.widgets import Markdown, Static

from app.tui.spinner import Spinner


class UserMessage(Vertical):
    """The user's submitted job posting."""

    def __init__(self, text: str) -> None:
        super().__init__(classes="msg user-msg")
        self._text = text

    def compose(self):
        yield Static("You", classes="msg-header")
        yield Static(self._text, classes="msg-body", markup=False)


class AssistantMessage(Vertical):
    """A rendered pipeline result."""

    def __init__(self, markdown: str) -> None:
        super().__init__(classes="msg assistant-msg")
        self._markdown = markdown

    def compose(self):
        yield Static("✦ Resume Builder", classes="msg-header")
        yield Markdown(self._markdown, classes="msg-body")


class ErrorMessage(Vertical):
    """A failed run."""

    def __init__(self, text: str) -> None:
        super().__init__(classes="msg error-msg")
        self._text = text

    def compose(self):
        yield Static("✗ Error", classes="msg-header error-header")
        yield Static(self._text, classes="msg-body", markup=False)


class NodeStatus(Horizontal):
    """A per-node status row."""

    def __init__(self, label: str, activity: str) -> None:
        super().__init__(classes="node-status")
        self._label = label
        self._activity = activity
        self._done = False
        self._spinner = Spinner()
        self._text = Static(f"{label}  {activity}", classes="status-text", markup=True)

    def compose(self):
        yield self._spinner
        yield self._text

    def on_mount(self) -> None:
        if not self._done:
            self._spinner.start()

    def complete(self, text: str, *, ok: bool = True) -> None:
        self._done = True
        self._spinner.stop()
        self._spinner.update("✓" if ok else "✗")
        self._spinner.set_classes("status-icon " + ("ok" if ok else "fail"))
        self._text.update(text)
