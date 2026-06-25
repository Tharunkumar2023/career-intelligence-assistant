import re
from typing import List

# Small skill lexicon for MVP; extend as needed.
SKILLS_LEXICON = [
    "python",
    "javascript",
    "aws",
    "docker",
    "kubernetes",
    "sql",
    "react",
    "node",
    "tensorflow",
    "pytorch",
    "git",
    "linux",
    "html",
    "css",
    "c++",
    "java",
]


def extract_skills(text: str) -> List[str]:
    found = set()
    lower = text.lower()
    for skill in SKILLS_LEXICON:
        # simple word boundary match
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, lower):
            found.add(skill)
    return sorted(found)
