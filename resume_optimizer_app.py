from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.llms import Ollama

from pypdf import PdfReader
import streamlit as st
import os 

# ////////////////////// Setting Up LLMS ///////////////////////////////////////////////////

# LLM_MODEL_NAME = "llama3"
# llm = Ollama(model=LLM_MODEL_NAME)
# output_parser = StrOutputParser()

# for docker containerization
LLM_MODEL_NAME = "llama3"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
llm = Ollama(
    model=LLM_MODEL_NAME,
    base_url=OLLAMA_BASE_URL,
)
output_parser = StrOutputParser()


# ////////////////////// Helper: PDF Text Extraction ///////////////////////////////////////

def extract_text_from_pdf(uploaded_file) -> str:
    """
    Takes a Streamlit UploadedFile (PDF) and returns extracted text.
    """
    try:
        reader = PdfReader(uploaded_file)
        all_text = []
        for page in reader.pages:
            text = page.extract_text() or ""
            all_text.append(text)
        return "\n\n".join(all_text).strip()
    except Exception as e:
        return f"ERROR_PDF_EXTRACTION: {e}"


# ////////////////////// System Prompt /////////////////////////////////////////////////////

BASE_SYSTEM_PROMPT = (
    "You are an expert technical recruiter and resume consultant. "
    "You analyze resumes for ATS compatibility, keyword coverage, and impact. "
    "Your answers should be clear, practical, and tailored to the target role."
)

# ---- Overall Review Prompt ----
overall_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", BASE_SYSTEM_PROMPT),
        (
            "user",
            """TARGET ROLE:
{target_role}

JOB DESCRIPTION (optional):
{job_description}

RESUME:
{resume_text}

TASK:
Provide a concise but detailed analysis of this resume for the given target role.
Cover:
1) Overall impression
2) Strengths
3) Weaknesses
4) Top 5 concrete improvements

Keep it under 400–500 words.
""",
        ),
    ]
)

# ---- ATS Score Prompt ----
ats_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", BASE_SYSTEM_PROMPT),
        (
            "user",
            """TARGET ROLE:
{target_role}

JOB DESCRIPTION (optional):
{job_description}

RESUME:
{resume_text}

TASK:
Estimate an ATS match score from 0 to 100 (integer) and explain briefly.

Format your answer EXACTLY like this:

Score: <number between 0 and 100>

Explanation:
- Point 1
- Point 2
- Point 3
""",
        ),
    ]
)

# ---- Keywords Analysis Prompt ----
keywords_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", BASE_SYSTEM_PROMPT),
        (
            "user",
            """TARGET ROLE:
{target_role}

JOB DESCRIPTION (optional):
{job_description}

RESUME:
{resume_text}

TASK:
List important keywords and skills that are:
- Completely missing
- Present but weak or not emphasized

Group them like:

Missing Keywords:
- ...

Weak / Not Emphasized Enough:
- ...

Focus on:
- Programming languages & frameworks
- Tools / platforms
- Domain & business keywords
- Relevant soft skills
""",
        ),
    ]
)

# ---- Bullet Rewriter Prompt ----
bullets_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", BASE_SYSTEM_PROMPT),
        (
            "user",
            """TARGET ROLE:
{target_role}

RESUME:
{resume_text}

TASK:
Rewrite 6–10 of the most important resume bullet points in a stronger way.
Each bullet should:
- Start with a strong action verb
- Show impact or result (ideally with metrics or outcomes)
- Be tailored to the target role

Format:
- Bullet 1
- Bullet 2
- Bullet 3
- ...
""",
        ),
    ]
)

# ---- Summary Prompt ----
summary_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", BASE_SYSTEM_PROMPT),
        (
            "user",
            """TARGET ROLE:
{target_role}

JOB DESCRIPTION (optional):
{job_description}

RESUME:
{resume_text}

TASK:
Write a 2–3 line professional summary that can be placed at the top of the resume.
It should:
- Be tailored to the target role
- Highlight years of experience (infer if not explicit)
- Mention main tech stack / domain strengths
- Be crisp and confident

Output only the summary text, no extra explanation.
""",
        ),
    ]
)

# ---- Chains ----
overall_chain = overall_prompt | llm | output_parser
ats_chain = ats_prompt | llm | output_parser
keywords_chain = keywords_prompt | llm | output_parser
bullets_chain = bullets_prompt | llm | output_parser
summary_chain = summary_prompt | llm | output_parser


# ////////////////////// STREAMLIT UI //////////////////////////////////////////////////////

st.set_page_config(page_title="AI Resume Optimizer (v6)", page_icon="🧠", layout="wide")
st.title("🧠 AI Resume Optimizer — v6")
st.caption(
    "Paste text or upload PDF → Overall Review, ATS Score, Keywords, Bullets, Summary — "
    "powered by a local LLM via Ollama."
)
st.markdown(f"**Using local model:** `{LLM_MODEL_NAME}`")

left_col, right_col = st.columns(2)

with left_col:
    st.subheader("📥 Input Details")
    target_role = st.text_input(
        "🎯 Target Role (required)",
        placeholder="e.g., Backend Node.js Developer in HealthTech",
    )

    job_description = st.text_area(
        "📄 Job Description (optional, but helps a lot)",
        height=180,
        placeholder="Paste the job description here (if you have one)...",
    )

    st.markdown("### 🧾 Resume Input")
    input_mode = st.radio(
        "How do you want to provide your resume?",
        ["Paste text", "Upload PDF"],
        horizontal=True,
    )

    resume_text = ""
    uploaded_file = None

    if input_mode == "Paste text":
        resume_text = st.text_area(
            "🧾 Your Resume (plain text)",
            height=260,
            placeholder=(
                "Paste your resume text here.\n\n"
                "Tip: export your resume as text from PDF or copy from Word/Docs."
            ),
        )
    else:
        uploaded_file = st.file_uploader(
            "Upload your resume as a PDF file",
            type=["pdf"],
        )
        st.info("We'll extract text from the uploaded PDF and use it for analysis.")

    analyze_button = st.button("🚀 Analyze My Resume", type="primary")

with right_col:
    st.subheader("📊 Analysis Output")
    if analyze_button:
        if not target_role.strip():
            st.warning("Please enter a target role (e.g., 'Backend Node.js Developer').")
        else:
            final_resume_text = ""

            if input_mode == "Paste text":
                if not resume_text.strip():
                    st.warning("Please paste your resume text.")
                    st.stop()
                final_resume_text = resume_text.strip()
            else:
                if uploaded_file is None:
                    st.warning("Please upload a PDF resume.")
                    st.stop()
                extracted = extract_text_from_pdf(uploaded_file)
                if extracted.startswith("ERROR_PDF_EXTRACTION:"):
                    st.error(f"Failed to read PDF: {extracted}")
                    st.stop()
                final_resume_text = extracted

            with st.spinner("Analyzing your resume with the local model..."):
                inputs = {
                    "target_role": target_role,
                    "job_description": job_description or "Not provided",
                    "resume_text": final_resume_text,
                }
                overall_result = overall_chain.invoke(inputs)
                ats_result = ats_chain.invoke(inputs)
                keywords_result = keywords_chain.invoke(inputs)
                bullets_result = bullets_chain.invoke(inputs)
                summary_result = summary_chain.invoke(inputs)

            st.success("Analysis complete ✅")

            tab1, tab2, tab3, tab4, tab5 = st.tabs(
                [
                    "📌 Overall Review",
                    "📊 ATS Score",
                    "🧩 Keywords",
                    "✏️ Improved Bullets",
                    "⭐ Summary",
                ]
            )

            with tab1:
                st.markdown("### 📌 Overall Review")
                st.write(overall_result)

            with tab2:
                st.markdown("### 📊 ATS Match Score")
                st.write(ats_result)

            with tab3:
                st.markdown("### 🧩 Keywords Analysis")
                st.write(keywords_result)

            with tab4:
                st.markdown("### ✏️ Improved Bullet Points")
                st.write(bullets_result)

            with tab5:
                st.markdown("### ⭐ Suggested Professional Summary")
                st.write(summary_result)
    else:
        st.info(
            "Fill in the left side and click 'Analyze My Resume' to see the review, scores, keywords, bullets, and summary here."
        )
