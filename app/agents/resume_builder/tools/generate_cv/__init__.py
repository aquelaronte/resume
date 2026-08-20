from .models.cv import Cv
from .tool import generate_cv

__all__ = ["generate_cv"]

_TEST_CV: Cv = {
    "name": "Test Person",
    "summary": "A sample summary used to smoke-test CV generation.",
    "experience": [
        {
            "company_name": "Acme Corp",
            "location": "San Francisco, CA",
            "date_range": "2020 - 2023",
            "role": "Senior Engineer",
            "bullets": [
                "Built a reporting pipeline used by 50+ internal users.",
                "Cut release cycle time by 30% via CI automation.",
            ],
        }
    ],
    "projects": [
        {
            "project_name": "Sample Project",
            "skills": ["Python", "ReportLab"],
            "bullets": ["A sample project bullet demonstrating the layout."],
        }
    ],
    "skills": [
        {"category": "Languages", "items": ["Python", "Go"]},
        {"category": "Tools", "items": ["Git", "Docker"]},
    ],
}


def _generate_test_cv() -> str:
    """Generate a sample CV PDF and return the output path."""
    return generate_cv.invoke({"cv": _TEST_CV, "tailored_to_company": "test"})


if __name__ == "__main__":
    print(_generate_test_cv())
