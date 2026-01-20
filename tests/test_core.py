import pytest
from llm_client import resolve_output_language, _parse_sc_blocks
from evidence import find_evidence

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

def test_find_evidence():
    text = "Machine learning is a field of AI. It allows computers to learn from data. Veriyle öğrenme, makine öğrenmesinin temelidir."
    bullet = "Machine learning allows computers to learn from data."
    evidence = find_evidence(bullet, text)
    assert evidence
    assert any("learn from data" in s for s in evidence)
