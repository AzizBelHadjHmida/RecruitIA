from app.llm import ask_llm


def analyze_job_description(job_text: str) -> str:
    prompt = f"""
You are a recruitment information extraction system.

Analyze the complete job description below and create a clean,
accurate representation of the position.

The goal is NOT to reproduce the job description.

The goal is to create a structured job profile that another
recruitment component can later use for candidate-job matching
and recruitment reasoning.

Job Description:
--------------------
{job_text}
--------------------

Return the following structure:

Job Title:
...

Responsibilities:
1. ...
2. ...

Required Skills:
[Category name]:
- ...

[Category name]:
- ...

Nice-to-Have Skills:
[Category name]:
- ...

Education Requirements:
...

Experience Requirements:
...

Important rules:

1. Only include information explicitly supported by the job description.
2. Do not invent requirements.
3. Clearly distinguish required skills from nice-to-have skills.
   Treat a skill as required only if the text presents it as
   mandatory (e.g. "required", "must have", "you will need").
   Skills described as "a plus", "preferred" or "ideal" are
   nice-to-have. If the text does not make the distinction clear,
   treat the skill as required.
4. In Required Skills and Nice-to-Have Skills, group related skills
   into meaningful categories. Choose category names that fit the
   field of the position and the content of the job description
   (e.g. technical, clinical, financial, design, management, or
   soft skills). Do not use categories that have no supporting
   content.
5. Include tools, software, equipment, methods and certifications
   under the relevant skill category when the job description
   mentions them.
6. Keep responsibilities concise.
7. Do not reproduce the job description word-for-word.
8. If a section has no explicitly supported information, omit it.
9. Analyze the job description as one complete document.
10. Return only the final job profile.
"""

    return ask_llm(prompt)