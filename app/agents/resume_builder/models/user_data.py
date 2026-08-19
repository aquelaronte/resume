from typing import TypedDict


class UserDescription(TypedDict):
    name: str
    description: str
    github: str | None
    linkedin: str | None
    email: str | None
    phone: str | None


class UserExperienceFeat(TypedDict):
    scope: str | None
    domain: str | None
    technologies: list[str] | None
    impact_type: str | None
    metric: str | None
    description: str | None


class UserExperience(TypedDict):
    company_name: str
    company_description: str
    description: str
    start_date: str
    end_date: str
    feats: list[UserExperienceFeat]


class UserProject(TypedDict):
    project_name: str
    time: str
    skills: list[str]
    description: str | None
    feats: list[str] | None


class UserData(TypedDict):
    user: UserDescription
    skills: dict[str, list[str]]
    experience: list[UserExperience]
    projects: list[UserProject]
