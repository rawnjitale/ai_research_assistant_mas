from urllib.parse import urlparse

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config


def _norm_url(url: str) -> str:
    p = urlparse(url)
    return f"{p.netloc.lower().removeprefix('www.')}{p.path.rstrip('/')}"


def deduplicate(sources: list[dict], threshold: float | None = None) -> list[dict]:
    """Drop duplicate URLs, then near-duplicate texts (TF-IDF cosine >= threshold).
    Keeps the first occurrence and renumbers ids from 1."""
    threshold = threshold or config.DEDUPE_THRESHOLD

    seen, unique = set(), []
    for s in sources:
        key = _norm_url(s["url"])
        if key not in seen:
            seen.add(key)
            unique.append(s)

    if len(unique) > 1:
        try:
            sim = cosine_similarity(TfidfVectorizer(stop_words="english").fit_transform(
                [s["content"] for s in unique]))
        except ValueError:  # empty vocabulary
            sim = None
        if sim is not None:
            kept: list[int] = []
            for i in range(len(unique)):
                if all(sim[i][j] < threshold for j in kept):
                    kept.append(i)
            unique = [unique[i] for i in kept]

    return [{**s, "id": n} for n, s in enumerate(unique, 1)]
