from app.models.candidate import CandidateProfile
from app.tools.pdf_reader import extract_cv_text
from app.analyzers.cv_analyzer import analyze_cv


def build_candidate_profile(cv_path: str) -> CandidateProfile:
    cv_text = extract_cv_text(pdf_path=cv_path)

    candidate_profile = analyze_cv(cv_text)

    return CandidateProfile(
        raw_profile=candidate_profile,
    )