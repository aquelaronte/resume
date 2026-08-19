from textual.binding import Binding
from textual.message import Message
from textual.widgets import TextArea


class ComposerSubmitted(Message):
    """The user submitted the composer."""

    def __init__(self, prompt: str) -> None:
        super().__init__()
        self.prompt = prompt


class Composer(TextArea):
    """Chat input. Enter submits, Shift+Enter inserts a new line."""

    BINDINGS = [
        Binding("enter", "submit", "Send", priority=True),
        Binding("shift+enter", "insert_newline", "New line", priority=True),
    ]

    def __init__(self) -> None:
        super().__init__(
            placeholder=(
                "Paste the job posting to tailor your CV to…  "
                "(Enter to send, Shift+Enter for a new line)"
            ),
            id="composer",
        )

    def action_submit(self) -> None:
        prompt = self.text.strip()
        if not prompt:
            return
        self.post_message(ComposerSubmitted(prompt))

    def action_insert_newline(self) -> None:
        self.insert("\n")
