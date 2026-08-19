from app.tools.read_cv import read_cv


def build_ats_prompt(job_posting: str, cv_path: str) -> str:
    cv_text = read_cv.invoke({"cv_path": cv_path})
    return (
        "Score the following CV against the job posting it was generated for.\n\n"
        f"##Job posting:\n{job_posting}\n\n"
        f"##Generated CV:\n{cv_text}"
    )
