from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from app.tools.read_user_facts import (
    read_user_description,
    read_user_experience,
    read_user_projects,
    read_user_skills,
)

agent = create_agent(
    model=ChatOpenAI(
        model="o4-mini",
    ),
    tools=[
        read_user_projects,
        read_user_skills,
        read_user_experience,
        read_user_description,
    ],
)
