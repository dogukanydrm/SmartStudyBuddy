# SmartStudyBuddy

A local, privacy-friendly study assistant powered by Ollama LLMs.

## Features
- Upload PDF or TXT, extract text
- Summarize with evidence (source sentences)
- Extract key terms
- Generate quiz (Turkish/English, robust parsing)
- Quiz study mode: difficulty, show/hide answers, grade your answer
- Export: summary.txt, quiz.json, quiz.md, flashcards.csv
- Output language: Auto, Turkish, English
- Ollama health check and error handling

## Setup
1. Install [Ollama](https://ollama.com/) and run a model (e.g. `ollama run llama3`)
2. Clone this repo
3. `pip install -r requirements.txt`
4. `streamlit run streamlit_app.py`

## Usage
- Use the sidebar to select model, temperature, output language
- Upload a PDF or TXT file
- Use the tabs to view summary, key terms, and quiz
- Use study mode features in the Quiz tab
- Download results in various formats

## Ollama Requirement
- Ollama must be running locally (default: http://127.0.0.1:11434)
- Set `OLLAMA_MODEL` and `OLLAMA_URL` in `.env` if needed

## Running Tests
```
pip install pytest
pytest tests/
```

## Roadmap
- More export formats
- Smarter evidence extraction
- User progress tracking
- More grading options

## Screenshots
(placeholder)

---
MIT License
