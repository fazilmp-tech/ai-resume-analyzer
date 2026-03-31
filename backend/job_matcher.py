import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from data.job_dataset import JOBS, TITLES

logger = logging.getLogger(__name__)

# ─── Pre-fit vectorizer at startup (cached) ────────────────────
_vectorizer = TfidfVectorizer(
    stop_words="english",
    ngram_range=(1, 2),   # captures "machine learning", "data science" etc.
    max_features=5000
)
_job_vectors = _vectorizer.fit_transform(JOBS)
logger.info(f"Job vectorizer fitted on {len(JOBS)} job profiles.")


def _match_label(score: float) -> str:
    if score >= 75:
        return "Strong Match"
    elif score >= 50:
        return "Good Match"
    elif score >= 30:
        return "Partial Match"
    else:
        return "Weak Match"


def recommend_jobs_with_scores(resume_text: str, top_n: int = 5) -> list[dict]:
    """
    Rank all jobs by TF-IDF cosine similarity to the resume.
    Returns top_n results with title, match %, and match label.
    """
    if not resume_text.strip():
        return []

    resume_vector = _vectorizer.transform([resume_text])
    similarity = cosine_similarity(resume_vector, _job_vectors).flatten()
    ranked_indices = similarity.argsort()[::-1][:top_n]

    results = []
    for i in ranked_indices:
        score = round(float(similarity[i]) * 100, 1)
        results.append({
            "title": TITLES[i],
            "match": score,
            "label": _match_label(score)
        })

    logger.info(f"Top job match: {results[0]['title']} at {results[0]['match']}%")
    return results