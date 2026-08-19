from typing_extensions import TypedDict

from app.agents.resume_builder.models.user_data import UserData
from app.agents.resume_builder.tools.get_user_data.tool import get_user_data


class UserContact(TypedDict):
    github: str | None
    linkedin: str | None
    phone: str | None
    email: str | None


def get_user_contact() -> UserContact:
    user_data: UserData = get_user_data.invoke({})

    return UserContact(
        {
            "github": user_data["user"]["github"],
            "linkedin": user_data["user"]["linkedin"],
            "phone": user_data["user"]["phone"],
            "email": user_data["user"]["email"],
        }
    )
