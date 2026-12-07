import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="AI Study Buddy", page_icon="🎓", layout="wide")
st.title("🎓 AI Study Buddy Pro")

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
    pdf_file = st.file_uploader("Upload Study Notes (PDF)", type=["pdf"])
    
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# Set system behavior based on selected mode
mode_instructions = {
    "Friendly Tutor (Simple Analogies)": "Explain concepts clearly to a student using simple everyday analogies.",
    "Exam Quiz Master (Ask 1 MCQ at a time)": "Act as an examiner. Ask ONE multiple-choice question at a time based on the topic or PDF. Wait for the user's answer before grading it and asking the next one.",
    "Quick Revision (Concise Bullet Notes)": "Summarize information into crisp, high-yield exam revision bullet points with bold key terms."
}

# --- CHAT MEMORY INITIALIZATION ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- CHAT INPUT ---
if prompt := st.chat_input("Ask a question, request a quiz, or ask about your PDF..."):
    # Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Prepare contents (Conversation history + optional PDF)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            conversation_text = "\n".join(
                [f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages]
            )
            contents = [conversation_text]
            if pdf_file is not None:
                contents.insert(0, types.Part.from_bytes(data=pdf_file.getvalue(), mime_type="application/pdf"))

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                config={"system_instruction": mode_instructions[mode]},
                contents=contents
            )
            reply = response.text
            st.markdown(reply)

    # Save AI reply to memory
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
