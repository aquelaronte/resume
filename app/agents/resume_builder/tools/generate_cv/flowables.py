from reportlab.platypus.flowables import Flowable


class ShiftUp(Flowable):
    """Renders a wrapped flowable shifted up by dy points.

    reportlab anchors the first baseline at `frame_top - ascent`, leaving a
    (leading - ascent) gap above the first line. LaTeX starts text flush at the
    top margin, so the name must be pulled up by that gap to match template.tex.
    """

    def __init__(self, inner: Flowable, dy: float) -> None:
        super().__init__()
        self.inner = inner
        self.dy = dy

    def wrap(self, aW, aH):
        self.width, self.height = self.inner.wrap(aW, aH)
        return self.width, self.height

    def draw(self) -> None:
        self.canv.saveState()
        self.canv.translate(0, self.dy)
        self.inner.drawOn(self.canv, 0, 0)
        self.canv.restoreState()


class XShift(Flowable):
    """Renders a wrapped flowable shifted right by dx points."""

    def __init__(self, inner: Flowable, dx: float) -> None:
        super().__init__()
        self.inner = inner
        self.dx = dx

    def wrap(self, aW, aH):
        self.width, self.height = self.inner.wrap(aW, aH)
        return self.width, self.height

    def draw(self) -> None:
        self.canv.saveState()
        self.canv.translate(self.dx, 0)
        self.inner.drawOn(self.canv, 0, 0)
        self.canv.restoreState()


class HeaderStack(Flowable):
    """Name paragraph plus contact line drawn as a single flowable.

    The name is shifted up by ``name_dy`` (matching the reference glyph top at
    the frame top) while the contact line is drawn ``contact_dy`` points above
    the flowable's natural position, so it sits just below the name without
    consuming extra vertical space in the flow (Summary stays at y=88).
    """

    def __init__(
        self, name: Flowable, contact: Flowable, name_dy: float, contact_dy: float
    ) -> None:
        super().__init__()
        self.name = name
        self.contact = contact
        self.name_dy = name_dy
        self.contact_dy = contact_dy

    def wrap(self, aW, aH):
        self.width, self.height = self.name.wrap(aW, aH)
        self.contact.wrap(aW, aH)
        return self.width, self.height

    def draw(self) -> None:
        self.canv.saveState()
        self.canv.translate(0, self.name_dy)
        self.name.drawOn(self.canv, 0, 0)
        self.canv.restoreState()
        self.canv.saveState()
        self.canv.translate(0, self.contact_dy)
        self.contact.drawOn(self.canv, 0, 0)
        self.canv.restoreState()
