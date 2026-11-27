from app.models.candidate import CandidateProfile
from app.models.evaluation import RecruitmentEvaluation
from app.models.job import JobProfile
from app.analyzers.recruiter import compare_candidate_to_job


def evaluate_candidate(
    candidate_profile: CandidateProfile,
    job_profile: JobProfile,
) -> RecruitmentEvaluation:

    report = compare_candidate_to_job(
        candidate_profile=candidate_profile.raw_profile,
        job_profile=job_profile.raw_profile,
    )

    return RecruitmentEvaluation(
        report=report,
    )