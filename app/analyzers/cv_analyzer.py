from app.llm import ask_llm


def analyze_cv(cv_text: str) -> str:
    prompt = f"""
You are a recruitment information extraction system.

Analyze the complete CV below and create a clean, accurate
representation of the candidate.

The goal is NOT to reproduce the CV.

The goal is to create a structured candidate profile that
another recruitment component can later use for candidate-job
matching and recruitment reasoning.

CV:
--------------------
{cv_text}
--------------------

Return the following structure:

Candidate Name:
...

Contact Information:
...

Education:
1. ...
2. ...

Work Experience:
1. [Role / Position / Project] — [Organization]
   Period: ...
   Domain: ...
   Tools & Technologies: ...
   Summary: ...

2. ...

Skills:
[Category name]:
- ...

[Category name]:
- ...

Languages:
- ...

Certifications:
- ...

Important rules:

1. Only include information explicitly supported by the CV.
2. Do not invent missing information.
3. Do not infer skills that are not stated.
4. For Contact Information, include only genuine contact details.
5. In Skills, group related skills into meaningful categories.
   Choose category names that fit the candidate's own field and
   the content of the CV (e.g. technical, clinical, financial,
   design, management, or soft skills). Do not use categories
   that have no supporting content.
6. In Tools & Technologies, list only tools, software, equipment,
   methods or frameworks explicitly mentioned for that experience.
   If none are mentioned, omit the line.
7. Group each work/project entry as one coherent experience.
8. Do not split a single experience into multiple entries.
9. Keep summaries concise while preserving important details
   (responsibilities, methods, results, measurable outcomes).
10. Do not reproduce the CV word-for-word.
11. If a section or field has no explicitly supported information,
    omit it.
12. Analyze the CV as one complete document.
13. Return only the final candidate profile.
"""

    return ask_llm(prompt)