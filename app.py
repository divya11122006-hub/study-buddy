import os
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="AI Study Buddy", page_icon="🎓")
st.title("🎓 My Personal AI Study Buddy")
st.write("Ask any question or upload a PDF to study!")

# Safely loads your hidden API key from Streamlit Secrets
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

pdf_file = st.file_uploader("1. Upload a PDF (Optional)", type=["pdf"])
question = st.text_area("2. What do you want to learn or ask?", placeholder="e.g., Explain REST APIs simply, or summarize this PDF.")

if st.button("Ask AI Tutor"):
    if not question.strip():
        st.warning("⚠️ Please type a question first!")
    else:
        with st.spinner("Thinking..."):
            parts = [question]
            if pdf_file is not None:
                parts.insert(0, types.Part.from_bytes(data=pdf_file.read(), mime_type="application/pdf"))
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=parts
            )
            st.subheader("AI Tutor:")
            st.write(response.text)

