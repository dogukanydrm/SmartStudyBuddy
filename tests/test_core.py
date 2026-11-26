import csv
import io
import json
from llm_client import resolve_output_language, _parse_sc_blocks, _parse_qa_blocks
from exporters import export_quiz_json, export_quiz_md, export_flashcards_csv

def test_resolve_output_language():
    assert resolve_output_language("Bu bir test cümlesidir.", "Auto") == "Turkish"
    assert resolve_output_language("This is a test sentence.", "Auto") == "English"
    assert resolve_output_language("irrelevant", "Turkish") == "Turkish"
    assert resolve_output_language("irrelevant", "English") == "English"

def test_parse_sc_blocks_turkish():
    raw = """
S1: Türkiye'nin başkenti neresidir?
C1: Ankara.
S2: En büyük okyanus hangisidir?
C2: Pasifik Okyanusu.
"""
    items = _parse_sc_blocks(raw, 2)
    assert len(items) == 2
    assert items[0]['question'].startswith("Türkiye")
    assert items[0]['answer'] == "Ankara."

def test_parse_english_quiz_discards_reasoning_and_limits_questions():
    raw = "<think>internal reasoning</think>\nQ1: What is DNS?\nA1: Name resolution.\nQ2: What is TCP?\nA2: Reliable transport."
    assert _parse_qa_blocks(raw, 1) == [{"question": "What is DNS?", "answer": "Name resolution."}]


def test_exports_preserve_unicode_and_csv_quoting():
    quiz = [{"question": "Ağ, nedir?", "answer": 'Bir "bağlantı".\nİki cihaz.'}]
    assert json.loads(export_quiz_json(quiz)) == quiz
    rows = list(csv.reader(io.StringIO(export_flashcards_csv(quiz))))
    assert rows == [["Q", "A"], [quiz[0]["question"], quiz[0]["answer"]]]
    assert quiz[0]["question"] in export_quiz_md(quiz)
