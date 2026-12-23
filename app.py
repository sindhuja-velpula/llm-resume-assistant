
import streamlit as st
from google import genai
import re
from io import BytesIO

st.set_page_config(
    page_title="AI Resume Assistant",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Assistant")
st.write("Improve your resume with AI-powered feedback.")

st.divider()

# Resume and job description inputs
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

# Basic keyword matching
def extract_keywords(text):
    stop_words = {
        "the", "and", "for", "with", "you", "your",
        "are", "our", "will", "this", "that", "from",
        "have", "has", "who", "what", "work", "working",
        "ability", "good", "strong", "required", "role",
        "skills", "experience", "knowledge", "using",
        "their", "they", "them", "into", "such", "about",
        "years", "year", "must", "can", "should", "would"
    }

    words = re.findall(r"[a-zA-Z][a-zA-Z+#.]*", text.lower())

    return sorted({
        word for word in words
        if len(word) > 2 and word not in stop_words
    })


if st.button("Analyze My Resume", type="primary"):

    if not resume.strip() or not job_description.strip():
        st.warning("Please enter both your resume and job description.")

    elif "GEMINI_API_KEY" not in st.secrets:
        st.error("Gemini API key is not configured.")

    else:
        try:
            resume_words = set(extract_keywords(resume))
            job_keywords = set(extract_keywords(job_description))

            matched = sorted(resume_words & job_keywords)
            missing = sorted(job_keywords - resume_words)

            match_percentage = (
                len(matched) / len(job_keywords) * 100
                if job_keywords else 0
            )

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
"""

            with st.spinner("AI is reviewing your resume..."):

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

            ai_analysis = response.text

            # Display keyword results
            st.divider()
            st.header("3. Job Keyword Matching")

            st.metric(
                "Keyword coverage estimate",
                f"{match_percentage:.1f}%"
            )

            st.caption(
                "This is a simple word-overlap estimate, "
                "not an official ATS score."
            )

            col1, col2 = st.columns(2)

            with col1:
                st.success("Keywords found in resume")
                st.write(", ".join(matched) if matched else "None found")

            with col2:
                st.warning("Keywords not found")
                st.write(", ".join(missing) if missing else "None")

            # Display AI suggestions
            st.divider()
            st.header("4. AI Resume Improvement Suggestions")
            st.markdown(ai_analysis)

            # Prepare downloadable report
            report = f"""
AI RESUME ASSISTANT
===================

KEYWORD COVERAGE ESTIMATE: {match_percentage:.1f}%

KEYWORDS FOUND:
{", ".join(matched) if matched else "None"}

KEYWORDS NOT FOUND:
{", ".join(missing) if missing else "None"}

AI RESUME ANALYSIS
==================

{ai_analysis}

IMPORTANT:
This report contains AI-generated suggestions.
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
            st.error(f"Something went wrong: {error}")
