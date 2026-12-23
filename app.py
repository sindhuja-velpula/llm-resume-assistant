import streamlit as st
from google import genai

st.set_page_config(
    page_title="AI Resume Assistant",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Assistant")
st.write("Get AI-powered feedback on your resume.")

st.subheader("1. Your Resume")

resume = st.text_area(
    "Paste your resume here",
    height=250
)

st.subheader("2. Job Description")

job_description = st.text_area(
    "Paste the job description here",
    height=200
)

if st.button("Analyze My Resume"):

    if not resume.strip() or not job_description.strip():
        st.warning("Please enter both your resume and the job description.")

    elif "GEMINI_API_KEY" not in st.secrets:
        st.error("AI API key is not configured yet.")

    else:
        try:
            client = genai.Client(
                api_key=st.secrets["GEMINI_API_KEY"]
            )

            prompt = f"""
            You are a professional resume reviewer.

            Compare the resume with the job description.

            RESUME:
            {resume}

            JOB DESCRIPTION:
            {job_description}

            Provide:
            1. Resume strengths
            2. Missing skills and keywords
            3. Areas for improvement
            4. ATS compatibility suggestions
            5. Overall assessment

            Never invent skills or experience.
            """

            with st.spinner("Analyzing your resume..."):
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

            st.subheader("AI Analysis Results")
            st.write(response.text)

        except Exception as error:
            st.error(f"Error: {error}")
