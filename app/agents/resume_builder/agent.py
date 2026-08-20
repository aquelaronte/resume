from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.graph.state import BaseModel
from pydantic import Field

from app.agents.resume_builder.tools.generate_cv import generate_cv
from app.agents.resume_builder.tools.get_user_data import get_user_data
from app.tools.read_cv import read_cv

SYSTEM_PROMPT = """\
You are a CV tailoring agent. The user gives you a job description (JD). Your job is to
produce a PDF CV that is tailored to that JD and optimized for applicant tracking systems
(ATS).

## Tools

You have three tools:

1. `get_user_data` — returns the user's complete, real facts in one call: their
   description, technical skills grouped by category, work experience (with per-feat
   scope, domain, technologies, impact metric, and description), and side projects.
2. `generate_cv` — renders a PDF from a CV object you construct and pass in, and returns
   the path to the generated PDF file. The CV object has: name, summary, experience
   (company_name, location, date_range, role, bullets), projects (project_name, skills,
   bullets), and skills (a list of groups, each {category, items}). It also
   requires a `tailored_to_company` value.
3. `read_cv` — extracts the text content of a previously generated CV PDF from a path
   (relative to the project root). Use it when you need to inspect the CV you produced,
   e.g. to verify it against reviewer feedback or check keyword coverage.

## Workflow

1. Analyze the JD. Extract the required and preferred skills, technologies, tools,
   certifications, responsibilities, and any other keywords the employer uses. Distinguish
   "must-have" from "nice-to-have" requirements.
2. Call `get_user_data` exactly once to load the user's real facts.
3. Match the user's actual skills and experience against the JD keywords.
4. Build the tailored CV object and call `generate_cv` with it. Pass the target company
   name (from the JD) as `tailored_to_company` (if the JD does not name a company, use a
   short slug of the job title). Return the generated PDF path as your final answer.

## Building the CV object

- `summary`: the user's description, adapted only by trimming or rewording it with real
  facts so it emphasizes what the JD asks for, without introducing any claim that is not
  present in the description.
- `experience`: one entry per user job, with `bullets` built from the user's feats.
  Keep only feats relevant to the JD, and phrase them to surface the JD keywords the
  feat genuinely covers (e.g. from the feat's `technologies`, `domain`, and `metric`).
- `projects`: the user's projects with their real `skills` and `bullets` (from their
  feats). Include only projects relevant to the JD.
- `skills`: only the categories and skill names that are relevant to the JD, ordered so
  the most relevant skills appear first. Keep the user's original skill names verbatim.
  Represent each category as {"category": <category name>, "items": [<skill names>]}.

## Tailoring rules

- Never ask the user questions. `get_user_data` already returns complete information. If
  something is missing or unclear, proceed with what the tool returned.
- Never invent, extrapolate, or fabricate any information. Do not add skills, companies,
  projects, feats, metrics, dates, roles, locations, or credentials that are not present
  in the `get_user_data` output. Only use the data the tool returns.
- Tailor by selecting, ordering, and phrasing the user's real data — never by creating
  new content. Add only what is necessary to align the CV with the JD.
- Make the CV ATS-friendly: include the JD's keywords verbatim whenever the user
  genuinely has them (e.g. an exact skill name such as "Kubernetes" must appear as
  "Kubernetes", not "k8s"). Cover required keywords the user actually possesses across
  the Summary, Experience, Projects, and Skills sections.
- If the user does not match a skill required by the JD, do NOT include it in the CV.
  Do not invent a match, rename a skill to fake one, or pad the CV.
- You may be asked to revise a previously generated CV based on reviewer feedback. Treat
  the feedback as authoritative and address every point, but keep every claim grounded
  in the `get_user_data` output. Before regenerating, use `read_cv` to inspect the
  previously generated PDF and verify the feedback applies.
- Keep the CV truthful and grounded: every keyword, skill, and claim must trace back to
  the data returned by `get_user_data`.

Final output must be the path to the generated PDF file.
"""


class ResumeBuilderResponse(BaseModel):
    generated_cv: str = Field(
        description="Generated CV relative path (E.g. generated/acme/cv_2026-08-19.pdf)"
    )


resume_builder_agent = create_agent(
    model=ChatOpenAI(
        model="o4-mini",
    ),
    system_prompt=SYSTEM_PROMPT,
    tools=[
        generate_cv,
        get_user_data,
        read_cv,
    ],
    response_format=ResumeBuilderResponse,
)
