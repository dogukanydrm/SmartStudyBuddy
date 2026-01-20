from pathlib import Path
from dotenv import load_dotenv

# Always load .env from the same folder as this file
load_dotenv(dotenv_path=Path(__file__).with_name(".env"))


import streamlit as st
import os
import logging
from text_extractors import extract_text
from llm_client import summarize_text, generate_quiz, grade_answer
from key_terms import extract_key_terms
from exporters import export_summary_txt, export_quiz_json, export_quiz_md, export_flashcards_csv

st.set_page_config(page_title="Smart Study Buddy", layout="centered")
st.title("Smart Study Buddy")


# Sidebar controls

st.sidebar.header("Model Settings")
default_model = os.getenv("OLLAMA_MODEL", "llama3.2")
model = st.sidebar.text_input("Ollama model name", value=default_model)
temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 0.5, 0.01)
language_options = ["Auto", "Turkish", "English"]
language_choice = st.sidebar.selectbox("Output language", options=language_options, index=0)
st.sidebar.caption("Tip: If you get 'model_not_supported', try another model+provider.")

# Health check for Ollama
import requests
ollama_status = "Unknown"
try:
    r = requests.get(os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/") + "/api/tags", timeout=3)
    if r.status_code == 200:
        ollama_status = ":green[Ollama running]"
    else:
        ollama_status = ":red[Ollama error]"
except Exception:
    ollama_status = ":red[Ollama not reachable]"
st.sidebar.markdown(f"**Ollama status:** {ollama_status}")

# Logging setup
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

# File upload and session state for text

uploaded_file = st.file_uploader("Upload PDF or TXT", type=["pdf", "txt"])
if "extracted_text" not in st.session_state:
    st.session_state["extracted_text"] = ""
if uploaded_file:
    try:
        text = extract_text(uploaded_file)
        st.session_state["extracted_text"] = text or ""
        logging.info("Text extracted from uploaded file.")
    except Exception as e:
        st.error(f"Text extraction failed: {e}")
        logging.error(f"Text extraction failed: {e}")
        st.stop()
text = st.session_state.get("extracted_text", "")
if not text and uploaded_file:
    st.warning("No text could be extracted. If this is a scanned PDF, PyPDF2 can’t read it (it’s basically an image). Try a TXT or a text-based PDF.")

if text:
    st.info(f"Extracted {len(text):,} characters.")
    with st.expander("Extracted Text"):
        st.write(text[:1000] + "..." if len(text) > 1000 else text)
    max_len = 12000
    if len(text) > max_len:
        st.warning(f"Text is too long (>{max_len} chars). Truncating for processing.")
        text = text[:max_len]

    # Action area
    st.markdown("### Actions")
    auto_run = st.checkbox("Auto Run (summary, key terms, quiz)", value=True)
    col1, col2, col3 = st.columns(3)
    summarize_clicked = col1.button("Summarize", disabled=auto_run)
    keyterms_clicked = col2.button("Extract Key Terms", disabled=auto_run)
    quiz_clicked = col3.button("Generate Quiz", disabled=auto_run)

    if auto_run or summarize_clicked:
        with st.spinner("Summarizing with LLM..."):
            try:
                summary = summarize_text(text, model=model, temperature=temperature, language_choice=language_choice)
                st.session_state["summary"] = summary
                logging.info("Summary generated.")
            except Exception as e:
                st.error(f"Summary failed: {e}")
                logging.error(f"Summary failed: {e}")
                st.stop()
    if auto_run or keyterms_clicked:
        try:
            key_terms = extract_key_terms(text)
            st.session_state["key_terms"] = key_terms
            logging.info("Key terms extracted.")
        except Exception as e:
            st.error(f"Key term extraction failed: {e}")
            logging.error(f"Key term extraction failed: {e}")
            st.stop()
    if auto_run or quiz_clicked:
        with st.spinner("Generating quiz with LLM..."):
            try:
                quiz = generate_quiz(text, num_questions=10, model=model, temperature=temperature, language_choice=language_choice)
                st.session_state["quiz"] = quiz
                logging.info("Quiz generated.")
            except Exception as e:
                st.error(f"Quiz generation failed: {e}")
                logging.error(f"Quiz generation failed: {e}")
                st.stop()

    # Tabs for results
    tabs = st.tabs(["Summary", "Key Terms", "Quiz"])

    # --- Summary Tab ---
    with tabs[0]:
        summary = st.session_state.get("summary", None)
        if summary:
            bullets = [b.strip("-• ") for b in summary.split("\n") if b.strip()]
            st.markdown("\n".join([f"- {b}" for b in bullets]))
            st.download_button("Download summary.txt", export_summary_txt(bullets), file_name="summary.txt")
        else:
            st.info("No summary yet.")

    # --- Key Terms Tab ---
    with tabs[1]:
        key_terms = st.session_state.get("key_terms", None)
        if key_terms:
            st.write(", ".join(key_terms))
        else:
            st.info("No key terms yet.")

    # --- Quiz Tab ---
    with tabs[2]:
        quiz = st.session_state.get("quiz", None)
        if quiz:
            # Study mode controls
            st.markdown("#### Study Mode")
            difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)
            show_answers = st.checkbox("Show answers", value=False)
            # Determine label prefix based on output language
            resolved_lang = language_choice
            if language_choice == "Auto":
                # Try to resolve from quiz content if possible
                if quiz and len(quiz) > 0 and any('C1' in k or 'S1' in k or 'cevap' in quiz[0]['answer'].lower() for k in quiz[0].values()):
                    resolved_lang = "Turkish"
                else:
                    resolved_lang = "English"
            label_q = "S" if resolved_lang == "Turkish" else "Q"
            label_a = "C" if resolved_lang == "Turkish" else "A"
            for i, qa in enumerate(quiz, 1):
                st.markdown(f"**{label_q}{i}:** {qa['question']}")
                if show_answers:
                    st.markdown(f"**{label_a}{i}:** {qa['answer']}")
                else:
                    user_answer = st.text_input(f"Your answer for {label_q}{i}", key=f"ua_{i}")
                    reveal = st.button(f"Reveal answer for {label_q}{i}", key=f"reveal_{i}")
                    if reveal:
                        st.markdown(f"**{label_a}{i}:** {qa['answer']}")
                    grade = st.button(f"Grade my answer for {label_q}{i}", key=f"grade_{i}")
                    if grade and user_answer:
                        with st.spinner("Grading your answer..."):
                            try:
                                feedback = grade_answer(qa['question'], qa['answer'], user_answer, model=model, temperature=temperature, language_choice=language_choice, difficulty=difficulty)
                                st.success(f"Score: {feedback['score']}/10\n\n{feedback['explanation']}")
                                logging.info(f"Graded answer for {label_q}{i}")
                            except Exception as e:
                                st.error(f"Grading failed: {e}")
                                logging.error(f"Grading failed: {e}")
            # Export buttons
            st.markdown("#### Export Quiz")
            st.download_button("Download quiz.json", export_quiz_json(quiz), file_name="quiz.json")
            st.download_button("Download quiz.md", export_quiz_md(quiz), file_name="quiz.md")
            st.download_button("Download flashcards.csv", export_flashcards_csv(quiz), file_name="flashcards.csv")
        else:
            st.info("No quiz yet.")
else:
    st.caption("Upload a PDF/TXT to start.")
