import pymupdf


def extract_cv_text(pdf_path: str) -> str:
    """
    Extract all readable text from a PDF CV.

    Args:
        pdf_path: Path to the CV PDF file.

    Returns:
        The extracted text from the CV.
    """
    document = pymupdf.open(pdf_path)

    pages = []

    for page in document:
        pages.append(page.get_text())

    document.close()

    return "\n".join(pages)