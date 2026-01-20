import re

import re

STOPWORDS = set([
    # English
    "the", "and", "is", "in", "to", "of", "a", "for", "on", "with", "as", "by", "an", "be", "at", "from", "that", "this",
    # Turkish
    "ve", "ile", "için", "bir", "bu", "şu", "gibi", "olarak", "da", "de", "mi", "mı", "mu", "mü"
])

def clean_text(text):
    text = text.lower()
    # Keep Turkish characters: ç, ğ, ı, ö, ş, ü
    text = re.sub(r"[^a-z0-9çğıöşü\s]", " ", text)
    return text

def truncate_text(text, max_chars):
    """Truncate text to max_chars, appending ... if truncated."""
    if len(text) > max_chars:
        return text[:max_chars] + "..."
    return text
