from pathlib import Path
from langchain.tools import tool
from pypdf import PdfReader


@tool
def read_cv(cv_path: str):
    """Extract the text content of a CV PDF for analysis.

    Reads the PDF at `cv_path` (relative to the project root), concatenating the
    extracted text of every page into a single string. Useful for reviewing or
    scoring an already-generated CV.

    Args:
        cv_path: Path to the CV PDF, relative to the project root.
            E.g. "generated/acme/cv_2026-08-19.pdf".

    Returns:
        The full text extracted from the PDF, with a newline separating each page.
    """
    path = Path(__file__).resolve().parents[2] / cv_path

    reader = PdfReader(path)
    cv_text = ""

    for page in reader.pages:
        cv_text += page.extract_text() + "\n"

    return cv_text

if __name__ == "__main__":
    print(read_cv.invoke({
        "cv_path": "generated/test/cv_2026-08-19.pdf"
    }))
