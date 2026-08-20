from typing_extensions import TypedDict


class CvExperience(TypedDict):
    company_name: str
    location: str
    date_range: str
    role: str
    bullets: list[str]


class CvProject(TypedDict):
    project_name: str
    skills: list[str]
    bullets: list[str]


class CvSkill(TypedDict):
    category: str
    items: list[str]


class Cv(TypedDict):
    name: str
    summary: str
    experience: list[CvExperience]
    projects: list[CvProject]
    skills: list[CvSkill]
