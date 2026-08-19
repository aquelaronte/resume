import re

from reportlab.platypus import Paragraph, Spacer

from app.agents.resume_builder.tools.generate_cv.models.cv import Cv, CvExperience, CvProject

from .blocks import (
    escape,
    header_block,
    section_lead,
    subheading_table,
)
from .flowables import XShift
from .layout import CvLayout

_BULLET = "\u2022"
_SUBHEADING_X = 11


def build_story(
    layout: CvLayout,
    cv: Cv
) -> list:
    story = [header_block(layout, cv)]
    story.append(Spacer(0, 4))
    story.extend(_summary_section(layout, cv))
    story.extend(_experience_section(layout, cv))
    story.extend(_projects_section(layout, cv))
    story.extend(_skills_sections(layout, cv))
    return story


def _summary_section(layout: CvLayout, cv: Cv) -> list:
    summary = cv['summary']
    description = re.sub(r"\s+", " ", summary).strip()
    if not description:
        return []
    return section_lead(
        layout, "Summary", Paragraph(escape(description), layout.body)
    )


def _experience_section(
    layout: CvLayout, cv: Cv
) -> list:
    experience = cv['experience']

    if not cv['experience']:
        return []
    story = section_lead(
        layout, "Experience", _company_subheading(layout, experience[0])
    )
    story.extend(_experience_bullets(layout, experience[0]))
    for exp in experience[1:]:
        story.append(_company_subheading(layout, exp))
        story.extend(_experience_bullets(layout, exp))
    return story


def _company_subheading(layout: CvLayout, exp: CvExperience) -> XShift:
    return XShift(
        subheading_table(
            layout,
            [
                f"<b>{escape(exp['company_name'])}</b>",
                escape(exp.get("company_description", "")),
            ],
            ["", exp['date_range']],
            [layout.sub_l1, layout.sub_l2],
            [layout.sub_r1, layout.sub_r2],
        ),
        _SUBHEADING_X,
    )


def _experience_bullets(layout: CvLayout, exp: CvExperience) -> list:
    out = []
    for bullet in exp.get("bullets", []):
        if bullet:
            out.append(
                Paragraph(escape(bullet), layout.bullet, bulletText=_BULLET)
            )
    return out


def _projects_section(layout: CvLayout, cv: Cv) -> list:
    projects = cv['projects']

    if not projects:
        return []
    story = section_lead(
        layout, "Projects", _project_subheading(layout, projects[0])
    )
    story.extend(_project_bullets(layout, projects[0]))
    for proj in projects[1:]:
        story.append(_project_subheading(layout, proj))
        story.extend(_project_bullets(layout, proj))
    return story


def _project_subheading(layout: CvLayout, proj: CvProject) -> XShift:
    left = f"<b>{escape(proj['project_name'])}</b>"
    if proj.get("skills"):
        left += f" | <i>{escape(', '.join(proj['skills']))}</i>"
    return XShift(
        subheading_table(
            layout,
            [left],
            [],
            [layout.project_l],
            [layout.project_r],
        ),
        _SUBHEADING_X,
    )


def _project_bullets(layout: CvLayout, proj: CvProject) -> list:
    return [
        Paragraph(escape(text), layout.bullet, bulletText=_BULLET)
        for text in proj.get("bullets", [])
        if text
    ]


def _skills_sections(layout: CvLayout, cv: Cv) -> list:
    skills = cv['skills']
    story = []
    for group, group_skills in skills.items():
        line = f"<b>{escape(group)}</b>: {escape(', '.join(group_skills))}"

        story.append(Paragraph(line, layout.skill_line))

    return story
