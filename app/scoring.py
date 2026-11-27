from typing import Any


# ============================================================
# Scoring constants
# ============================================================

REQUIRED_SKILLS_WEIGHT = 50
EXPERIENCE_WEIGHT = 25
EDUCATION_WEIGHT = 10
NICE_TO_HAVE_WEIGHT = 15


SKILL_VALUES = {
    "strong_match": 1.0,
    "partial_match": 0.5,
    "skill_gap": 0.0,
}


EXPERIENCE_VALUES = {
    "direct": 25,
    "related": 15,
    "limited": 5,
    "none": 0,
}


EDUCATION_VALUES = {
    "met": 10,
    "partial": 5,
    "not_met": 0,
}


def _skill_score(skills: list[dict[str, Any]]) -> float:
    """
    Calculate the average skill match.

    strong_match = 1
    partial_match = 0.5
    skill_gap = 0
    """

    if not skills:
        return 0.0

    total = sum(
        SKILL_VALUES[skill["status"]]
        for skill in skills
    )

    return total / len(skills)


def calculate_score(
    evaluation: dict[str, Any],
) -> dict[str, Any]:

    components = []

    # ========================================================
    # Required Skills
    # ========================================================

    required_skills = evaluation["required_skills"]

    if required_skills:
        ratio = _skill_score(required_skills)

        required_score = round(
            REQUIRED_SKILLS_WEIGHT * ratio
        )

        components.append(
            {
                "name": "Required Skills",
                "score": required_score,
                "max_score": REQUIRED_SKILLS_WEIGHT,
            }
        )

    # ========================================================
    # Relevant Experience
    # ========================================================

    experience_status = evaluation["experience"]["status"]

    experience_score = EXPERIENCE_VALUES[
        experience_status
    ]

    components.append(
        {
            "name": "Relevant Experience",
            "score": experience_score,
            "max_score": EXPERIENCE_WEIGHT,
        }
    )

    # ========================================================
    # Education
    # ========================================================

    education_status = evaluation["education"]["status"]

    if education_status != "not_specified":

        education_score = EDUCATION_VALUES[
            education_status
        ]

        components.append(
            {
                "name": "Education & Experience Requirements",
                "score": education_score,
                "max_score": EDUCATION_WEIGHT,
            }
        )

    # ========================================================
    # Nice-to-have
    # ========================================================

    nice_to_have = evaluation["nice_to_have_skills"]

    if nice_to_have:
        ratio = _skill_score(nice_to_have)

        nice_to_have_score = round(
            NICE_TO_HAVE_WEIGHT * ratio
        )

        components.append(
            {
                "name": "Nice-to-Have Skills",
                "score": nice_to_have_score,
                "max_score": NICE_TO_HAVE_WEIGHT,
            }
        )

    # ========================================================
    # Raw score
    # ========================================================

    raw_score = sum(
        component["score"]
        for component in components
    )

    available_points = sum(
        component["max_score"]
        for component in components
    )

    # ========================================================
    # Normalize to 100
    # ========================================================

    if available_points == 0:
        total_score = 0
    else:
        total_score = round(
            (raw_score / available_points) * 100
        )

    return {
        "components": components,
        "raw_score": raw_score,
        "available_points": available_points,
        "total_score": total_score,
    }


def get_overall_match(total_score: int) -> str:

    if total_score >= 75:
        return "High"

    if total_score >= 50:
        return "Medium"

    return "Low"


def get_recommendation(total_score: int) -> str:

    if total_score >= 85:
        return "Strongly Recommend"

    if total_score >= 70:
        return "Recommend"

    if total_score >= 50:
        return "Consider"

    return "Do Not Recommend"


def generate_report(
    evaluation: dict[str, Any],
    score: dict[str, Any],
) -> str:

    total_score = score["total_score"]

    overall_match = get_overall_match(
        total_score
    )

    recommendation = get_recommendation(
        total_score
    )

    lines = []

    lines.append("=" * 60)
    lines.append("RECRUITMENT REPORT")
    lines.append("=" * 60)
    lines.append("")

    # ========================================================
    # Score
    # ========================================================

    lines.append(
        f"Total Score: {total_score}/100"
    )

    if score["available_points"] < 100:

        lines.append(
            f"Raw Score: "
            f"{score['raw_score']}/"
            f"{score['available_points']} available points"
        )

        lines.append(
            "Score was normalized to 100 because some "
            "job-profile components were not specified."
        )

    lines.append("")

    # ========================================================
    # Breakdown
    # ========================================================

    lines.append("Score Breakdown:")

    for component in score["components"]:

        name = component["name"]
        component_score = component["score"]
        max_score = component["max_score"]

        justification = _component_justification(
            name,
            evaluation,
        )

        lines.append(
            f"- {name}: "
            f"{component_score}/{max_score}"
            f" — {justification}"
        )

    lines.append("")

    # ========================================================
    # Overall match
    # ========================================================

    lines.append("Overall Match:")
    lines.append(overall_match)
    lines.append("")

    lines.append("Match Summary:")
    lines.append(
        _match_summary(
            evaluation,
            total_score,
            overall_match,
        )
    )

    lines.append("")

    # ========================================================
    # Required skills
    # ========================================================

    lines.append("Required Skills Analysis:")
    lines.append("")

    lines.append("Strong Matches:")

    strong = [
        skill
        for skill in evaluation["required_skills"]
        if skill["status"] == "strong_match"
    ]

    if strong:
        for skill in strong:
            lines.append(
                f"- {skill['skill']} — "
                f"{skill['evidence']}"
            )
    else:
        lines.append("- None")

    lines.append("")

    lines.append("Partial Matches:")

    partial = [
        skill
        for skill in evaluation["required_skills"]
        if skill["status"] == "partial_match"
    ]

    if partial:
        for skill in partial:
            lines.append(
                f"- {skill['skill']} — "
                f"{skill['evidence']}"
            )
    else:
        lines.append("- None")

    lines.append("")

    lines.append("Skill Gaps:")

    gaps = [
        skill
        for skill in evaluation["required_skills"]
        if skill["status"] == "skill_gap"
    ]

    if gaps:
        for skill in gaps:
            lines.append(
                f"- {skill['skill']} — "
                f"{skill['evidence']}"
            )
    else:
        lines.append("- None")

    lines.append("")

    # ========================================================
    # Nice-to-have
    # ========================================================

    lines.append("Nice-to-Have Analysis:")
    lines.append("")

    lines.append("Matches:")

    nice_matches = [
        skill
        for skill in evaluation["nice_to_have_skills"]
        if skill["status"] in {
            "strong_match",
            "partial_match",
        }
    ]

    if nice_matches:
        for skill in nice_matches:
            lines.append(
                f"- {skill['skill']} — "
                f"{skill['evidence']}"
            )
    else:
        lines.append("- None")

    lines.append("")

    lines.append("Gaps:")

    nice_gaps = [
        skill
        for skill in evaluation["nice_to_have_skills"]
        if skill["status"] == "skill_gap"
    ]

    if nice_gaps:
        for skill in nice_gaps:
            lines.append(
                f"- {skill['skill']} — "
                f"{skill['evidence']}"
            )
    else:
        lines.append("- None")

    lines.append("")

    # ========================================================
    # Experience
    # ========================================================

    lines.append("Relevant Experience:")
    lines.append(
        f"- Classification: "
        f"{evaluation['experience']['status']}"
    )
    lines.append(
        f"- Evidence: "
        f"{evaluation['experience']['evidence']}"
    )

    lines.append("")

    # ========================================================
    # Strengths
    # ========================================================

    lines.append("Strengths:")

    strengths = _get_strengths(evaluation)

    if strengths:
        for strength in strengths:
            lines.append(f"- {strength}")
    else:
        lines.append("- None identified")

    lines.append("")

    # ========================================================
    # Concerns
    # ========================================================

    lines.append("Concerns:")

    concerns = _get_concerns(evaluation)

    if concerns:
        for concern in concerns:
            lines.append(f"- {concern}")
    else:
        lines.append("- None identified")

    lines.append("")

    # ========================================================
    # Recommendation
    # ========================================================

    lines.append("Final Recommendation:")
    lines.append(recommendation)

    lines.append("")

    lines.append("Recommendation Reason:")
    lines.append(
        _recommendation_reason(
            evaluation,
            total_score,
            recommendation,
        )
    )

    return "\n".join(lines)


# ============================================================
# Report helpers
# ============================================================

def _component_justification(
    name: str,
    evaluation: dict[str, Any],
) -> str:

    if name == "Required Skills":

        skills = evaluation["required_skills"]

        strong = sum(
            s["status"] == "strong_match"
            for s in skills
        )

        partial = sum(
            s["status"] == "partial_match"
            for s in skills
        )

        gaps = sum(
            s["status"] == "skill_gap"
            for s in skills
        )

        return (
            f"{strong} strong matches, "
            f"{partial} partial matches, "
            f"{gaps} skill gaps."
        )

    if name == "Relevant Experience":

        return evaluation[
            "experience"
        ]["evidence"]

    if name == "Education & Experience Requirements":

        return evaluation[
            "education"
        ]["evidence"]

    if name == "Nice-to-Have Skills":

        skills = evaluation[
            "nice_to_have_skills"
        ]

        strong = sum(
            s["status"] == "strong_match"
            for s in skills
        )

        partial = sum(
            s["status"] == "partial_match"
            for s in skills
        )

        gaps = sum(
            s["status"] == "skill_gap"
            for s in skills
        )

        return (
            f"{strong} strong matches, "
            f"{partial} partial matches, "
            f"{gaps} gaps."
        )

    return ""


def _match_summary(
    evaluation: dict[str, Any],
    total_score: int,
    overall_match: str,
) -> str:

    strong = sum(
        s["status"] == "strong_match"
        for s in evaluation["required_skills"]
    )

    gaps = sum(
        s["status"] == "skill_gap"
        for s in evaluation["required_skills"]
    )

    experience = evaluation[
        "experience"
    ]["status"]

    return (
        f"The candidate has {strong} strong matches among the "
        f"required skills and {gaps} required skill gaps. "
        f"Relevant experience is classified as {experience}. "
        f"Overall match is {overall_match} with a normalized "
        f"score of {total_score}/100."
    )


def _get_strengths(
    evaluation: dict[str, Any],
) -> list[str]:

    strengths = []

    for skill in evaluation["required_skills"]:

        if skill["status"] == "strong_match":

            strengths.append(
                f"{skill['skill']} — "
                f"{skill['evidence']}"
            )

    if evaluation["experience"]["status"] in {
        "direct",
        "related",
    }:

        strengths.append(
            "Relevant experience — "
            + evaluation["experience"]["evidence"]
        )

    return strengths[:5]


def _get_concerns(
    evaluation: dict[str, Any],
) -> list[str]:

    concerns = []

    for skill in evaluation["required_skills"]:

        if skill["status"] == "skill_gap":

            concerns.append(
                f"Required skill gap: "
                f"{skill['skill']}"
            )

    for skill in evaluation["nice_to_have_skills"]:

        if skill["status"] == "skill_gap":

            concerns.append(
                f"Nice-to-have gap: "
                f"{skill['skill']}"
            )

    if evaluation["experience"]["status"] in {
        "limited",
        "none",
    }:

        concerns.append(
            "Limited relevant experience — "
            + evaluation["experience"]["evidence"]
        )

    return concerns[:5]


def _recommendation_reason(
    evaluation: dict[str, Any],
    total_score: int,
    recommendation: str,
) -> str:

    required_gaps = [
        skill["skill"]
        for skill in evaluation["required_skills"]
        if skill["status"] == "skill_gap"
    ]

    if required_gaps:

        return (
            f"The candidate received {total_score}/100. "
            f"The recommendation is driven primarily by "
            f"required skill gaps: "
            f"{', '.join(required_gaps)}."
        )

    return (
        f"The candidate received {total_score}/100 and "
        f"has no identified gaps among the explicitly "
        f"required skills. The recommendation is therefore "
        f"{recommendation.lower()}."
    )