from pathlib import Path

from langchain.tools import tool


@tool
def delete_cv(cv_path: str) -> str:
    """Delete a generated CV PDF.

    Deletes the PDF at `cv_path` (relative to the project root). Useful for
    cleaning up generated CVs that are no longer needed, e.g. after a failed
    generation or when the user requests removal.

    Args:
        cv_path: Path to the CV PDF, relative to the project root.
            E.g. "generated/acme/cv_2026-08-19.pdf".

    Returns:
        A confirmation message, or a message stating the file does not exist.
    """
    path = Path(__file__).resolve().parents[2] / cv_path

    if not path.exists():
        return f"CV not found at {cv_path}"

    path.unlink()
    return f"Deleted CV at {cv_path}"


if __name__ == "__main__":
    print(delete_cv.invoke({"cv_path": "generated/test/cv_2026-08-19.pdf"}))
