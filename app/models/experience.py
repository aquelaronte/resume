from typing import TypedDict


class Feat(TypedDict):
    domain: str
    technologies: list[str]
    impact_type: str
    metric: str
    description: str | None
    scope: str | None


class Experience(TypedDict):
    company_name: str
    company_description: str
    description: str
    start_date: str
    end_date: str
    feats: list[Feat]
