from textual.widgets import Static


class Spinner(Static):
    """An indeterminate spinner used on running status rows."""

    FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

    def __init__(self) -> None:
        super().__init__(Spinner.FRAMES[0], classes="status-icon")
        self._frame = 0
        self._timer = None

    def start(self) -> None:
        if self._timer is None:
            self._timer = self.set_interval(0.08, self._tick)

    def stop(self) -> None:
        if self._timer is not None:
            self._timer.stop()
            self._timer = None

    def _tick(self) -> None:
        if self._timer is None:
            return
        self._frame = (self._frame + 1) % len(self.FRAMES)
        self.update(self.FRAMES[self._frame])
