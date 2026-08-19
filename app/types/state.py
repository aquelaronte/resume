from typing import TypedDict


class ExecutionState(TypedDict):
    job_posting: str  # Input data

    generated_cv: (
        str | None
    )  # Generated CV relative path (E.g. generated/acme/cv_2026-08-19.pdf)
    reviewer_feedback: str | None  # Reviewer agent feedback instructions
    should_retry: bool | None  # True if graph should start again from resume_builder
    ats_score: int | None  # ATS score from 0.0 to 1.0

    feedback_tries: int | None  # How many times did the graph reseted
