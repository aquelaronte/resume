import os
import re
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from langchain.tools import tool
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.fonts import addMapping
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import (
    EmbeddedType1Face,
    Font,
    registerFont,
    registerTypeFace,
)
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    KeepTogether,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.flowables import Flowable

from app.models.experience import Experience
from app.models.project import Project
from app.models.skill import Skill
from app.models.user_data import UserData

_CM_DIR = "/usr/local/texlive/2026basic/texmf-dist/fonts"

_BULLET = "\u2022"


def _register_cm_fonts() -> bool:
    """Register Computer Modern Type1 fonts. Returns True on success."""
    try:
        specs = {
            "CMR": "cmr10",
            "CMBX": "cmbx10",
            "CMBX12": "cmbx12",
            "CMTI": "cmti10",
            "CMCSC": "cmcsc10",
            "CMBXT": "cmbxti10",
        }
        for name, base in specs.items():
            afm = Path(_CM_DIR) / "afm/public/amsfonts/cm" / f"{base}.afm"
            pfb = Path(_CM_DIR) / "type1/public/amsfonts/cm" / f"{base}.pfb"
            if not (afm.exists() and pfb.exists()):
                return False
            face = EmbeddedType1Face(afm, pfb)
            registerTypeFace(face)
            registerFont(Font(name, face.name, "WinAnsiEncoding"))
        addMapping("CMR", 0, 0, "CMR")
        addMapping("CMR", 1, 0, "CMBX")
        addMapping("CMR", 0, 1, "CMTI")
        addMapping("CMR", 1, 1, "CMBXT")
        for name in ("CMBX12", "CMCSC"):
            addMapping(name, 0, 0, name)
        return True
    except Exception:
        return False


class _CvLayout:
    """Page geometry and styles matching template.tex."""

    def __init__(self) -> None:
        self.cm_available = _register_cm_fonts()
        if self.cm_available:
            self.reg = "CMR"
            self.bold = "CMBX"
            self.bold12 = "CMBX12"
            self.italic = "CMTI"
            self.small_caps = "CMCSC"
        else:
            self.reg = "Times-Roman"
            self.bold = "Times-Bold"
            self.bold12 = "Times-Bold"
            self.italic = "Times-Italic"
            self.small_caps = "Times-Roman"

        self.left_margin = 36
        self.right_margin = 36
        self.top_margin = 36
        self.bottom_margin = 36
        self.page_w, self.page_h = letter
        self.content_w = self.page_w - self.left_margin - self.right_margin

        # subheading table geometry (matches 0.97\textwidth @ x=47 -> ~570.6)
        self.sub_left_x = 47
        self.sub_right_x = 570.6
        self.sub_table_w = self.sub_right_x - self.sub_left_x

        self.name = ParagraphStyle(
            "name",
            fontName=self.bold12,
            fontSize=24.88,
            leading=29.86,
            alignment=TA_CENTER,
            spaceAfter=0,
        )
        self.section = ParagraphStyle(
            "section",
            fontName=self.small_caps,
            fontSize=12,
            leading=12,
            alignment=TA_LEFT,
            spaceBefore=12,
            spaceAfter=0,
            keepWithNext=True,
        )
        self.body = ParagraphStyle(
            "body",
            fontName=self.reg,
            fontSize=11,
            leading=13.6,
            alignment=TA_LEFT,
        )
        self.bullet = ParagraphStyle(
            "bullet",
            fontName=self.reg,
            fontSize=10,
            leading=12,
            alignment=TA_LEFT,
            leftIndent=35,
            bulletIndent=26,
            spaceAfter=2,
        )
        self.sub_l1 = ParagraphStyle(
            "sub_l1",
            fontName=self.bold,
            fontSize=11,
            leading=14.2,
            alignment=TA_LEFT,
        )
        self.sub_r1 = ParagraphStyle(
            "sub_r1",
            fontName=self.reg,
            fontSize=11,
            leading=14.2,
            alignment=TA_RIGHT,
        )
        self.sub_l2 = ParagraphStyle(
            "sub_l2",
            fontName=self.italic,
            fontSize=10,
            leading=12,
            alignment=TA_LEFT,
        )
        self.sub_r2 = ParagraphStyle(
            "sub_r2",
            fontName=self.italic,
            fontSize=10,
            leading=12,
            alignment=TA_RIGHT,
        )
        self.project_l = ParagraphStyle(
            "project_l",
            fontName=self.reg,
            fontSize=10,
            leading=14,
            alignment=TA_LEFT,
        )
        self.project_r = ParagraphStyle(
            "project_r",
            fontName=self.reg,
            fontSize=10,
            leading=14,
            alignment=TA_RIGHT,
        )
        self.skill_line = ParagraphStyle(
            "skill_line",
            fontName=self.reg,
            fontSize=10,
            leading=12,
            alignment=TA_LEFT,
            leftIndent=self.sub_left_x - self.left_margin,
            spaceAfter=0,
        )


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _section_header(layout: _CvLayout, title: str) -> list:
    return [
        Paragraph(
            f"<font name='{layout.small_caps}'>{_escape(title)}</font>", layout.section
        ),
        HRFlowable(
            width="100%",
            thickness=0.4,
            color=colors.black,
            spaceBefore=0.4,
            spaceAfter=6.0,
        ),
    ]


def _section_lead(layout: _CvLayout, title: str, first: Flowable) -> list:
    header = _section_header(layout, title)
    return [KeepTogether(header + [first])]


class _ShiftUp(Flowable):
    """Renders a wrapped flowable shifted up by dy points.

    reportlab anchors the first baseline at `frame_top - ascent`, leaving a
    (leading - ascent) gap above the first line. LaTeX starts text flush at the
    top margin, so the name must be pulled up by that gap to match template.tex.
    """

    def __init__(self, inner: Flowable, dy: float) -> None:
        super().__init__()
        self.inner = inner
        self.dy = dy

    def wrap(self, avail_width, avail_height):
        self.width, self.height = self.inner.wrap(avail_width, avail_height)
        return self.width, self.height

    def draw(self) -> None:
        self.canv.saveState()
        self.canv.translate(0, self.dy)
        self.inner.drawOn(self.canv, 0, 0)
        self.canv.restoreState()


class _XShift(Flowable):
    """Renders a wrapped flowable shifted right by dx points."""

    def __init__(self, inner: Flowable, dx: float) -> None:
        super().__init__()
        self.inner = inner
        self.dx = dx

    def wrap(self, avail_width, avail_height):
        self.width, self.height = self.inner.wrap(avail_width, avail_height)
        return self.width, self.height

    def draw(self) -> None:
        self.canv.saveState()
        self.canv.translate(self.dx, 0)
        self.inner.drawOn(self.canv, 0, 0)
        self.canv.restoreState()


def _name_block(layout: _CvLayout, name: str) -> Flowable:
    para = Paragraph(
        f"<font name='{layout.bold12}'>{_escape(name)}</font>", layout.name
    )
    return _ShiftUp(para, 7.6)


def _subheading_table(
    layout: _CvLayout,
    left_lines: list[str],
    right_lines: list[str],
    left_styles: list,
    right_styles: list,
) -> Table:
    rows = []
    for l_text, r_text, l_style, r_style in zip(
        left_lines, right_lines, left_styles, right_styles
    ):
        rows.append(
            [
                Paragraph(l_text, l_style) if l_text else "",
                Paragraph(r_text, r_style) if r_text else "",
            ]
        )
    right_w = max(
        (
            pdfmetrics.stringWidth(r, rs.fontName, rs.fontSize) + 2
            for r, rs in zip(right_lines, right_styles)
            if r
        ),
        default=1,
    )
    left_w = layout.sub_table_w - right_w
    t = Table(rows, colWidths=[left_w, right_w], hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (0, -1), "LEFT"),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return t


def _date_range(exp: Experience) -> str:
    return f"{exp.get('start_date', '')} \u2013 {exp.get('end_date', '')}".strip(
        " \u2013"
    )


def _feat_text(feat: dict) -> Optional[str]:
    if feat.get("description"):
        return feat["description"]
    if feat.get("metric"):
        return feat["metric"]
    return None


def _human_language_line(skills: list[Skill]) -> str:
    parts = []
    for s in skills:
        name = s.get("name", "")
        m = re.match(r"^(.*?)\s*\((.*?)\)\s*$", name)
        if m:
            label, level = m.group(1).strip(), m.group(2).strip()
            level = level[:1].upper() + level[1:]
            parts.append(f"<b>{_escape(label)}</b>: {_escape(level)}")
        else:
            parts.append(_escape(name))
    return " | ".join(parts)


@tool
def generate_cv(
    user_data: UserData,
    experience: list[Experience],
    projects: list[Project],
    skills: list[Skill],
    output_dir: str = "generated",
) -> str:
    """Generate a PDF CV from the user's data, replicating the template.tex
    layout. Returns the path to the generated PDF."""
    layout = _CvLayout()

    story = []
    story.append(_name_block(layout, user_data["name"]))
    story.append(Spacer(0, 4))

    description = user_data.get("description", "")
    description = re.sub(r"\s+", " ", description).strip()
    if description:
        story.extend(
            _section_lead(
                layout, "Summary", Paragraph(_escape(description), layout.body)
            )
        )

    if experience:
        first = _XShift(
            _subheading_table(
                layout,
                [
                    f"<b>{_escape(experience[0]['company_name'])}</b>",
                    _escape(experience[0].get("company_description", "")),
                ],
                ["", _date_range(experience[0])],
                [layout.sub_l1, layout.sub_l2],
                [layout.sub_r1, layout.sub_r2],
            ),
            11,
        )
        story.extend(_section_lead(layout, "Experience", first))
        for i, exp in enumerate(experience):
            if i > 0:
                story.append(
                    _XShift(
                        _subheading_table(
                            layout,
                            [
                                f"<b>{_escape(exp['company_name'])}</b>",
                                _escape(exp.get("company_description", "")),
                            ],
                            ["", _date_range(exp)],
                            [layout.sub_l1, layout.sub_l2],
                            [layout.sub_r1, layout.sub_r2],
                        ),
                        11,
                    )
                )
            for feat in exp.get("feats", []):
                text = _feat_text(feat)
                if text:
                    story.append(
                        Paragraph(_escape(text), layout.bullet, bulletText=_BULLET)
                    )

    if projects:
        proj = projects[0]
        first_left = f"<b>{_escape(proj['project_name'])}</b>"
        if proj.get("skills"):
            first_left += f" | <i>{_escape(', '.join(proj['skills']))}</i>"
        first = _XShift(
            _subheading_table(
                layout,
                [first_left],
                [_escape(proj.get("time", ""))],
                [layout.project_l],
                [layout.project_r],
            ),
            11,
        )
        story.extend(_section_lead(layout, "Projects", first))
        for i, proj in enumerate(projects):
            if i > 0:
                left = f"<b>{_escape(proj['project_name'])}</b>"
                if proj.get("skills"):
                    left += f" | <i>{_escape(', '.join(proj['skills']))}</i>"
                story.append(
                    _XShift(
                        _subheading_table(
                            layout,
                            [left],
                            [_escape(proj.get("time", ""))],
                            [layout.project_l],
                            [layout.project_r],
                        ),
                        11,
                    )
                )
            for text in proj.get("feats", []):
                if text:
                    story.append(
                        Paragraph(_escape(text), layout.bullet, bulletText=_BULLET)
                    )

    skill_groups: dict[str, list[str]] = {}
    human_languages: list[Skill] = []
    for s in skills:
        stype = s.get("skill_type", "")
        if stype == "human_languages":
            human_languages.append(s)
        else:
            skill_groups.setdefault(stype, []).append(s.get("name", ""))

    labels = {
        "languages": "Languages",
        "frameworks": "Frameworks",
        "tools": "Developer Tools",
    }
    if skill_groups:
        first_line = None
        for stype, label in labels.items():
            names = skill_groups.get(stype)
            if not names:
                continue
            line = f"<b>{_escape(label)}</b>: {_escape(', '.join(names))}"
            if first_line is None:
                story.extend(
                    _section_lead(
                        layout, "Technical Skills", Paragraph(line, layout.skill_line)
                    )
                )
                first_line = True
            else:
                story.append(Paragraph(line, layout.skill_line))

    if human_languages:
        story.extend(
            _section_lead(
                layout,
                "Languages",
                Paragraph(_human_language_line(human_languages), layout.skill_line),
            )
        )

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    name_slug = re.sub(r"[^A-Za-z0-9]+", "_", user_data["name"]).strip("_")
    out_path = out_dir / f"cv_{name_slug}.pdf"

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

    return str(out_path)


if __name__ == "__main__":
    from app.tools.read_user_facts import (
        read_user_data,
        read_user_experience,
        read_user_projects,
        read_user_skills,
    )

    print(
        generate_cv.invoke(
            {
                "user_data": read_user_data.invoke({}),
                "experience": read_user_experience.invoke({}),
                "projects": read_user_projects.invoke({}),
                "skills": read_user_skills.invoke({}),
            }
        )
    )
