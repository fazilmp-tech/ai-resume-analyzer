import spacy
import logging
from typing import List

logger = logging.getLogger(__name__)

# ─── Load spaCy model ──────────────────────────────────────────
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    raise RuntimeError(
        "spaCy model not found. Run: python -m spacy download en_core_web_sm"
    )


# ─── SKILLS DATABASE ──────────────────────────────────────────
# Organised by category for easier maintenance
SKILLS_DB = {
    "programming": [
        "python", "java", "c++", "c#", "javascript", "typescript",
        "ruby", "golang", "rust", "kotlin", "swift", "php", "scala", "r"
    ],
    "web": [
        "html", "css", "react", "angular", "vue", "django", "fastapi",
        "flask", "nodejs", "nextjs", "express", "tailwind", "bootstrap"
    ],
    "data_ai": [
        "machine learning", "deep learning", "data analysis", "data science",
        "natural language processing", "computer vision", "nlp",
        "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch",
        "keras", "opencv", "hugging face", "transformers", "llm"
    ],
    "databases": [
        "sql", "mysql", "postgresql", "mongodb", "redis", "sqlite",
        "elasticsearch", "oracle", "cassandra", "dynamodb"
    ],
    "cloud_devops": [
        "docker", "kubernetes", "aws", "azure", "gcp", "cloud computing",
        "ci/cd", "terraform", "jenkins", "git", "github", "linux",
        "devops", "microservices", "rest api", "graphql"
    ],
    "business": [
        "management", "leadership", "communication", "marketing",
        "seo", "sales", "negotiation", "finance", "accounting",
        "excel", "powerpoint", "project management", "agile", "scrum"
    ],
    "design": [
        "figma", "photoshop", "illustrator", "ui design", "ux design",
        "graphic design", "canva", "sketch"
    ],
    "engineering": [
        "cad", "solidworks", "autocad", "matlab", "embedded systems",
        "mechanical engineering", "civil engineering", "electrical engineering"
    ],
    "other": [
        "teaching", "research", "nursing", "pharmacy", "hr", "recruitment",
        "customer service", "public speaking", "content writing"
    ]
}

# Flatten to a set for fast lookup
ALL_SKILLS: set = set(
    skill for category in SKILLS_DB.values() for skill in category
)

# Multi-word phrases need special matching (sorted by length, longest first)
MULTI_WORD_SKILLS: list = sorted(
    [s for s in ALL_SKILLS if " " in s],
    key=len,
    reverse=True
)


def extract_skills(text: str) -> List[str]:
    """
    Extract skills from resume text using:
    1. Multi-word phrase matching (e.g. 'machine learning')
    2. Single-token NLP matching

    Returns sorted, deduplicated list of skill strings.
    """
    text_lower = text.lower()
    found = set()

    # ── Pass 1: multi-word phrase matching ──
    for phrase in MULTI_WORD_SKILLS:
        if phrase in text_lower:
            found.add(phrase)

    # ── Pass 2: single-token spaCy matching ──
    doc = nlp(text_lower[:100_000])  # cap for performance
    for token in doc:
        word = token.text.strip()
        if word in ALL_SKILLS and " " not in word:
            found.add(word)

    result = sorted(found)
    logger.info(f"Skills extracted: {len(result)} — {result}")
    return result


def get_skills_by_category(skills: List[str]) -> dict:
    """
    Group a list of extracted skills back into categories.
    Useful for frontend category breakdown charts.
    """
    categorized = {}
    for category, skill_list in SKILLS_DB.items():
        matched = [s for s in skills if s in skill_list]
        if matched:
            categorized[category] = matched
    return categorized