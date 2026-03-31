import logging
from typing import List

logger = logging.getLogger(__name__)

# ─── SCORING CONFIG ────────────────────────────────────────────
# Each skill has a weight. Core skills matter more than nice-to-haves.
SCORED_SKILLS = {
    # Core technical — high weight
    "python":           10,
    "machine learning": 10,
    "sql":              8,
    "data analysis":    8,
    "deep learning":    8,
    # Supporting technical — medium weight
    "pandas":           6,
    "numpy":            6,
    "scikit-learn":     6,
    "tensorflow":       6,
    "pytorch":          6,
    # Cloud/DevOps — medium weight
    "docker":           6,
    "git":              5,
    "aws":              6,
    "cloud computing":  6,
    # General — lower weight
    "communication":    4,
    "project management": 4,
    "agile":            4,
    "rest api":         5,
}

MAX_POSSIBLE = sum(SCORED_SKILLS.values())


def calculate_ats_score(skills: List[str]) -> float:
    """
    Calculate a weighted ATS score based on how many
    important skills the candidate has.

    Returns a score from 0 to 100.
    """
    earned = 0
    matched = []

    for skill, weight in SCORED_SKILLS.items():
        if skill in skills:
            earned += weight
            matched.append(skill)

    score = round((earned / MAX_POSSIBLE) * 100, 1)
    logger.info(f"ATS score: {score}% (matched {len(matched)}/{len(SCORED_SKILLS)} scored skills)")
    return score


def get_ats_breakdown(skills: List[str]) -> dict:
    """
    Returns a detailed breakdown of which scored skills
    were matched and which were missed. Useful for UI display.
    """
    matched = {}
    missed  = {}

    for skill, weight in SCORED_SKILLS.items():
        if skill in skills:
            matched[skill] = weight
        else:
            missed[skill] = weight

    return {
        "matched": matched,
        "missed": missed,
        "score": calculate_ats_score(skills)
    }