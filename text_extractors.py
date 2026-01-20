import PyPDF2
import io
import re

def extract_text(uploaded_file):
    text = ""
    if uploaded_file.name.lower().endswith(".pdf"):
        # Read PDF bytes and use BytesIO for PyPDF2
        pdf_bytes = uploaded_file.getvalue()
        reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
        for page in reader.pages:
            page_text = page.extract_text() or ""
            text += page_text
    elif uploaded_file.name.lower().endswith(".txt"):
        # Decode with utf-8, ignore errors
        text = uploaded_file.read().decode("utf-8", errors="ignore")
    # Clean up: collapse multiple spaces/newlines
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"[\r\n]+", "\n", text)
    text = text.strip()
    if not text:
        return ("No extractable text found. This may be a scanned PDF or an image-based document. "
                "Try using a text-based PDF or TXT file.")
    return text
