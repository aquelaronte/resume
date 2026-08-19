from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

reviewer_agent = create_agent(
    model=ChatOpenAI(
        model="o4-mini",
    ),
)
