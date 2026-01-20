import json
import csv
from io import StringIO

def export_summary_txt(summary_bullets):
    return '\n'.join(summary_bullets)

def export_quiz_json(quiz):
    return json.dumps(quiz, ensure_ascii=False, indent=2)

def export_quiz_md(quiz):
    # Notion-friendly markdown
    lines = []
    for i, qa in enumerate(quiz, 1):
        lines.append(f"**Q{i}:** {qa['question']}")
        lines.append(f"**A{i}:** {qa['answer']}\n")
    return '\n'.join(lines)

def export_flashcards_csv(quiz):
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Q", "A"])
    for qa in quiz:
        writer.writerow([qa['question'], qa['answer']])
    return output.getvalue()
