import sys
from pathlib import Path

# Ensure the repository root is importable when pytest runs from its tests directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest

from summarizer_core import keywords, rank_sentences, split_sentences, summarize

TEXT = (
    "Artificial intelligence helps computers perform tasks that normally require human intelligence. "
    "Machine learning is a branch of artificial intelligence that learns patterns from data. "
    "Deep learning uses neural networks with many layers to learn complex representations. "
    "Students can use these methods to understand modern software systems. "
    "Good evaluation checks accuracy, coverage, clarity, and reliability."
)


def test_split_sentences_normalizes_whitespace():
    sentences = split_sentences("  " + TEXT.replace(". ", ".   ") + "  ")
    assert len(sentences) == 5


def test_keywords_excludes_common_stopwords():
    terms = keywords(TEXT)
    assert "artificial" in terms
    assert "the" not in terms


def test_rank_sentences_returns_one_score_per_sentence():
    sentences = split_sentences(TEXT)
    scores = rank_sentences(sentences)
    assert len(scores) == len(sentences)
    assert all(isinstance(score, float) for score in scores)


@pytest.mark.parametrize("length", ["Short", "Medium", "Long"])
@pytest.mark.parametrize("style", ["Structured notes", "Bullet points", "Paragraph"])
def test_summarize_supports_all_options(length, style):
    summary, points, terms = summarize(TEXT, length, style)
    assert summary.strip()
    assert points
    assert terms
    assert all(point in TEXT for point in points)


def test_summary_preserves_original_sentence_order():
    _, points, _ = summarize(TEXT, "Long", "Paragraph")
    positions = [TEXT.index(point) for point in points]
    assert positions == sorted(positions)


def test_empty_or_unusable_text_fails_clearly():
    with pytest.raises(ValueError, match="complete sentences"):
        summarize("short text", "Medium", "Paragraph")


def test_invalid_options_are_rejected():
    with pytest.raises(ValueError, match="summary length"):
        summarize(TEXT, "Huge", "Paragraph")
    with pytest.raises(ValueError, match="summary format"):
        summarize(TEXT, "Medium", "Flashy")


def test_chunk_size_validation():
    with pytest.raises(ValueError, match="Chunk size"):
        rank_sentences(split_sentences(TEXT), chunk_size=2)
