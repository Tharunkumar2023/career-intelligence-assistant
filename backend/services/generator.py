from typing import List, Dict


def generate_answer(question: str, retrieved: List[Dict], match_data: Dict) -> Dict:
    """Basic answer generator for job/resume retrieval.

    Returns a readable summary based on retrieved passages and match metadata.
    """
    question_text = question.strip().lower()
    missing_skills = match_data.get("missing_skills", [])
    job_skills = match_data.get("job_skills", [])
    resume_skills = match_data.get("resume_skills", [])
    score = match_data.get("score_percent")

    def format_skill_list(skills: List[str]) -> str:
        if not skills:
            return "None detected."
        return "\n" + "\n".join(f"- {skill}" for skill in skills)

    def is_domain_question(text: str) -> bool:
        domain_terms = [
            "skill",
            "resume",
            "job",
            "fit",
            "match",
            "align",
            "experience",
            "gap",
            "role",
            "requirement",
            "qualification",
            "strength",
            "improve",
            "education",
        ]
        return any(term in text for term in domain_terms)

    if not is_domain_question(question_text):
        answer = (
            "I can only answer questions about resume and job description fit, skills, and alignment. "
            "Please ask something like 'What skills am I missing?' or 'How does my resume match this job?'."
        )
        return {"answer": answer, "sources": []}

    if "what skills" in question_text or "missing skill" in question_text or "skills am i missing" in question_text or "what am i missing" in question_text:
        if missing_skills:
            answer = (
                "Based on your resume and this job description, these skills appear to be missing from your resume:"
                f"{format_skill_list(missing_skills)}\n\n"
                "Focus on showing these skills in your experience, projects, or summary sections."
            )
        else:
            answer = (
                "Your resume already covers the key skills listed in this job description."
                "\n\nKeep highlighting your experience with the role's required technologies and projects."
            )
    elif "how does" in question_text and ("my resume" in question_text or "it match" in question_text or "match this job" in question_text or "align with this job" in question_text):
        overlap = sorted(set(job_skills).intersection(resume_skills))
        answer = (
            f"Your resume aligns with this job at a score of {score}% based on skills and content similarity."
            f"\n\nSkills already in common:{format_skill_list(overlap)}"
        )
        if missing_skills:
            answer += f"\n\nSkills to improve or add:{format_skill_list(missing_skills)}"
    elif "how" in question_text and ("fit" in question_text or "match" in question_text or "align" in question_text):
        overlap = sorted(set(job_skills).intersection(resume_skills))
        answer = (
            f"This resume matches the job at about {score}% based on skill overlap."
            f"\n\nCommon skills include:{format_skill_list(overlap)}"
        )
        if missing_skills:
            answer += f"\n\nSkills to improve or add:{format_skill_list(missing_skills)}"
    elif "improve" in question_text or "better" in question_text or "strength" in question_text:
        if missing_skills:
            answer = (
                "To improve fit for this job, focus on these missing skills:"
                f"{format_skill_list(missing_skills)}\n\n"
                "If possible, add examples of these skills in your experience or projects."
            )
        else:
            answer = (
                "Your resume already includes the primary skills for this job. "
                "To strengthen your fit further, emphasize your experience with the existing job skills and the business impact of your work."
            )
    else:
        if not retrieved:
            answer = (
                "I couldn't find enough content to answer that. "
                "Try asking specifically about skills, resume fit, or job alignment."
            )
        else:
            snippets = [r.get("document", "") for r in retrieved[:3]]
            intro = (
                f"I found {len(retrieved)} relevant passage{'s' if len(retrieved) != 1 else ''} that help answer your question." "\n\n"
            )
            summary_lines = []
            for idx, snippet in enumerate(snippets, start=1):
                first_line = snippet.strip().splitlines()[0] if snippet else "No text available."
                summary_lines.append(f"{idx}. {first_line}")
            summary = "\n".join(summary_lines)
            answer = (
                intro
                + summary
                + "\n\nIf this isn't what you meant, please ask a more specific question about resume or job fit."
            )

    sources = [{"id": r.get("id"), "distance": r.get("distance")} for r in retrieved[:5]]
    return {"answer": answer, "sources": sources}
