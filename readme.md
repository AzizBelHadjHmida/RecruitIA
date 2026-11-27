# RecruitIA

**RecruitIA** is a personal project exploring how to make LLM-assisted CV screening **transparent, evidence-based, and reproducible**.

Instead of asking a language model to invent an arbitrary match score out of 100, RecruitIA splits the problem in two: an LLM extracts structured profiles and classifies each job requirement with direct evidence from the CV, while **deterministic Python logic** validates those classifications and computes the final score. It includes both an interactive **Streamlit web workspace** and a **CLI pipeline**.

---

## How It Works

```mermaid
flowchart LR
    A["Candidate CV (PDF)"] --> B["PyMuPDF Text Extraction"]
    B --> C["Structured Candidate Profile"]
    D["Job Description (.txt / text)"] --> E["Structured Job Profile"]
    C --> F["LLM Requirement Classifier"]
    E --> F
    F --> G["JSON Validation + Python Scoring"]
    G --> H["Match Report & Streamlit UI"]
```

1. **CV Extraction & Profiling:** `PyMuPDF` extracts raw text from the uploaded PDF CV, and the LLM organizes it into a structured candidate profile (education, work/project experience, skills grouped by domain, languages, and certifications) using only explicitly stated facts.
2. **Job Requirement Profiling:** The LLM parses the job description into responsibilities, **required skills**, **nice-to-have skills**, and education/experience expectations.
3. **Evidence-Based Classification:** Rather than scoring, the evaluator LLM classifies every requirement (`strong_match`, `partial_match`, or `skill_gap`) and attaches supporting evidence from the candidate profile.
4. **Deterministic Python Scoring:** Python validates the JSON schema and calculates component scores, normalizes missing sections to 100, and generates a structured breakdown and recommendation.

Prompts are **domain-agnostic**: skill categories are derived from the documents themselves, so the pipeline works across technical and non-technical roles alike.

---

## Scoring Methodology

| Component | Max Points | Scoring Rule |
|---|---|---|
| **Required Skills** | `50` | Average across required skills (`strong_match = 1.0`, `partial_match = 0.5`, `skill_gap = 0.0`) × 50 |
| **Relevant Experience** | `25` | `direct = 25`, `related = 15`, `limited = 5`, `none = 0` |
| **Education Requirements** | `10` | `met = 10`, `partial = 5`, `not_met = 0` *(excluded if `not_specified`)* |
| **Nice-to-Have Skills** | `15` | Average across nice-to-have skills (`strong_match = 1.0`, `partial_match = 0.5`, `skill_gap = 0.0`) × 15 |

If a job description omits a component (for example, no explicit degree requirement or no nice-to-have section), that component is excluded from the denominator and the remaining points are **normalized to 100**.

### Match & Recommendation Thresholds

* **Overall Match:** `High` (75–100) · `Medium` (50–74) · `Low` (0–49)
* **Final Recommendation:** `Strongly Recommend` (85–100) · `Recommend` (70–84) · `Consider` (50–69) · `Do Not Recommend` (0–49)

---

## Project Structure

```text
recruitia/
├── .env.example               # Environment variable template
├── app.py                     # Streamlit web interface
├── main.py                    # CLI runner
├── app/
│   ├── llm.py                 # LiteLLM completion wrapper
│   ├── scoring.py             # Deterministic score calculation & report builder
│   ├── analyzers/             # Prompting & JSON validation (CV, job, recruiter)
│   ├── models/                # Profile & evaluation dataclasses
│   ├── pipelines/             # CLI pipeline orchestration
│   └── tools/                 # PDF and plain-text file readers
├── data/
│   └── job_description.txt    # Sample job description (PDF CVs are gitignored)
└── requirements.txt
```

---

## Setup

1. **Create and activate a virtual environment:**

   ```bash
   python -m venv venv
   source venv/Scripts/activate      # Windows (Git Bash)
   # .\venv\Scripts\Activate.ps1     # Windows (PowerShell)
   # source venv/bin/activate        # macOS / Linux
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**

   Copy `.env.example` to `.env` and fill in any [LiteLLM-supported](https://docs.litellm.ai/docs/providers) model ID and API key:

   ```bash
   cp .env.example .env
   ```

   ```env
   MODEL_ID=gemini/gemini-2.5-flash
   MODEL_API_KEY=your_api_key_here
   ```

---

## Usage

### Interactive Web Workspace (Recommended)

Launch the Streamlit app from the project root:

```bash
streamlit run app.py
```

Upload a candidate CV (`.pdf`), paste or upload a job description (`.txt`), and inspect the match score, recommendation, extracted profiles, and downloadable evaluation report.

### Command-Line Pipeline

Place a CV at `data/cv.pdf` and a job description at `data/job_description.txt`, then run:

```bash
python main.py
```

---

## Sample Calibration Results

Tested against the sample *Machine Learning Engineer Intern* role in `data/job_description.txt` across three candidate archetypes:

| Candidate Profile | Normalized Score | Overall Match | Recommendation | Summary of Behavior |
|---|---|---|---|---|
| **Direct ML Intern** (all required skills, ML internship, LLM/RAG projects) | **100 / 100** | `High` | `Strongly Recommend` | Full credit across required skills (`50/50`), direct experience (`25/25`), and nice-to-haves (`15/15`). |
| **Data Analytics Pivot** (`Python`, `pandas`, `NumPy`, `Git`, coursework ML; missing `scikit-learn` & `Docker`) | **63 / 100** | `Medium` | `Consider` | Credits overlapping data engineering skills and related ETL internship while flagging core ML tooling gaps. |
| **Unrelated Field** (Accounting & Financial Audit background) | **0 / 100** | `Low` | `Do Not Recommend` | Zero hallucinated skill matches; all requirements marked as gaps with explicit evidence notes. |

Example report excerpt (mid-range candidate):

```text
Total Score: 63/100
Raw Score: 57/90 available points
Score was normalized to 100 because some job-profile components were not specified.

Overall Match: Medium
Final Recommendation: Consider
```

---

## Known Limitations

* **Explicit evidence only:** The evaluator only credits skills and tools explicitly supported by the CV text; implied or unstated skills are not inferred.
* **Equal skill weighting:** All required skills currently carry equal weight within the 50-point required-skills bucket, regardless of criticality.
* **LLM classification variance:** While scoring math is deterministic in Python, borderline `partial_match` classifications are still decided by an LLM and can vary slightly across runs or models.
* **PDF format constraints:** Works best on standard text-based PDFs; scanned image-only CVs require OCR.
* **Decision support, not automation:** Built as a personal learning and prototyping project—human review should remain at the center of every hiring decision.
