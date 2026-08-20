import logging
from datetime import datetime
from pathlib import Path

from langchain.tools import tool
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
)

from app.agents.resume_builder.tools.generate_cv.story import build_story

from .layout import CvLayout
from .models.cv import Cv

logger = logging.getLogger(__name__)


def _output_path(output_dir: str) -> Path:
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d")
    return out_dir / f"cv_{stamp}.pdf"


def _render(layout: CvLayout, story: list, out_path: Path) -> None:
    doc = BaseDocTemplate(
        str(out_path),
        pagesize=letter,
        leftMargin=layout.left_margin,
        rightMargin=layout.right_margin,
        topMargin=layout.top_margin,
        bottomMargin=layout.bottom_margin,
    )
    frame = Frame(
        layout.left_margin,
        layout.bottom_margin,
        layout.content_w,
        layout.page_h - layout.top_margin - layout.bottom_margin,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )
    doc.addPageTemplates([PageTemplate(id="page", frames=[frame])])
    doc.build(story)


@tool
def generate_cv(cv: Cv, tailored_to_company: str) -> str:
    """Generate a PDF CV from the given cv data, replicating the template.tex
    layout. The CV information must be passed explicitly. Returns the path to
    the generated PDF."""
    logger.info(
        "tool call: generate_cv(tailored_to_company=%r, name=%r, %d exp entries, "
        "%d projects)",
        tailored_to_company,
        cv.get("name"),
        len(cv.get("experience", [])),
        len(cv.get("projects", [])),
    )
    layout = CvLayout()
    story = build_story(layout, cv)
    out_path = _output_path(f"generated/{tailored_to_company}")
    _render(layout, story, out_path)
    logger.info("tool result: generate_cv() -> %s", out_path)
    return str(out_path)
