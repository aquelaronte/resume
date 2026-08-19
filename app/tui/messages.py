from textual.message import Message


class TaskStarted(Message):
    """A graph node started executing."""

    def __init__(self, name: str, run: int) -> None:
        super().__init__()
        self.name = name
        self.run = run


class TaskFinished(Message):
    """A graph node finished executing."""

    def __init__(
        self,
        name: str,
        run: int,
        error: str | None,
        result: dict,
    ) -> None:
        super().__init__()
        self.name = name
        self.run = run
        self.error = error
        self.result = result


class GraphFinished(Message):
    """The whole pipeline finished."""

    def __init__(self, state: dict, stopped: bool) -> None:
        super().__init__()
        self.state = state
        self.stopped = stopped


class GraphFailed(Message):
    """The pipeline raised before producing a result."""

    def __init__(self, error: str) -> None:
        super().__init__()
        self.error = error
