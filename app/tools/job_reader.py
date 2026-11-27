from pathlib import Path


def read_job_description(job_path: str) -> str:
    """
    Read a job description from a text file.

    Args:
        job_path: Path to the job description file.

    Returns:
        The complete job description text.
    """
    return Path(job_path).read_text(encoding="utf-8")