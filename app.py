import streamlit as st
import question_generator

st.set_page_config(
    page_title="AI PDF Quiz Generator",
    page_icon="📚",
    layout="wide"
)

st.title("📚 AI PDF Quiz Generator")
st.write("Upload a PDF and test your knowledge with AI-generated quizzes!")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")

    difficulty = st.selectbox(
        "Difficulty Level",
        ["Easy", "Medium", "Hard"]
    )

    num_questions = st.slider(
        "Number of Questions",
        5,
        20,
        10
    )

uploaded_pdf = st.file_uploader(
    "📤 Upload PDF",
    type=["pdf"]
)

if uploaded_pdf:

    st.success(f"Uploaded: {uploaded_pdf.name}")

    if st.button("🚀 Generate Quiz"):

        with st.spinner("Generating Quiz..."):

            questions = question_generator.generate_questions(
                uploaded_pdf,
                difficulty,
                num_questions
            )

        st.session_state["questions"] = questions

# Display Quiz
if "questions" in st.session_state:

    st.markdown("## 📝 Quiz")

    questions = st.session_state["questions"]

    score = 0

    for i, q in enumerate(questions):

        st.subheader(f"Question {i+1}")

        selected = st.radio(
            q["question"],
            q["options"],
            key=f"q{i}"
        )

        if st.button(
            f"Check Answer {i+1}",
            key=f"btn{i}"
        ):

            if selected == q["answer"]:

                st.success("✅ Correct!")

            else:

                st.error(
                    f"❌ Wrong! Correct Answer: {q['answer']}"
                )