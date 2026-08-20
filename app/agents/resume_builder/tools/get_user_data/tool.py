import json
import logging
from pathlib import Path

from langchain.tools import tool

from app.agents.resume_builder.models.user_data import UserData

logger = logging.getLogger(__name__)


@tool
def get_user_data() -> UserData:
    """Read the user's facts from ./user_facts.json. Returns the user's
    personal data, skills, work experience, and projects."""
    path = Path(__file__).resolve().parents[5] / "user_facts.json"
    logger.info("tool call: get_user_data(path=%r)", str(path))
    with path.open() as f:
        data = UserData(**json.load(f))
    logger.info(
        "tool result: get_user_data() -> %d skill groups, %d jobs, %d projects",
        len(data.get("skills", {})),
        len(data.get("experience", [])),
        len(data.get("projects", [])),
    )
    return data
