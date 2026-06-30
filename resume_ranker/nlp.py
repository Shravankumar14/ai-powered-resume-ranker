from __future__ import annotations

import re
from functools import lru_cache

try:
    import spacy
    from spacy.lang.en.stop_words import STOP_WORDS
except ImportError:
    spacy = None
    STOP_WORDS = {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "has",
        "in",
        "is",
        "it",
        "of",
        "on",
        "or",
        "that",
        "the",
        "to",
        "with",
    }


@lru_cache(maxsize=1)
def get_nlp():
    if spacy is None:
        return None

    try:
        return spacy.load("en_core_web_sm", disable=["ner"])
    except OSError:
        return spacy.blank("en")


def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9+#.\s-]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def preprocess_text(text: str) -> str:
    normalized = normalize_text(text)
    nlp = get_nlp()

    if nlp is None:
        return " ".join(
            word
            for word in normalized.split()
            if word not in STOP_WORDS and (len(word) > 1 or word.isdigit())
        )

    doc = nlp(normalized)
    tokens = []

    for token in doc:
        token_text = token.lemma_.strip() if token.lemma_ else token.text.strip()
        if not token_text or token_text in STOP_WORDS:
            continue
        if token.is_punct or token.is_space:
            continue
        if len(token_text) <= 1 and not token_text.isdigit():
            continue
        tokens.append(token_text)

    return " ".join(tokens)


def extract_keywords(text: str, top_n: int = 35) -> set[str]:
    processed = preprocess_text(text)
    words = [word for word in processed.split() if len(word) > 2 and word not in STOP_WORDS]
    frequencies = {}
    for word in words:
        frequencies[word] = frequencies.get(word, 0) + 1

    ranked = sorted(frequencies.items(), key=lambda item: item[1], reverse=True)
    return {word for word, _ in ranked[:top_n]}
