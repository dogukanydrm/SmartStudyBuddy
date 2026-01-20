from collections import Counter
from utils import clean_text, STOPWORDS

def extract_key_terms(text, top_n=10):
    words = clean_text(text).split()
    words = [w for w in words if w not in STOPWORDS and len(w) > 2]
    most_common = Counter(words).most_common(top_n)
    return [w for w, _ in most_common]
