from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle

from .fonts import register_cm_fonts


class CvLayout:
    """Page geometry and styles matching template.tex."""

    def __init__(self) -> None:
        self.cm_available = register_cm_fonts()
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
        self.contact = ParagraphStyle(
            "contact",
            fontName=self.reg,
            fontSize=10,
            leading=12,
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
