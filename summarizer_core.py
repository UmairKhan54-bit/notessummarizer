"""Explainable extractive summarization utilities for NoteWise."""
from collections import Counter
import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def split_sentences(text: str) -> list[str]:
    """Split normalized text into readable sentence candidates."""
    normalized = re.sub(r"\\s+", " ", (text or "")).strip()
    candidates = re.split(r"(?<=[.!?])\\s+", normalized)
    return [s.strip() for s in candidates if len(s.strip().split()) >= 5]


def keywords(text: str, limit: int = 12) -> list[str]:
    """Return frequent non-stopword terms, preserving frequency order."""
    words = re.findall(r"\\b[a-zA-Z][a-zA-Z'-]{2,}\\b", (text or "").lower())
    counts = Counter(w for w in words if w not in ENGLISH_STOP_WORDS)
    return [word for word, _ in counts.most_common(max(0, limit))]


def rank_sentences(sentences: list[str]) -> list[float]:
    """Score sentences by TF-IDF centrality with a light edge-position prior."""
    if not sentences:
        return []
    if len(sentences) == 1:
        return [1.0]
    try:
        matrix = TfidfVectorizer(stop_words="english", max_features=5000).fit_transform(sentences)
        scores = cosine_similarity(matrix).sum(axis=1).A1.tolist()
    except ValueError:
        scores = [1.0] * len(sentences)
    count = len(sentences)
    edge = max(1, count // 10)
    return [score + (0.12 if i < edge or i >= count - edge else 0.0)
            for i, score in enumerate(scores)]


def summarize(text: str, length: str = "Medium", style: str = "Structured notes"):
    """Return (summary, selected key points, keywords)."""
    length_map = {"Short": 0.15, "Medium": 0.25, "Long": 0.40}
    if length not in length_map:
        raise ValueError("Choose Short, Medium or Long summary length.")
    if style not in {"Structured notes", "Bullet points", "Paragraph"}:
        raise ValueError("Choose a supported summary format.")
    sentences = split_sentences(text)
    if not sentences:
        raise ValueError("Could not identify complete sentences. Try cleaner text.")
    count = max(2, min(len(sentences), round(len(sentences) * length_map[length])))
    scores = rank_sentences(sentences)
    chosen = sorted(sorted(range(len(sentences)), key=lambda i: scores[i], reverse=True)[:count])
    selected = [sentences[i] for i in chosen]
    if style == "Paragraph":
        summary = " ".join(selected)
    elif style == "Bullet points":
        summary = "\\n".join("• " + sentence for sentence in selected)
    else:
        cut = max(1, len(selected) // 2)
        summary = ("## Overview\\n" + " ".join(selected[:cut]) +
                   "\\n\\n## Key details\\n" +
                   "\\n".join("• " + sentence for sentence in selected[cut:]))
    return summary, selected[:8], keywords(text)
