from typing import TypedDict


class ExecutionState(TypedDict):
    job_posting: str  # Input data

    generated_cv: (
        str | None
    )  # Generated CV relative path (E.g. generated/acme/cv_2026-08-19.pdf)
    should_retry: bool | None  # True if graph should start again from resume_builder
    retries: int | None

    # ATS
    ats_score: float | None  # ATS score from 0.0 to 1.0
    missing_keywords: list[str] | None  # list of missing keywords

    # Reviewer
    suggestions: list[str] | None
    issues: list[str] | None
    overall_quality: str | None
