from app.pipelines.candidate import build_candidate_profile
from app.pipelines.job import build_job_profile
from app.pipelines.recruitment import evaluate_candidate


def main():
    cv_path = "data/cv.pdf"
    job_path = "data/job_description.txt"

    print("\n" + "=" * 60)
    print("RECRUITAI")
    print("=" * 60)

    # ---------------------------------------------------------
    # 1. Candidate pipeline
    # ---------------------------------------------------------

    print("\n[1/3] Analyzing candidate CV...")

    candidate_profile = build_candidate_profile(cv_path)

    print("\n" + "=" * 60)
    print("CANDIDATE PROFILE")
    print("=" * 60)
    print(candidate_profile.raw_profile)

    # ---------------------------------------------------------
    # 2. Job pipeline
    # ---------------------------------------------------------

    print("\n[2/3] Analyzing job description...")

    job_profile = build_job_profile(job_path)

    print("\n" + "=" * 60)
    print("JOB PROFILE")
    print("=" * 60)
    print(job_profile.raw_profile)

    # ---------------------------------------------------------
    # 3. Recruitment evaluation
    # ---------------------------------------------------------

    print("\n[3/3] Evaluating candidate against job...")

    evaluation = evaluate_candidate(
        candidate_profile,
        job_profile,
    )

    print("\n" + "=" * 60)
    print("RECRUITMENT REPORT")
    print("=" * 60)
    print(evaluation.report)


if __name__ == "__main__":
    main()