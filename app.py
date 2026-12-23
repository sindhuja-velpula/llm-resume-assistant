import streamlit as st

st.set_page_config(
    page_title="AI Resume Assistant",
    page_icon="📄"
)

st.title("📄 AI Resume Assistant")
st.write("Your personal AI-powered resume helper.")

resume = st.text_area(
    "Paste your resume here",
    height=250,
    placeholder="Enter your resume details..."
)

job_description = st.text_area(
    "Paste the job description",
    height=200,
    placeholder="Enter the job description..."
)

if st.button("Analyze My Resume"):
    if not resume or not job_description:
        st.warning("Please enter both your resume and the job description.")
    else:
        st.info("Your resume and job description are ready for AI analysis.")
