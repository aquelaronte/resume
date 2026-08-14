import json
import sys
from pathlib import Path

from langchain.tools import tool

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from app.models.experience import Experience
from app.models.project import Project
from app.models.skill import Skill

with open("user_facts.json", "r", encoding="utf-8") as f:
    USER_DATA = json.load(f)


@tool
def read_user_projects() -> list[Project]:
    """Read the user's side projects and their feats."""
    projects = USER_DATA.get("projects", [])

    if not isinstance(projects, list):
        raise Exception("invalid projects data")

    return projects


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

    return experiences


@tool
def read_user_description() -> str:
    """Read the user's short professional description."""
    return USER_DATA.get("description", "")


if __name__ == "__main__":
    print("description:", read_user_description.invoke({}))
    print("projects:", read_user_projects.invoke({}))
    print("skills:", read_user_skills.invoke({}))
    print("experience:", read_user_experience.invoke({}))
