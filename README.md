# SmartStudyBuddy

A study assistant that turns PDF and TXT material into summaries, key terms, and practice questions using a local Ollama model and a Streamlit interface.

## My contribution

I defined the application concept and intended learning workflows, and specified requirements for document summarization, key-term extraction, and quiz generation.

## Study workflow

1. Upload a text-based PDF or UTF-8 TXT file.
2. Select an installed Ollama model and choose English, Turkish, or automatic language selection.
3. Review a bullet-point summary and frequently occurring key terms.
4. Practice with generated questions, reveal answers, or request feedback on your answer.
5. Export the summary as TXT, the quiz as JSON or Markdown, or question-and-answer flashcards as CSV.

The interface includes model availability checks, temperature controls, and automatic or manual generation.

## Project technologies

Python, Streamlit, Ollama, PyPDF2, Requests, and python-dotenv.

## Run locally

Use Python 3.9 or newer and install [Ollama](https://ollama.com/). Ensure Ollama is running and download the model used by the application's default settings:

```sh
ollama pull llama3.2
git clone https://github.com/dogukanydrm/SmartStudyBuddy.git
cd SmartStudyBuddy
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Or on macOS/Linux:

```sh
source .venv/bin/activate
```

Then install dependencies and start the interface:

```sh
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Optional settings go in a `.env` file beside `streamlit_app.py`:

```dotenv
OLLAMA_MODEL=llama3.2
OLLAMA_URL=http://127.0.0.1:11434
```

The model name in the sidebar must match a model installed in Ollama. Keep `.env` out of version control.

## Current limitations

- Processing uses the first 12,000 characters of extracted text. Longer documents are truncated.
- Scanned PDFs need OCR before upload; OCR is not included.
- Summaries and quizzes are generated text and should be checked against the original material. Source-sentence citations are not implemented in the current application.
- Key terms use word frequency and a small English/Turkish stopword list. Automatic language selection uses a heuristic.
- Quiz parsing and grading depend on model output. Grades are study feedback, not formal assessment.
- The Difficulty control is passed to answer grading; it does not regenerate the quiz at a different difficulty.
- With Auto Run enabled, interface interactions can trigger generation again. Disable it to use the individual action buttons.

With the default local Ollama address, model requests go to your own machine. Changing `OLLAMA_URL` changes the destination receiving document text. Local setup and access controls still matter.

## Test status

The repository contains tests for language selection, quiz parsing, and evidence extraction. However, `tests/test_core.py` imports `evidence.find_evidence`, and the current repository does not contain that module. The full test suite is therefore not ready to pass as checked in.

After that missing-module issue is resolved, the test command is:

```sh
python -m pip install pytest
python -m pytest tests/
```

## Screenshots

Verified application screenshots have not yet been added. The workflow above describes the current implementation; no mock interface images are presented as application output.

## Next improvements

- Resolve the missing evidence module and align the tests with supported features.
- Add real screenshots using a non-sensitive sample document.
- Improve handling of empty or scanned documents and repeated generation during study mode.
- Explore source evidence and progress tracking as future features.

## Author and license

[Doğukan Tahir Yıldırım](https://www.linkedin.com/in/dogukanyldrm/) · [GitHub profile](https://github.com/dogukanydrm)

[MIT License](LICENSE).
