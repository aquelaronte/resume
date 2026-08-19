from enum import Enum


class ExecutionNode(Enum):
    RESUME_BUILDER = "resume_builder"
    ATS = "ats"
    REVIEWER = "reviewer"
