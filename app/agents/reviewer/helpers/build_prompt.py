from app.tools.read_cv import read_cv


def build_reviewer_prompt(
    job_posting: str, cv_path: str, ats_score: float | None, retries: int | None
) -> str:
    cv_text = read_cv.invoke({"cv_path": cv_path})

    ats_section = (
        f"##ATS score: {ats_score:.2f} / 1.0\n\n" if ats_score is not None else ""
    )

    return (
        f"#Retry {retries}"
        "Review the following CV against the job posting it was generated for. "
        "The CV has already passed ATS keyword screening.\n\n"
        f"##Job posting:\n{job_posting}\n\n"
        f"##Generated CV:\n{cv_text}\n\n"
        f"{ats_section}"
        "Assess fit, evidence, truthfulness, and presentation, and decide whether "
        "the candidate should advance to the next stage."
    )
