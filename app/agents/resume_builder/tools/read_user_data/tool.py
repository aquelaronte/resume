import json
from pathlib import Path

from langchain.tools import tool

from app.agents.resume_builder.models.user_data import UserData


@tool
def get_user_data(
) -> UserData:
    """Read the user's facts from ./user_facts.json. Returns the user's
    personal data, skills, work experience, and projects."""
    path = Path(__file__).resolve().parents[5] / "user_facts.json"
    with path.open() as f:
        return UserData(**json.load(f))
