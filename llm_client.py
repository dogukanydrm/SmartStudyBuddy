
# --- Ensure all imports and globals are at the top ---
import os
import re
import json
from pathlib import Path
import requests
from dotenv import load_dotenv

# Load .env reliably (same folder as this file)
load_dotenv(dotenv_path=Path(__file__).with_name(".env"))
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

# --- Function definitions below ---

def grade_answer(question, correct_answer, user_answer, model=DEFAULT_MODEL, temperature=0.3, language_choice="Auto", difficulty="Medium"):
    """
    Use LLM to grade user's answer (0-10) and give brief feedback.
    """
    out_lang = resolve_output_language(user_answer or question or correct_answer, language_choice)
    if out_lang == "Turkish":
        prompt = f"""
Aşağıdaki sınav sorusu, doğru cevap ve öğrenci cevabı verilmiştir.
Sen bir öğretmensin. Öğrenci cevabını 0-10 arası puanla ve 1-2 cümleyle kısaca açıkla. Sadece puan ve açıklama ver.

Zorluk: {difficulty}

Soru: {question}
Doğru cevap: {correct_answer}
Öğrenci cevabı: {user_answer}
""".strip()
    else:
        prompt = f"""
Below is a quiz question, correct answer, and student answer.
You are a teacher. Grade the student answer from 0-10 and give a brief (1-2 sentence) explanation. Only output the score and explanation.

Difficulty: {difficulty}

Question: {question}
Correct answer: {correct_answer}
Student answer: {user_answer}
""".strip()
    response = _ollama_generate(prompt, model=model, temperature=temperature)
    response = _strip_think(response)
    # Try to extract score and explanation
    m = re.search(r"(\d{1,2})[\s\-:]*([\s\S]+)", response)
    if m:
        score = int(m.group(1))
        explanation = m.group(2).strip()
        if score > 10: score = 10
        if score < 0: score = 0
        return {"score": score, "explanation": explanation}
    return {"score": 0, "explanation": response.strip() or "No feedback."}

import os
import re
import json
from pathlib import Path
import requests
from dotenv import load_dotenv

# Load .env reliably (same folder as this file)
load_dotenv(dotenv_path=Path(__file__).with_name(".env"))
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
DEFAULT_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")


# ---------------------------
# Language resolution
# ---------------------------
def resolve_output_language(text: str, language_choice: str) -> str:
    """
    Returns 'Turkish' or 'English'.
    - If user selects Turkish/English -> force it.
    - If Auto -> detect from input text.
    """
    if language_choice == "Turkish":
        return "Turkish"
    if language_choice == "English":
        return "English"

    lowered = text.lower()
    if any(ch in lowered for ch in "çğıöşü"):
        return "Turkish"

    common_tr = [" ve ", " bir ", " için ", " olarak ", " ile ", " bu ", " da ", " de ", " ise "]
    hits = sum(1 for w in common_tr if w in lowered)
    return "Turkish" if hits >= 2 else "English"


def _strip_think(s: str) -> str:
    return re.sub(r"<think>[\s\S]*?</think>", "", s, flags=re.IGNORECASE).strip()


def _ollama_generate(prompt: str, model: str, temperature: float = 0.5) -> str:
    """
    Calls Ollama local server (no keys, no quota).
    """
    url = f"{OLLAMA_URL.rstrip('/')}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": temperature,
        },
    }
    r = requests.post(url, json=payload, timeout=120)
    if r.status_code != 200:
        raise RuntimeError(f"Ollama error ({r.status_code}): {r.text}")
    data = r.json()
    return data.get("response", "").strip()


# ---------------------------
# Summary
# ---------------------------
def summarize_text(
    text: str,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.3,
    language_choice: str = "Auto",
) -> str:
    text = text.strip()
    if len(text) > 12000:
        text = text[:12000]

    out_lang = resolve_output_language(text, language_choice)

    if language_choice == "Auto":
        prompt = f"""
You are a concise study assistant.
OUTPUT LANGUAGE MUST BE {out_lang}.

Summarize the text in 6-10 bullet points.
- Use the same terminology as the text.
- Keep bullets short.
- No extra commentary.

TEXT:
{text}
""".strip()
    else:
        prompt = f"""
You are a concise study assistant.
OUTPUT LANGUAGE MUST BE {out_lang}. Never use any other language.

Summarize the text in 6-10 bullet points.
- If the text is in a different language, translate as needed.
- Keep bullets short.
- No extra commentary.

TEXT:
{text}
""".strip()

    out = _ollama_generate(prompt, model=model, temperature=temperature)
    out = _strip_think(out)

    # If forced language, retry once with stronger instruction
    if language_choice in ("Turkish", "English"):
        retry = f"""
IMPORTANT:
Rewrite the summary in {out_lang} ONLY.
Use bullet points. No extra text.

TEXT:
{text}
""".strip()
        out2 = _strip_think(_ollama_generate(retry, model=model, temperature=temperature))
        if out2:
            return out2

    return out


# ---------------------------
# Quiz parsing
# ---------------------------
def _parse_sc_blocks(raw: str, num_questions: int) -> list[dict]:
    raw = _strip_think(raw)
    pattern = re.compile(
        r"(?:^|\n)\s*S\s*(\d+)\s*[:\-\)]\s*(.+?)\s*"
        r"(?:\n\s*C\s*\1\s*[:\-\)]\s*(.+?))"
        r"(?=\n\s*S\s*\d+\s*[:\-\)]|\Z)",
        re.DOTALL | re.IGNORECASE,
    )
    items = []
    for _, q, a in pattern.findall(raw):
        q = " ".join(q.split()).strip()
        a = " ".join(a.split()).strip()
        if q and a:
            items.append({"question": q, "answer": a})
    return items[:num_questions]


def _parse_qa_blocks(raw: str, num_questions: int) -> list[dict]:
    raw = _strip_think(raw)
    pattern = re.compile(
        r"(?:^|\n)\s*Q\s*(\d+)\s*[:\-\)]\s*(.+?)\s*"
        r"(?:\n\s*A\s*\1\s*[:\-\)]\s*(.+?))"
        r"(?=\n\s*Q\s*\d+\s*[:\-\)]|\Z)",
        re.DOTALL | re.IGNORECASE,
    )
    items = []
    for _, q, a in pattern.findall(raw):
        q = " ".join(q.split()).strip()
        a = " ".join(a.split()).strip()
        if q and a:
            items.append({"question": q, "answer": a})
    return items[:num_questions]


def _parse_any(raw: str, num_questions: int, out_lang: str) -> list[dict]:
    if out_lang == "Turkish":
        items = _parse_sc_blocks(raw, num_questions)
        if items:
            return items
    items = _parse_qa_blocks(raw, num_questions)
    return items


# ---------------------------
# Quiz generation
# ---------------------------
def generate_quiz(
    text: str,
    num_questions: int = 10,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.5,
    language_choice: str = "Auto",
):
    text = text.strip()
    if len(text) > 12000:
        text = text[:12000]

    out_lang = resolve_output_language(text, language_choice)

    if out_lang == "Turkish":
        prompt = f"""
Sen bir quiz oluşturucususun.

Metne dayalı TAM {num_questions} açık uçlu sınav sorusu ve cevap üret.
SADECE şu formatı kullan. Başka hiçbir şey yazma:

S1: <soru>
C1: <cevap>
S2: <soru>
C2: <cevap>
...
S{num_questions}: <soru>
C{num_questions}: <cevap>

Kurallar:
- Sadece Türkçe kullan. İngilizce kelime veya başka dil kullanma.
- Sorular ve cevaplar arasında tekrar, kopya veya neredeyse aynı ifadeler olmasın.
- Her soru farklı türde olmalı: tanım, örnek, karşılaştırma, uygulama, neden-sonuç gibi çeşitlilik sağla.
- Her cevap 1-3 cümle olmalı ve bilgilendirici olmalı.
- JSON/markdown YOK.
- Gerekçe/<think> YOK.
- ÇIKTI DİLİ MUTLAKA Türkçe.

METİN:
{text}
""".strip()
    else:
        prompt = f"""
You are a quiz generator.

Create EXACTLY {num_questions} open-ended quiz questions WITH answers based on the text.
Output ONLY this format. No extra text:

Q1: <question>
A1: <answer>
Q2: <question>
A2: <answer>
...
Q{num_questions}: <question>
A{num_questions}: <answer>

Rules:
- No JSON/markdown.
- No reasoning/<think>.
- Answers short (1-3 sentences).
- OUTPUT LANGUAGE MUST BE English.

TEXT:
{text}
""".strip()

    raw = _ollama_generate(prompt, model=model, temperature=temperature)
    raw = _strip_think(raw)
    quiz = _parse_any(raw, num_questions, out_lang)

    # Retry once if parsing weak
    if len(quiz) < max(3, num_questions // 2):
        if out_lang == "Turkish":
            retry_prompt = f"""
SADECE VE SADECE ŞU FORMATTA YAZ (BAŞKA HİÇBİR ŞEY YAZMA):

S1: <soru>
C1: <cevap>
...
S{num_questions}: <soru>
C{num_questions}: <cevap>

- Tamamı Türkçe.
- Cevap 1-3 cümle.
- <think>/gerekçe yok.

METİN:
{text}
""".strip()
        else:
            retry_prompt = f"""
OUTPUT ONLY THIS EXACT FORMAT (NO EXTRA LINES):

Q1: <question>
A1: <answer>
...
Q{num_questions}: <question>
A{num_questions}: <answer>

- English only.
- Answers 1-3 sentences.
- No <think>.

TEXT:
{text}
""".strip()

        raw2 = _strip_think(_ollama_generate(retry_prompt, model=model, temperature=temperature))
        quiz2 = _parse_any(raw2, num_questions, out_lang)
        if len(quiz2) >= max(3, num_questions // 2):
            return quiz2
        return [{"question": "Quiz generation parsing failed.", "answer": raw2[:1200]}]

    return quiz
