from typing import List, Dict

# Simple heuristic priority for learning order (lower = learn earlier)
PRIORITY = {
    "docker": 1,
    "git": 1,
    "linux": 2,
    "aws": 3,
    "kubernetes": 4,
    "sql": 2,
    "python": 1,
    "javascript": 1,
    "react": 2,
}

# Simple resource links (example)
RESOURCES = {
    "docker": "https://docs.docker.com/get-started/",
    "git": "https://git-scm.com/book/en/v2",
    "linux": "https://linuxjourney.com/",
    "aws": "https://aws.amazon.com/training/",
    "kubernetes": "https://kubernetes.io/docs/tutorials/",
    "sql": "https://www.w3schools.com/sql/",
    "python": "https://docs.python.org/3/tutorial/",
    "javascript": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide",
    "react": "https://reactjs.org/docs/getting-started.html",
}


def recommend_learning_order(missing_skills: List[str]) -> List[Dict]:
    # sort by priority (lower first), then alphabetically
    def score(skill: str):
        return (PRIORITY.get(skill.lower(), 99), skill.lower())

    ordered = sorted(missing_skills, key=score)
    recommendations = []
    for s in ordered:
        recommendations.append({
            "skill": s,
            "priority": PRIORITY.get(s.lower(), 99),
            "resource": RESOURCES.get(s.lower(), "https://www.google.com/search?q=" + s),
        })
    return recommendations
