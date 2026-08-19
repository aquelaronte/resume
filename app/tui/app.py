import threading
from functools import partial
from typing import Any

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.message import Message
from textual.widgets import Footer, Header

from app.tui.composer import Composer, ComposerSubmitted
from app.tui.log import ChatLog
from app.tui.messages import (
    GraphFailed,
    GraphFinished,
    TaskFinished,
    TaskStarted,
)
from app.tui.worker import run_graph

CSS = """
$background: #191817;
$surface: #211f1d;
$panel: #262320;
$primary: #d97757;
$secondary: #8a7d72;
$foreground: #ece7e3;
$text: #ece7e3;
$muted: #9d948c;
$border: #45403a;
$border-blurred: #332f2b;
$success: #7ec699;
$error: #e06c75;
$warning: #e5c07b;

App {
    background: transparent;
}

Header {
    dock: top;
    background: transparent;
    color: $text;
}

#chat-log {
    width: 1fr;
    height: 1fr;
    background: transparent;
    padding: 1 2;
    scrollbar-size-vertical: 1;
}

.msg {
    width: 1fr;
    height: auto;
    border: round $border-blurred;
    background: $surface;
    margin: 0 0 1 0;
    padding: 1 2;
}

.msg-header {
    color: $muted;
    text-style: bold;
    margin-bottom: 1;
}

.user-msg .msg-header {
    color: $muted;
}

.assistant-msg .msg-header {
    color: $primary;
}

.error-msg {
    border: round $error;
}

.error-msg .msg-header {
    color: $error;
}

.msg-body {
    width: 1fr;
}

Markdown {
    background: transparent;
}

.node-status {
    width: 1fr;
    height: auto;
    margin: 0 0 0 2;
    padding: 0 1;
}

.status-icon {
    width: 2;
    text-align: right;
    color: $secondary;
    margin-right: 1;
}

.status-icon.ok {
    color: $success;
}

.status-icon.fail {
    color: $error;
}

.status-text {
    color: $text;
}

#composer {
    dock: bottom;
    height: auto;
    min-height: 3;
    max-height: 10;
    border: none;
    border-top: solid $border;
    background: transparent;
    padding: 1 2;
}

#composer:focus {
    border-top: solid $primary;
}

#composer:disabled {
    background: transparent;
    border-top: solid $border-blurred;
}
"""


class ChatApp(App):
    """Chat over the resume tailoring pipeline."""

    TITLE = "Resume Tailor"
    SUB_TITLE = "CV chat"
    CSS = CSS
    _pipeline_running: bool = False
    ENABLE_COMMAND_PALETTE = False
    BINDINGS = [
        Binding("ctrl+q", "quit", "Quit"),
        Binding("ctrl+c", "interrupt", "Stop", show=False),
        Binding("ctrl+l", "clear", "Clear chat", show=False),
    ]

    def __init__(self) -> None:
        super().__init__()
        self._stop = threading.Event()

    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        yield ChatLog()
        yield Composer()
        yield Footer()

    def on_mount(self) -> None:
        self.query_one(ChatLog).welcome()
        self.query_one(Composer).focus()

    # -- user actions -------------------------------------------------

    def on_composer_submitted(self, event: ComposerSubmitted) -> None:
        if self._pipeline_running:
            self.notify("A run is already in progress.", severity="warning")
            return

        log = self.query_one(ChatLog)
        composer = self.query_one(Composer)
        log.add_user_message(event.prompt)
        composer.text = ""
        composer.disabled = True
        self._pipeline_running = True
        self._stop.clear()

        self.run_worker(
            partial(run_graph, event.prompt, self._emit_from_worker, self._stop.is_set),
            group="graph",
            exclusive=True,
            description="Resume pipeline",
            exit_on_error=False,
            thread=True,
        )

    def action_interrupt(self) -> None:
        if self._pipeline_running:
            self._stop.set()
            self.workers.cancel_group(self, "graph")
            self._finish_run()
            self.query_one(ChatLog).add_error("Run cancelled.")
        else:
            self.exit()

    def action_clear(self) -> None:
        log = self.query_one(ChatLog)
        log.clear_chat()
        log.welcome()

    # -- worker events -------------------------------------------------

    def _emit_from_worker(self, kind: str, payload: dict[str, Any]) -> None:
        message = self._message_for(kind, payload)
        if message is not None:
            self.post_message(message)

    def _message_for(self, kind: str, payload: dict[str, Any]) -> Message | None:
        if kind == "task_started":
            return TaskStarted(payload["name"], payload["run"])
        if kind == "task_finished":
            return TaskFinished(
                payload["name"], payload["run"], payload["error"], payload["result"]
            )
        if kind == "finished":
            return GraphFinished(payload["state"], payload["stopped"])
        if kind == "cancelled":
            return None
        return GraphFailed(payload["error"])

    # -- message handlers ----------------------------------------------

    def on_task_started(self, event: TaskStarted) -> None:
        self.query_one(ChatLog).task_started(event.name, event.run)

    def on_task_finished(self, event: TaskFinished) -> None:
        self.query_one(ChatLog).task_finished(
            event.name, event.run, event.error, event.result
        )

    def on_graph_finished(self, event: GraphFinished) -> None:
        self.query_one(ChatLog).add_result(event.state, event.stopped)
        self._finish_run()

    def on_graph_failed(self, event: GraphFailed) -> None:
        self.query_one(ChatLog).add_error(event.error)
        self._finish_run()

    # -- helpers -------------------------------------------------------

    def _finish_run(self) -> None:
        self._pipeline_running = False
        composer = self.query_one(Composer)
        composer.disabled = False
        composer.focus()
