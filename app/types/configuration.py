from pydantic import BaseModel


class ExecutionConfiguration(BaseModel):
    max_feedback_tries: int
