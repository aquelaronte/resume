import re
from typing import Optional

from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    Table,
    TableStyle,
)
from reportlab.platypus.flowables import Flowable

from app.agents.resume_builder.helpers.get_user_contact import get_user_contact
from app.agents.resume_builder.tools.generate_cv.models.cv import Cv

from .flowables import ShiftUp, HeaderStack
from .layout import CvLayout


def escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


_VERTICAL_BAR = "<font name='Helvetica-Bold'>|</font>"


def _link_display(url: str) -> str:
    text = re.sub(r"^https?://", "", url)
    text = re.sub(r"^www\.", "", text)
    return text.rstrip("/")


def section_header(layout: CvLayout, title: str) -> list:
    return [
        Paragraph(
            f"<font name='{layout.small_caps}'>{escape(title)}</font>",
            layout.section,
        ),
        HRFlowable(
            width="100%",
            thickness=0.4,
            color=colors.black,
            spaceBefore=2.0,
            spaceAfter=8.0,
        ),
    ]


def section_lead(layout: CvLayout, title: str, first: Flowable) -> list:
    return [KeepTogether(section_header(layout, title) + [first])]


def name_block(layout: CvLayout, name: str) -> Flowable:
    para = Paragraph(f"<font name='{layout.bold12}'>{escape(name)}</font>", layout.name)
    return ShiftUp(para, 7.6)


def _contact_para(layout: CvLayout) -> Optional[Paragraph]:
    parts = []
    user_contact = get_user_contact()

    phone = user_contact.get("phone")
    if phone:
        parts.append(escape(phone))
    email = user_contact.get("email")
    if email:
        parts.append(f'<a href="mailto:{email}"><u>{escape(email)}</u></a>')
    linkedin = user_contact.get("linkedin")
    if linkedin:
        parts.append(
            f'<a href="{linkedin}"><u>{escape(_link_display(linkedin))}</u></a>'
        )
    github = user_contact.get("github")
    if github:
        parts.append(f'<a href="{github}"><u>{escape(_link_display(github))}</u></a>')
    if not parts:
        return None
    return Paragraph(f" {_VERTICAL_BAR} ".join(parts), layout.contact)


def header_block(layout: CvLayout, cv: Cv) -> Flowable:
    """Name plus contact line, drawn as one flowable so the contact line sits
    just below the name (template.tex heading block) without consuming extra
    vertical space in the flow."""
    name = Paragraph(
        f"<font name='{layout.bold12}'>{escape(cv['name'])}</font>",
        layout.name,
    )
    contact = _contact_para(layout)
    if contact is None:
        return ShiftUp(name, 7.6)
    return HeaderStack(name, contact, name_dy=7.6, contact_dy=-2.0)


def subheading_table(
    layout: CvLayout,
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


def human_language_line(skills: list[str]) -> str:
    parts = []
    for s in skills:
        m = re.match(r"^(.*?)\s*\((.*?)\)\s*$", s)
        if m:
            label, level = m.group(1).strip(), m.group(2).strip()
            level = level[:1].upper() + level[1:]
            parts.append(f"<b>{escape(label)}</b>: {escape(level)}")
        else:
            parts.append(escape(s))
    return f" {_VERTICAL_BAR} ".join(parts)
