import json
import sys
from pathlib import Path

from langchain.tools import tool

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.models.experience import Experience, Feat
from app.models.project import Project
from app.models.skill import Skill
from app.models.user_data import UserData

with open("user_facts.json", "r", encoding="utf-8") as f:
    USER_DATA = json.load(f)


def _normalize_feat(feat: dict) -> Feat:
    return {
        "domain": feat.get("domain", ""),
        "technologies": feat.get("technologies", feat.get("platforms", [])),
        "impact_type": feat.get(
            "impact_type", feat.get("impact_Type", feat.get("metric_type", ""))
        ),
        "metric": feat.get("metric", ""),
        "description": feat.get("description", feat.get("metric", "")),
        "scope": feat.get("scope", ""),
    }


def _normalize_experience(exp: dict) -> Experience:
    exp = dict(exp)
    exp["feats"] = [_normalize_feat(f) for f in exp.get("feats", [])]
    exp.setdefault("description", "")
    return exp


def _normalize_project(proj: dict) -> Project:
    proj = dict(proj)
    proj.setdefault("feats", [])
    proj.setdefault("description", "")
    return proj


@tool
def read_user_projects() -> list[Project]:
    """Read the user's side projects and their feats."""
    projects = USER_DATA.get("projects", [])

    if not isinstance(projects, list):
        raise Exception("invalid projects data")

    return [_normalize_project(p) for p in projects]


@tool
def read_user_skills() -> list[Skill]:
    """Read the user's technical skills and languages."""
    skills = USER_DATA.get("skills", {})

    if not isinstance(skills, dict):
        raise Exception("invalid skills data")

    result: list[Skill] = []
    for skill_type, names in skills.items():
        if not isinstance(skill_type, str) or not isinstance(names, list):
            raise Exception("invalid skill group")
        for name in names:
            result.append({"skill_type": skill_type, "name": name})

    return result


@tool
def read_user_experience() -> list[Experience]:
    """Read the user's work experience entries."""
    experiences = USER_DATA.get("experience", [])

    if not isinstance(experiences, list):
        raise Exception("invalid experience data")

    return [_normalize_experience(e) for e in experiences]


@tool
def read_user_data() -> UserData:
    """Read the user's short professional description."""
    return USER_DATA.get("user", {})


if __name__ == "__main__":
    print("user data:", read_user_data.invoke({}))
    print("projects:", read_user_projects.invoke({}))
    print("skills:", read_user_skills.invoke({}))
    print("experience:", read_user_experience.invoke({}))
