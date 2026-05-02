import re
from typing import Tuple, List
_STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "shall", "can", "need", "dare",
    "ought", "used", "we", "you", "he", "she", "it", "they", "i", "my",
    "your", "our", "their", "this", "that", "these", "those", "as", "if",
    "so", "yet", "not", "no", "nor", "both", "either", "neither", "each",
    "few", "more", "most", "other", "some", "such", "than", "too", "very",
    "just", "because", "while", "although", "though", "however", "therefore",
    "also", "up", "out", "about", "into", "through", "during", "before",
    "after", "above", "below", "between", "under", "over", "then", "once",
    "here", "there", "when", "where", "why", "how", "all", "both", "any",
    "its", "only", "own", "same", "who", "which", "whom", "what", "whose",
    "us", "him", "her", "me", "make", "use", "work", "new", "good", "well",
    "must", "able", "etc", "ie", "eg", "per", "via",
}


def _tokenize(text: str) -> List[str]:
    """Lower-case the text and split into words, removing punctuation."""
    text = text.lower()
    words = re.findall(r"[a-z][a-z0-9+#.\-]*[a-z0-9]|[a-z]", text)
    return [w for w in words if w not in _STOP_WORDS and len(w) > 2]


def _extract_keywords(text: str, top_n: int = 80) -> List[str]:
    """
    Return the most frequent meaningful words from *text*.
    Using simple frequency ranking — good enough for ATS keyword matching.
    """
    tokens = _tokenize(text)
    freq: dict = {}
    for token in tokens:
        freq[token] = freq.get(token, 0) + 1

    # Sort by frequency, descending
    sorted_kws = sorted(freq.keys(), key=lambda k: freq[k], reverse=True)
    return sorted_kws[:top_n]


def calculate_score(
    resume_text: str,
    job_desc: str,
) -> Tuple[int, List[str], List[str]]:
    """
    Compare resume against job description keywords.

    Returns
    -------
    score   : int   — 0-100 ATS compatibility percentage
    matched : list  — keywords found in both resume and JD
    missing : list  — important JD keywords absent from resume
    """
    if not resume_text.strip() or not job_desc.strip():
        return 0, [], []

    jd_keywords     = set(_extract_keywords(job_desc, top_n=60))
    resume_keywords = set(_extract_keywords(resume_text, top_n=200))

    matched = sorted(jd_keywords & resume_keywords)
    missing = sorted(jd_keywords - resume_keywords)

    if len(jd_keywords) == 0:
        return 0, [], []

    raw_score = len(matched) / len(jd_keywords) * 100

    # Slight boost for longer resumes (more content coverage)
    coverage_bonus = min(5, len(resume_keywords) / 40)
    score = min(100, int(raw_score + coverage_bonus))

    # Cap matched / missing lists for display (top 20 each)
    matched_display = matched[:20]
    missing_display = missing[:20]

    return score, matched_display, missing_display
