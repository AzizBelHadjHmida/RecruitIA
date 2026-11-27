import os
import re
import tempfile
from html import escape
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from app.tools.pdf_reader import extract_cv_text
from app.analyzers.cv_analyzer import analyze_cv
from app.analyzers.job_analyzer import analyze_job_description
from app.analyzers.recruiter import compare_candidate_to_job

load_dotenv()

st.set_page_config(
    page_title="RecruitIA | AI Recruitment Workspace",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>

:root { --ink:#f0f2f7; --muted:#b1b7c7; --blue:#8193ff; --teal:#5cd7c2; --surface:#20232c; --border:#414654; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:#17191f; color:var(--ink); color-scheme:dark; }
.block-container { padding-top:1.6rem; max-width:1280px; padding-bottom:3rem; }
[data-testid="stHeader"] { background:#17191f; }
[data-testid="stSidebar"] { background:#1c1f26; border-right:1px solid var(--border); }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] { color:var(--ink); }
h1,h2,h3,h4,h5,h6, label, [data-testid="stWidgetLabel"], [data-testid="stMarkdownContainer"] { color:var(--ink); }
.hero { padding:2rem 2.1rem; border-radius:18px; color:var(--ink); background:linear-gradient(120deg,#202b45 0%,#2a3a65 55%,#3b4c99 100%); border:1px solid #5262a2; margin-bottom:1.5rem; }
.eyebrow { text-transform:uppercase; font-size:.72rem; font-weight:700; color:#c3d0ff; }
.hero h1 { color:#fff; font-family:Manrope,sans-serif; font-size:2.25rem; margin:.5rem 0 .55rem; }
.hero p { color:#e0e8ff; font-size:1.02rem; max-width:700px; margin:0; }
.section-title { font-family:Manrope,sans-serif; font-size:1.16rem; font-weight:800; margin:.4rem 0 .3rem; color:var(--ink); }
.section-sub { color:var(--muted); font-size:.9rem; margin-bottom:1rem; }
.panel { background:var(--surface); color:var(--ink); border:1px solid var(--border); border-radius:12px; padding:1.25rem 1.3rem; }
.result-panel { min-height:190px; box-sizing:border-box; }
.result-panel .metric { margin:.75rem 0 .6rem; line-height:1.3; }
.score-total { font-size:1rem; color:var(--muted); }
.match-value { font-size:1.65rem; }
.recommendation-value { font-size:1.3rem; }
.score-track { height:8px; width:100%; background:#303440; border-radius:8px; overflow:hidden; margin-top:1rem; }
.score-fill { height:100%; background:var(--blue); border-radius:8px; }
.mini-label { font-size:.78rem; font-weight:700; color:var(--muted); text-transform:uppercase; }
.metric { font-family:Manrope,sans-serif; font-weight:800; font-size:2.15rem; color:var(--ink); overflow-wrap:anywhere; }
.metric-caption { color:var(--muted); font-size:.85rem; }
[data-testid="stButton"] button, [data-testid="stDownloadButton"] button, [data-testid="stFileUploader"] button { background:#2a2e3a; color:var(--ink); border:1px solid #626b80; border-radius:8px; min-height:2.6rem; }
[data-testid="stButton"] button p, [data-testid="stDownloadButton"] button p, [data-testid="stFileUploader"] button p { color:inherit; }
[data-testid="stButton"] button[kind="primary"] { background:#5369e8; color:#fff; border:1px solid #8c9bff; min-height:3rem; font-weight:700; }
[data-testid="stButton"] button:hover, [data-testid="stDownloadButton"] button:hover, [data-testid="stFileUploader"] button:hover { background:#3b4254; border-color:var(--blue); color:#fff; }
[data-testid="stButton"] button[kind="primary"]:hover { background:#6379f8; }
button:focus-visible, textarea:focus-visible, input:focus-visible { outline:2px solid var(--blue); outline-offset:3px; }
button:disabled { color:#bcc2d0; background:#303440; opacity:.75; }
[data-testid="stFileUploader"] { background:var(--surface); border:1px dashed #626b80; border-radius:12px; padding:.65rem; }
[data-testid="stFileUploaderDropzone"] { background:#1b1e26; color:var(--ink); }
[data-testid="stFileUploaderDropzone"] small, [data-testid="stFileUploaderFileName"], [data-testid="stFileUploader"] svg { color:var(--muted); }
[data-testid="stTextArea"] textarea { background:#1b1e26; color:var(--ink); border:1px solid #626b80; border-radius:8px; caret-color:var(--blue); }
[data-testid="stTextArea"] textarea::placeholder { color:#a8b0c3; opacity:1; }
[data-testid="stTextArea"] [data-baseweb="textarea"] { background:#1b1e26; border-color:#626b80; }
[data-testid="stTabs"] [role="tablist"] { border-bottom:1px solid var(--border); }
[data-testid="stTabs"] button { background:transparent; color:var(--muted); font-weight:700; }
[data-testid="stTabs"] button p { color:inherit; }
[data-testid="stTabs"] button[aria-selected="true"] { color:var(--blue); }
[data-testid="stTabs"] [data-baseweb="tab-highlight"] { background:var(--blue); }
[data-testid="stAlert"], [data-testid="stStatusWidget"], [data-testid="stExpander"] { background:var(--surface); color:var(--ink); border-radius:8px; }
[data-testid="stAlert"] p, [data-testid="stStatusWidget"] p { color:var(--ink); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color:var(--muted); }
[data-testid="stCode"], [data-testid="stCode"] pre, [data-testid="stCode"] code { background:#14171e; color:#e4e9f5; border-radius:8px; }
[data-testid="stMarkdownContainer"] code { background:#303645; color:#d1daff; }
[data-testid="stProgress"] [role="progressbar"] { background:#303440; }
[data-testid="stProgress"] [role="progressbar"] > div { background:var(--blue); }
.small-note { color:var(--muted); font-size:.82rem; }
a { color:#a8b5ff; }
hr { border-color:var(--border); }
@media(max-width:640px) { .hero { padding:1.5rem; } .hero h1 { font-size:1.8rem; } }
</style>
""", unsafe_allow_html=True)

def get_score(report: str):
    match = re.search(r"Total Score:\s*(\d+)\s*/\s*100", report)
    return int(match.group(1)) if match else None

def get_recommendation(report: str):
    match = re.search(r"Final Recommendation:\s*\n([^\n]+)", report)
    return match.group(1).strip() if match else "Evaluation complete"

def get_overall_match(report: str):
    match = re.search(r"Overall Match:\s*\n([^\n]+)", report)
    return match.group(1).strip() if match else "—"

def render_profile(text: str):
    st.markdown(text)

with st.sidebar:
    st.markdown("## 🧭 RecruitIA")
    st.caption("AI-assisted recruitment workspace")
    st.markdown("---")
    st.markdown("### Workflow")
    st.markdown("**01**  Upload a candidate CV")
    st.markdown("**02**  Add a job description")
    st.markdown("**03**  Review evidence-based matching")
    st.markdown("---")
    st.markdown("### Model configuration")
    model_id = os.getenv("MODEL_ID")
    if model_id:
        st.success(f"Model configured\n\n`{model_id}`")
    else:
        st.warning("Model not configured")
        st.caption("Add MODEL_ID and MODEL_API_KEY to your .env file.")
    st.markdown("---")
    st.markdown("<div class='small-note'>RecruitIA supports decisions — it does not replace recruiter judgment.</div>", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <div class="eyebrow">Recruitment intelligence · Candidate screening</div>
  <h1>Find the right match, with evidence.</h1>
  <p>Turn a CV and a job description into a clear, structured comparison — skills, experience, gaps, and a transparent recommendation.</p>
</div>
""", unsafe_allow_html=True)

if not os.getenv("MODEL_ID") or not os.getenv("MODEL_API_KEY"):
    st.info("Before running an analysis, configure `MODEL_ID` and `MODEL_API_KEY` in a `.env` file at the project root.")

left, right = st.columns([0.95, 1.05], gap="large")
with left:
    st.markdown("<div class='section-title'>01 · Candidate profile</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Upload a readable PDF CV to extract the candidate's experience and skills.</div>", unsafe_allow_html=True)
    cv_file = st.file_uploader("Candidate CV (PDF)", type=["pdf"], help="Text-based PDFs work best. Scanned documents may need OCR.")
    if cv_file:
        st.success(f"CV ready · {cv_file.name}")
    else:
        st.markdown("<div class='panel'><span class='mini-label'>What you'll get</span><p>Education, work experience, projects, skills, languages, and certifications — based only on the CV.</p></div>", unsafe_allow_html=True)

with right:
    st.markdown("<div class='section-title'>02 · Role requirements</div>", unsafe_allow_html=True)
    st.markdown("<div class='section-sub'>Paste the job description or upload a plain-text file.</div>", unsafe_allow_html=True)
    job_file = st.file_uploader("Job description (.txt)", type=["txt"], key="job_file")
    default_job = ""
    if job_file:
        try:
            default_job = job_file.getvalue().decode("utf-8")
        except UnicodeDecodeError:
            default_job = job_file.getvalue().decode("utf-8", errors="replace")
    job_text = st.text_area(
        "Job description",
        value=default_job,
        height=235,
        placeholder="Paste the full job description here — responsibilities, required skills, preferred skills, education and experience...",
        help="The full description gives the evaluator more context and helps distinguish required skills from nice-to-haves.",
    )

st.markdown("")
run_col, tip_col = st.columns([1, 2])
with run_col:
    run_analysis = st.button("✨  Analyze candidate", type="primary", use_container_width=True)
with tip_col:
    st.markdown("<div class='small-note' style='padding-top:.7rem'>Your analysis uses the project's existing profile extraction, classification, and Python scoring pipeline.</div>", unsafe_allow_html=True)

if run_analysis:
    if not cv_file:
        st.error("Please upload a candidate CV in PDF format.")
    elif not job_text.strip():
        st.error("Please paste or upload a job description.")
    elif not os.getenv("MODEL_ID") or not os.getenv("MODEL_API_KEY"):
        st.error("Model configuration is missing. Add MODEL_ID and MODEL_API_KEY to `.env`, then restart Streamlit.")
    else:
        progress = st.status("Analyzing the candidate and role…", expanded=True)
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp:
                temp.write(cv_file.getvalue())
                temp_path = temp.name
            try:
                progress.write("Extracting text from the CV")
                cv_raw_text = extract_cv_text(pdf_path=temp_path)
            finally:
                Path(temp_path).unlink(missing_ok=True)

            if not cv_raw_text.strip():
                raise ValueError("No readable text was found in this PDF. Try a text-based PDF instead of a scanned image.")

            progress.write("Building the candidate profile")
            candidate_profile = analyze_cv(cv_raw_text)

            progress.write("Understanding the job requirements")
            job_profile = analyze_job_description(job_text.strip())

            progress.write("Comparing skills, education, and experience")
            report = compare_candidate_to_job(candidate_profile, job_profile)

            st.session_state["recruitia_result"] = {
                "report": report,
                "candidate_profile": candidate_profile,
                "job_profile": job_profile,
                "cv_name": cv_file.name,
            }
            progress.update(label="Analysis complete", state="complete", expanded=False)
        except Exception as exc:
            progress.update(label="Analysis could not be completed", state="error", expanded=True)
            st.error(f"{type(exc).__name__}: {exc}")
            st.caption("Check your .env settings, model/API quota, and the terminal for the full error details.")

result = st.session_state.get("recruitia_result")
if result:
    st.markdown("---")
    st.markdown("<div class='section-title'>03 · Candidate match overview</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='section-sub'>Analysis for <b>{result['cv_name']}</b> · Review the evidence before making a decision.</div>", unsafe_allow_html=True)
    report = result["report"]
    score = get_score(report)
    recommendation = get_recommendation(report)
    match_level = get_overall_match(report)
    m1, m2, m3 = st.columns(3, gap="medium")
    with m1:
        score_percent = max(0, min(100, score or 0))
        st.markdown(
            f"<div class='panel result-panel'>"
            f"<div class='mini-label'>Match score</div>"
            f"<div class='metric'>{score if score is not None else '—'}"
            f"<span class='score-total'> / 100</span></div>"
            f"<div class='score-track' role='progressbar' aria-label='Match score' "
            f"aria-valuemin='0' aria-valuemax='100' aria-valuenow='{score_percent}'>"
            f"<div class='score-fill' style='width:{score_percent}%'></div></div>"
            f"</div>",
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f"<div class='panel result-panel'>"
            f"<div class='mini-label'>Overall match</div>"
            f"<div class='metric match-value'>{escape(match_level)}</div>"
            f"<div class='metric-caption'>Based on available evidence</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"<div class='panel result-panel'>"
            f"<div class='mini-label'>Recommendation</div>"
            f"<div class='metric recommendation-value'>{escape(recommendation)}</div>"
            f"<div class='metric-caption'>Decision support, not an automatic hiring decision</div>"
            f"</div>",
            unsafe_allow_html=True,
        )

    st.markdown("")
    tab_report, tab_candidate, tab_job = st.tabs(["📊  Match report", "👤  Candidate profile", "🎯  Job profile"])
    with tab_report:
        st.markdown("#### Detailed evaluation")
        st.markdown("The score is calculated by the project's Python scoring logic. Classifications include supporting evidence from the candidate profile.")
        st.code(report, language="text")
        st.download_button(
            "⬇️  Download recruitment report",
            data=report,
            file_name="recruitia_report.txt",
            mime="text/plain",
        )
    with tab_candidate:
        st.markdown("#### Extracted candidate profile")
        render_profile(result["candidate_profile"])
        st.download_button("Download candidate profile", result["candidate_profile"], "candidate_profile.md", mime="text/markdown")
    with tab_job:
        st.markdown("#### Structured job requirements")
        render_profile(result["job_profile"])
        st.download_button("Download job profile", result["job_profile"], "job_profile.md", mime="text/markdown")

st.markdown("---")
st.markdown("<div class='small-note' style='text-align:center'>RecruitIA · AI-assisted recruitment · Keep human review at the center of every hiring decision.</div>", unsafe_allow_html=True)