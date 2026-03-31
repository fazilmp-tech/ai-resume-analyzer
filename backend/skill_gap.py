import logging
from typing import List

logger = logging.getLogger(__name__)

# ─── INDUSTRY SKILL REQUIREMENTS ──────────────────────────────
# Organised by priority tier for better feedback
INDUSTRY_SKILLS = {
    "critical": [
        "python", "machine learning", "sql", "data analysis", "git"
    ],
    "important": [
        "pandas", "numpy", "deep learning", "docker", "cloud computing",
        "rest api", "scikit-learn"
    ],
    "nice_to_have": [
        "tensorflow", "pytorch", "kubernetes", "aws", "azure",
        "agile", "project management"
    ]
}

# Flat list of all required skills
ALL_REQUIRED: list = [
    s for tier in INDUSTRY_SKILLS.values() for s in tier
]


def detect_skill_gap(user_skills: List[str]) -> List[str]:
    """
    Return a list of missing industry skills (all tiers combined).
    Sorted by priority: critical first, then important, then nice-to-have.
    """
    missing = []
    for tier_skills in INDUSTRY_SKILLS.values():
        for skill in tier_skills:
            if skill not in user_skills:
                missing.append(skill)

    logger.info(f"Skill gap: {len(missing)} missing skills.")
    return missing


def detect_skill_gap_with_priority(user_skills: List[str]) -> dict:
    """
    Return missing skills grouped by priority tier.
    Useful for frontend to show critical gaps prominently.
    """
    result = {}
    for tier, skills in INDUSTRY_SKILLS.items():
        missing = [s for s in skills if s not in user_skills]
        if missing:
            result[tier] = missing

    return result