import json
from typing import Any

from app.llm import ask_llm
from app.scoring import calculate_score, generate_report


ALLOWED_SKILL_STATUSES = {
    "strong_match",
    "partial_match",
    "skill_gap",
}

ALLOWED_EXPERIENCE_STATUSES = {
    "direct",
    "related",
    "limited",
    "none",
}

ALLOWED_EDUCATION_STATUSES = {
    "met",
    "partial",
    "not_met",
    "not_specified",
}


def _extract_json(text: str) -> dict[str, Any]:
    """
    Parse JSON returned by the LLM.

    Handles both pure JSON and JSON wrapped in a markdown code block.
    """

    text = text.strip()

    if text.startswith("```"):
        lines = text.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        text = "\n".join(lines).strip()

        if text.startswith("json"):
            text = text[4:].strip()

    try:
        return json.loads(text)

    except json.JSONDecodeError as exc:
        raise ValueError(
            f"LLM did not return valid JSON.\n\nRaw output:\n{text}"
        ) from exc


def _validate_evaluation(data: dict[str, Any]) -> None:
    """
    Validate the LLM's classification output.

    The LLM is allowed to classify.
    Python is responsible for the scoring.
    """

    required_fields = {
        "required_skills",
        "nice_to_have_skills",
        "education",
        "experience",
    }

    missing = required_fields - data.keys()

    if missing:
        raise ValueError(
            f"LLM response is missing fields: {sorted(missing)}"
        )

    for skill in data["required_skills"]:
        status = skill.get("status")

        if status not in ALLOWED_SKILL_STATUSES:
            raise ValueError(
                f"Invalid required-skill status: {status}"
            )

    for skill in data["nice_to_have_skills"]:
        status = skill.get("status")

        if status not in ALLOWED_SKILL_STATUSES:
            raise ValueError(
                f"Invalid nice-to-have status: {status}"
            )

    education_status = data["education"].get("status")

    if education_status not in ALLOWED_EDUCATION_STATUSES:
        raise ValueError(
            f"Invalid education status: {education_status}"
        )

    experience_status = data["experience"].get("status")

    if experience_status not in ALLOWED_EXPERIENCE_STATUSES:
        raise ValueError(
            f"Invalid experience status: {experience_status}"
        )


def compare_candidate_to_job(
    candidate_profile: str,
    job_profile: str,
) -> str:

    prompt = f"""
You are an AI recruitment evaluator.

Your job is to compare a candidate profile against a job profile.

IMPORTANT:
You are NOT responsible for calculating any score.

You ONLY classify requirements and provide evidence.

A separate Python program will calculate the final score.

============================================================
CANDIDATE PROFILE
============================================================

{candidate_profile}

============================================================
JOB PROFILE
============================================================

{job_profile}

============================================================
CLASSIFICATION RULES
============================================================

For every REQUIRED SKILL, classify it as exactly one of:

"strong_match"
    The candidate explicitly demonstrates the exact skill.

"partial_match"
    The candidate demonstrates closely related knowledge or
    experience, but the exact requirement is not fully supported.

"skill_gap"
    There is no supporting evidence in the candidate profile.

IMPORTANT:

- Only use information explicitly present in the candidate profile.
- Never invent skills or experience.
- Do not infer a technology from another technology.
- Python means Python must actually be present.
- AWS means AWS must actually be present.
- RAG means RAG must actually be present.
- LangChain means LangChain must actually be present.
- A related technology can justify partial_match, but not strong_match.
- If the exact skill is explicitly listed, classify it as strong_match.
- Relevant projects and internships count as evidence.
- Do not create requirements that do not exist in the job profile.

For NICE-TO-HAVE SKILLS, use exactly the same classification rules.

Nice-to-have requirements are NEVER mandatory.

============================================================
EDUCATION
============================================================

Classify the education requirement as:

"met"
    The candidate clearly satisfies it.

"partial"
    The candidate partially satisfies it.

"not_met"
    The candidate clearly does not satisfy it.

"not_specified"
    The job profile contains no education requirement.

Only compare against education requirements explicitly stated
in the job profile.

============================================================
RELEVANT EXPERIENCE
============================================================

Evaluate the candidate's overall professional/project experience
against the actual responsibilities of the job.

Classify as exactly one of:

"direct"
    Experience is directly relevant and substantial.

"related"
    Experience is relevant but limited or somewhat indirect.

"limited"
    Only weak or loosely related experience exists.

"none"
    No relevant experience is present.

Do not score this yourself.

============================================================
EVIDENCE RULES
============================================================

Every classification must contain concise evidence.

Evidence must come from the candidate profile.

For a skill gap, explain briefly:

"No evidence of X in candidate profile."

Do not invent evidence.

============================================================
OUTPUT FORMAT
============================================================

Return ONLY valid JSON.

Do not use markdown.
Do not use ```json.
Do not add explanations before or after the JSON.

Use exactly this structure:

{{
  "required_skills": [
    {{
      "skill": "Python",
      "status": "strong_match",
      "evidence": "Python is explicitly listed in the candidate skills."
    }}
  ],

  "nice_to_have_skills": [
    {{
      "skill": "LLMs",
      "status": "partial_match",
      "evidence": "Candidate has experience with LLM agents through the ASCP project."
    }}
  ],

  "education": {{
    "status": "not_specified",
    "evidence": "No explicit education requirement appears in the job profile."
  }},

  "experience": {{
    "status": "direct",
    "evidence": "The candidate completed an ML internship involving an end-to-end ML pipeline."
  }}
}}

The arrays MUST contain every requirement found in the job profile.

Do not omit requirements.
Do not add requirements.
"""

    raw_response = ask_llm(prompt)

    evaluation = _extract_json(raw_response)

    _validate_evaluation(evaluation)

    score = calculate_score(evaluation)

    return generate_report(
        evaluation=evaluation,
        score=score,
    )