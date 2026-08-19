from app.types.state import ExecutionState


def build_resume_builder_prompt(state: ExecutionState) -> str:
    job_posting = state["job_posting"]

    if state["should_retry"]:
        return (
            "The CV you generated for the job posting was reviewed and needs revision.\n\n"
            f"##Job posting:\n{job_posting}\n\n"
            f"##Reviewer feedback:\n{state['reviewer_feedback']}\n\n"
            f"##Previous CV path: {state['generated_cv']}\n\n"
            f"##Previous ATS score: {state['ats_score']} / 1.0\n\n"
            "Regenerate a tailored CV that addresses every point in the feedback."
        )

    return (
        "Analyze the following job posting and generate a tailored CV optimized for "
        "applicant tracking systems (ATS).\n\n"
        f"Job posting:\n{job_posting}"
    )
