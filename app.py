import io
import streamlit as st
from docx import Document
from google import genai
from google.genai import types

st.set_page_config(page_title="AI Study Buddy", page_icon="🎓", layout="wide")
st.title("🎓 AI Study Buddy Pro (Multimodal)")

# Initialize Gemini client
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.header("⚙️ Study Settings")
    mode = st.selectbox(
        "Choose Tutor Mode:",
        [
            "Friendly Tutor (Simple Analogies)",
            "Exam Quiz Master (Ask 1 MCQ at a time)",
            "Quick Revision (Concise Bullet Notes)"
        ]
    )
    uploaded_file = st.file_uploader(
        "Upload Study Material (PDF, Image, Word, Text/Code)",
        type=["pdf", "png", "jpg", "jpeg", "webp", "docx", "txt", "md", "py", "csv"]
    )

    # Show image preview in sidebar if user uploads a diagram or photo
    if uploaded_file and uploaded_file.type.startswith("image/"):
        st.image(uploaded_file, caption="Uploaded Study Image", use_container_width=True)

    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# Set system behavior based on selected mode
mode_instructions = {
    "Friendly Tutor (Simple Analogies)": "Explain concepts clearly to a student using simple everyday analogies.",
    "Exam Quiz Master (Ask 1 MCQ at a time)": "Act as an examiner. Ask ONE multiple-choice question at a time based on the topic or uploaded material. Wait for the user's answer before grading it and asking the next one.",
    "Quick Revision (Concise Bullet Notes)": "Summarize information into crisp, high-yield exam revision bullet points with bold key terms."
}

# Helper function to convert any uploaded file format for Gemini
def prepare_uploaded_file(file):
    file_name = file.name.lower()
    if file_name.endswith(".docx"):
        doc = Document(io.BytesIO(file.getvalue()))
        full_text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
        return f"--- CONTENT FROM WORD DOCUMENT ({file.name}) ---\n{full_text}"
    elif file.type.startswith("text/") or file_name.endswith((".txt", ".md", ".py", ".csv")):
        text_content = file.getvalue().decode("utf-8", errors="ignore")
        return f"--- CONTENT FROM FILE ({file.name}) ---\n{text_content}"
    else:
        # Handles PDFs and Images (PNG, JPG, WEBP) directly as multimodal bytes
        return types.Part.from_bytes(data=file.getvalue(), mime_type=file.type)

# --- CHAT MEMORY INITIALIZATION ---
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- CHAT INPUT ---
if prompt := st.chat_input("Ask a question, explain an uploaded diagram, or quiz me on notes..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing material and thinking..."):
            conversation_text = "\n".join(
                [f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages]
            )
            contents = [conversation_text]
            if uploaded_file is not None:
                contents.insert(0, prepare_uploaded_file(uploaded_file))

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                config={"system_instruction": mode_instructions[mode]},
                contents=contents
            )
            reply = response.text
            st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})

# --- DOWNLOAD NOTES BUTTON ---
if st.session_state.messages:
    chat_export = "\n\n".join([f"### {m['role'].upper()}\n{m['content']}" for m in st.session_state.messages])
    st.sidebar.download_button(
        label="📥 Download Study Session",
        data=chat_export,
        file_name="study_notes.md",
        mime="text/markdown"
    )
