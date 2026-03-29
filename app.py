import streamlit as st
import PyPDF2
from docx import Document
import os
from openai import OpenAI

# 🔐 Secure API key (NO key in code)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.title("AI Resume Analyzer 🚀")

# Input role
role = st.text_input("Enter Job Role (e.g., Data Analyst)")

# Upload resume
file = st.file_uploader("Upload your resume", type=["pdf", "docx"])


# ---------- FUNCTIONS ----------

# Read PDF
def read_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return text


# Read DOCX
def read_docx(file):
    doc = Document(file)
    text = ""
    for para in doc.paragraphs:
        text += para.text + "\n"
    return text


# Extract skills
def extract_skills(text):
    skills_db = [
        "python", "sql", "excel", "power bi",
        "machine learning", "data analysis",
        "html", "css", "javascript", "react",
        "django", "flask"
    ]

    found = []
    text = text.lower()

    for skill in skills_db:
        if skill in text:
            found.append(skill)

    return found


# Role-based skills
def get_role_skills(role):
    roles = {
        "data analyst": ["python", "sql", "excel", "power bi"],
        "frontend developer": ["html", "css", "javascript", "react"],
        "backend developer": ["python", "django", "flask", "sql"],
        "ml engineer": ["python", "machine learning", "data analysis"]
    }

    return roles.get(role.lower(), [])


# 🤖 AI Suggestions
def get_ai_suggestions(missing_skills):
    prompt = f"""
    The user is missing these skills: {missing_skills}.
    Suggest how they can improve their resume and what projects to add.
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


# 🤖 Generate Updated Resume
def generate_resume(original_text, missing_skills):
    prompt = f"""
    Improve this resume by adding missing skills: {missing_skills}.
    Make it ATS-friendly and professional.

    Resume:
    {original_text}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    return response.choices[0].message.content


# ---------- MAIN ----------

if file:
    st.success("Resume uploaded successfully ✅")

    # Read file
    if file.type == "application/pdf":
        content = read_pdf(file)
    else:
        content = read_docx(file)

    st.subheader("Resume Content 📄")
    st.text(content)

    # Extract skills
    user_skills = extract_skills(content)

    st.subheader("Your Skills 🎯")
    for skill in user_skills:
        st.write(f"✔ {skill}")

    if role:
        required = get_role_skills(role)

        if required:
            st.subheader(f"Skills Required for {role} 💼")
            for skill in required:
                st.write(f"👉 {skill}")

            # Missing skills
            missing = [s for s in required if s not in user_skills]

            st.subheader("Missing Skills ❌")
            if missing:
                for m in missing:
                    st.write(f"❌ {m}")
            else:
                st.success("You have all required skills 🎉")

            # 🤖 AI Suggestions
            if st.button("Get AI Suggestions 🤖"):
                suggestions = get_ai_suggestions(missing)
                st.subheader("AI Suggestions 💡")
                st.write(suggestions)

            # 📄 Generate Updated Resume
            if st.button("Generate Updated Resume 📄"):
                updated = generate_resume(content, missing)

                st.subheader("Updated Resume ✨")
                st.text(updated)

                # Save DOCX
                doc = Document()
                for line in updated.split("\n"):
                    doc.add_paragraph(line)

                doc.save("updated_resume.docx")

                # Download button
                with open("updated_resume.docx", "rb") as f:
                    st.download_button(
                        "Download Updated Resume 📥",
                        f,
                        file_name="updated_resume.docx"
                    )
        else:
            st.warning("Role not found ❌")