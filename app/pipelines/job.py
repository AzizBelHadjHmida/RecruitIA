from app.models.job import JobProfile
from app.tools.job_reader import read_job_description
from app.analyzers.job_analyzer import analyze_job_description


def build_job_profile(job_path: str) -> JobProfile:
    job_text = read_job_description(job_path=job_path)

    job_profile = analyze_job_description(job_text)

    return JobProfile(
        raw_profile=job_profile,
    )