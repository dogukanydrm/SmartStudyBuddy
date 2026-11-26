from io import BytesIO
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from PyPDF2 import PdfWriter
from streamlit.testing.v1 import AppTest

from text_extractors import extract_text


def upload(content, name="sample.txt"):
    file = BytesIO(content)
    file.name = name
    return file


def test_txt_can_be_read_again_on_rerun():
    file = upload("\ufeffAğ temelleri\nDNS names".encode("utf-8"))
    assert extract_text(file) == "Ağ temelleri\nDNS names"
    assert extract_text(file) == "Ağ temelleri\nDNS names"


def test_empty_document_returns_no_text():
    assert extract_text(upload(b" \n\t")) == ""
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    blank = upload(b"", "blank.pdf")
    writer.write(blank)
    assert extract_text(blank) == ""


@pytest.fixture
def app():
    with (
        patch("streamlit.file_uploader", return_value=upload(b"DNS resolves names. TCP provides reliable transport.")) as uploader,
        patch("llm_client.summarize_text", return_value="- DNS resolves names.") as summary,
        patch("llm_client.generate_quiz", return_value=[{"question": "What does DNS do?", "answer": "Resolves names."}]) as quiz,
        patch("llm_client.grade_answer", return_value={"score": 8, "explanation": "Correct idea."}) as grade,
        patch("requests.get", return_value=Mock(status_code=200)),
    ):
        at = AppTest.from_file(str(Path(__file__).parents[1] / "streamlit_app.py"))
        yield at, uploader, summary, quiz, grade


def test_study_interactions_do_not_regenerate_results(app):
    at, _, summary, quiz, grade = app
    at.run()
    assert not at.exception
    at.text_input(key="ua_1").set_value("It resolves names").run()
    next(b for b in at.button if b.label == "Grade my answer for Q1").click().run()
    assert grade.call_count == 1
    assert at.success[0].value.startswith("Score: 8/10")
    next(c for c in at.checkbox if c.label == "Show answers").check().run()
    assert summary.call_count == quiz.call_count == 1
    assert not at.exception


def test_new_document_or_settings_clear_old_results_and_answers(app):
    at, uploader, summary, quiz, _ = app
    at.run()
    at.text_input(key="ua_1").set_value("Old answer").run()
    uploader.return_value = upload(b"A router connects networks.", "router.txt")
    at.run()
    assert at.text_input(key="ua_1").value == ""
    assert summary.call_count == quiz.call_count == 2
    next(s for s in at.selectbox if s.label == "Output language").select("Turkish").run()
    assert summary.call_count == quiz.call_count == 3
    assert not at.exception
    uploader.return_value = None
    at.run()
    assert not at.tabs
    assert not at.exception


def test_empty_upload_does_not_call_model(app):
    at, uploader, summary, quiz, _ = app
    uploader.return_value = upload(b"  ")
    at.run()
    assert at.warning
    summary.assert_not_called()
    quiz.assert_not_called()


def test_sample_uses_real_document_processing(app):
    at, uploader, summary, quiz, _ = app
    uploader.return_value = None
    at.run()
    next(c for c in at.checkbox if c.label == "Try the included networking sample").check().run()
    assert "Computer Network Fundamentals" in summary.call_args.args[0]
    quiz.assert_called_once()
    assert not at.exception


def test_manual_generation_and_retry_after_failure(app):
    at, _, summary, quiz, _ = app
    summary.side_effect = RuntimeError("Model unavailable")
    at.run()
    assert at.error
    summary.side_effect = None
    next(c for c in at.checkbox if c.label.startswith("Auto Run")).uncheck().run()
    next(b for b in at.button if b.label == "Summarize").click().run()
    assert summary.call_count == 2
    quiz.assert_not_called()
    next(b for b in at.button if b.label == "Generate Quiz").click().run()
    quiz.assert_called_once()
    assert not at.exception
