
import streamlit as st
from google import genai
import re

# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="AI Resume Assistant",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Assistant")
st.write("Improve your resume with AI-powered feedback.")

st.divider()

# -----------------------------------
# RESUME AND JOB DESCRIPTION INPUTS
# -----------------------------------

st.subheader("1. Enter Your Resume")

resume = st.text_area(
    "Paste your resume here",
    height=250,
    placeholder="Paste your resume content..."
)

st.subheader("2. Enter Job Description")

job_description = st.text_area(
    "Paste the job description here",
    height=200,
    placeholder="Paste the job requirements..."
)

# -----------------------------------
# TECHNICAL KEYWORD DICTIONARY
# -----------------------------------

KEYWORD_PATTERNS = {
    "Python": [r"\bpython\b"],
    "SQL": [r"\bsql\b"],
    "Java": [r"\bjava\b"],
    "C": [r"\bc\b"],
    "Embedded C": [r"\bembedded\s+c\b"],
    "Verilog HDL": [r"\bverilog(?:\s+hdl)?\b"],
    "VHDL": [r"\bvhdl\b"],
    "RTL Design": [r"\brtl\s+design\b", r"\brtl\b"],
    "Digital Logic": [r"\bdigital\s+logic\b"],
    "FSM": [r"\bfsm\b", r"\bfinite\s+state\s+machine\b"],
    "FIFO": [r"\bfifo\b"],
    "Xilinx Vivado": [r"\bxilinx\s+vivado\b", r"\bvivado\b"],
    "MATLAB": [r"\bmatlab\b"],
    "Arduino": [r"\barduino\b"],
    "REST APIs": [r"\brest\s+apis?\b", r"\brestapis?\b"],
    "Git": [r"\bgit\b"],
    "GitHub": [r"\bgithub\b"],
    "Machine Learning": [
        r"\bmachine\s+learning\b",
        r"\bml\b"
    ],
    "Data Analysis": [
        r"\bdata\s+analysis\b",
        r"\bdata\s+analytics\b"
    ],
    "Data Preprocessing": [r"\bdata\s+preprocessing\b"],
    "Pandas": [r"\bpandas\b"],
    "NumPy": [r"\bnumpy\b"],
    "Scikit-learn": [
        r"\bscikit[\s-]?learn\b",
        r"\bsklearn\b"
    ],
    "Problem-solving": [r"\bproblem[-\s]solving\b"]
}


# -----------------------------------
# IMPROVED KEYWORD EXTRACTION
# -----------------------------------

def extract_keywords(text):

    text = text.lower()

    found_keywords = set()

    for keyword, patterns in KEYWORD_PATTERNS.items():

        for pattern in patterns:

            if re.search(pattern, text, re.IGNORECASE):

                found_keywords.add(keyword)
                break

    return found_keywords


# -----------------------------------
# ANALYZE RESUME
# -----------------------------------

if st.button("Analyze My Resume", type="primary"):

    if not resume.strip() or not job_description.strip():

        st.warning(
            "Please enter both your resume and job description."
        )

    elif "GEMINI_API_KEY" not in st.secrets:

        st.error("Gemini API key is not configured.")

    else:

        try:

            # -----------------------------------
            # KEYWORD MATCHING
            # -----------------------------------

            resume_keywords = extract_keywords(resume)

            job_keywords = extract_keywords(job_description)

            matched = sorted(
                resume_keywords & job_keywords
            )

            missing = sorted(
                job_keywords - resume_keywords
            )

            match_percentage = (
                len(matched) / len(job_keywords) * 100
                if job_keywords else 0
            )

            # -----------------------------------
            # GEMINI AI CONNECTION
            # -----------------------------------

            client = genai.Client(
                api_key=st.secrets["GEMINI_API_KEY"]
            )

            prompt = f"""
You are a professional resume reviewer.

Compare the candidate's resume with the job description.

RESUME:
{resume}

JOB DESCRIPTION:
{job_description}

Provide these sections:

1. Resume strengths.
2. Missing skills and keywords.
3. Specific resume improvement suggestions.
4. Better ways to describe existing projects.
5. ATS readability suggestions.
6. Final recommendations.

Important rules:
- Never invent qualifications, skills or experience.
- Do not claim the candidate has a skill unless the resume supports it.
- Clearly distinguish existing skills from skills to learn.
- Give beginner-friendly suggestions.
- Do not recommend adding skills that the candidate has not learned.
"""

            with st.spinner("AI is reviewing your resume..."):

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

            ai_analysis = response.text or "No AI analysis was returned."

            # -----------------------------------
            # DISPLAY KEYWORD RESULTS
            # -----------------------------------

            st.divider()

            st.header("3. Job Keyword Matching")

            st.metric(
                "Technical keyword coverage estimate",
                f"{match_percentage:.1f}%"
            )

            st.caption(
                "This is a dictionary-based keyword estimate, "
                "not an official ATS score. Only recognized "
                "keywords are included in the calculation."
            )

            if not job_keywords:

                st.info(
                    "No supported technical keywords were found "
                    "in this job description."
                )

            else:

                st.write(
                    f"Recognized job keywords: {len(job_keywords)}"
                )

                col1, col2 = st.columns(2)

                with col1:

                    st.success("Keywords found in resume")

                    st.write(
                        ", ".join(matched)
                        if matched else "None found"
                    )

                with col2:

                    st.warning("Keywords not found")

                    st.write(
                        ", ".join(missing)
                        if missing else "None"
                    )

            # -----------------------------------
            # DISPLAY AI SUGGESTIONS
            # -----------------------------------

            st.divider()

            st.header("4. AI Resume Improvement Suggestions")

            st.markdown(ai_analysis)

            # -----------------------------------
            # DOWNLOAD REPORT
            # -----------------------------------

            report = f"""
AI RESUME ASSISTANT
===================

TECHNICAL KEYWORD COVERAGE ESTIMATE:
{match_percentage:.1f}%

RECOGNIZED JOB KEYWORDS:
{", ".join(sorted(job_keywords)) if job_keywords else "None"}

KEYWORDS FOUND IN RESUME:
{", ".join(matched) if matched else "None"}

KEYWORDS NOT FOUND:
{", ".join(missing) if missing else "None"}

AI RESUME ANALYSIS
==================

{ai_analysis}

IMPORTANT:
This report contains AI-generated suggestions.
The keyword coverage is a dictionary-based estimate,
not an official ATS score.

Verify all recommendations before changing your resume.
Never add skills or experience you do not possess.
"""

            st.divider()

            st.header("5. Download Your Report")

            st.download_button(
                label="Download Resume Analysis",
                data=report.encode("utf-8"),
                file_name="resume_analysis.txt",
                mime="text/plain"
            )

        except Exception as error:

            st.error(
                f"Something went wrong: {error}"
            )
