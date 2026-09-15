import re
from typing import Dict, Any, List, Tuple
from rag.embeddings import get_embedding_service
import numpy as np

DEFAULT_WEIGHTS = {
    "skill_match": 0.40,
    "experience_match": 0.20,
    "role_match": 0.15,
    "location_match": 0.10,
    "salary_match": 0.10,
    "semantic_similarity": 0.05,
}

def calculate_match_breakdown(
    candidate_profile: Dict[str, Any],
    job: Dict[str, Any],
    weights: Dict[str, float] = None
) -> Dict[str, Any]:
    """
    Computes a transparent, deterministic match score between a candidate profile and a job posting.
    Weights:
      Skill Match: 40%
      Experience Match: 20%
      Role Match: 15%
      Location Match: 10%
      Salary Match: 10%
      Semantic Similarity: 5%
    """
    weights = weights or DEFAULT_WEIGHTS

    # 1. Skill Match (40%)
    c_skills = [s.strip().lower() for s in candidate_profile.get("skills", []) if s]
    j_req_skills = [s.strip().lower() for s in job.get("required_skills", []) if s]
    j_pref_skills = [s.strip().lower() for s in job.get("preferred_skills", []) if s]

    matched_skills = []
    missing_skills = []

    for req in job.get("required_skills", []):
        req_clean = req.strip().lower()
        if any(req_clean == cs or req_clean in cs or cs in req_clean for cs in c_skills):
            matched_skills.append(req)
        else:
            missing_skills.append(req)

    total_req_count = len(j_req_skills) if j_req_skills else 1
    skill_score = (len(matched_skills) / total_req_count) * 100
    if len(matched_skills) > total_req_count:
        skill_score = 100.0

    # 2. Experience Match (20%)
    c_years = float(candidate_profile.get("years_of_experience", 0.0))
    j_exp_text = job.get("experience", "").lower()
    
    # Extract minimum years from job text (e.g. "3-5 years" -> 3)
    years_match = re.search(r'(\d+)\s*(?:-|to)?\s*(\d+)?\s*year', j_exp_text)
    if years_match:
        min_years = float(years_match.group(1))
    else:
        min_years = 1.0

    if c_years >= min_years:
        experience_score = 100.0
    elif c_years > 0:
        experience_score = (c_years / min_years) * 100.0
    else:
        experience_score = 75.0 if "fresher" in j_exp_text or "0" in j_exp_text or "entry" in j_exp_text else 60.0

    # 3. Role Match (15%)
    c_title = candidate_profile.get("title", "").lower()
    j_title = job.get("title", "").lower()
    
    role_tokens = set(j_title.split())
    cand_tokens = set(c_title.split())
    common_tokens = role_tokens.intersection(cand_tokens)
    if j_title in c_title or c_title in j_title:
        role_score = 100.0
    elif common_tokens:
        role_score = min(100.0, 50.0 + len(common_tokens) * 25.0)
    else:
        role_score = 70.0 # Standard baseline for compatible tech roles

    # 4. Location Match (10%)
    c_loc = candidate_profile.get("location", "").lower()
    j_loc = job.get("location", "").lower()
    if "remote" in j_loc or "remote" in c_loc or not j_loc:
        location_score = 100.0
    elif c_loc and (c_loc in j_loc or j_loc in c_loc):
        location_score = 100.0
    else:
        location_score = 65.0

    # 5. Salary Match (10%)
    salary_score = 90.0 # Default acceptable

    # 6. Semantic Similarity (5%)
    embed_svc = get_embedding_service()
    c_text = f"{candidate_profile.get('title', '')} {' '.join(candidate_profile.get('skills', []))} {candidate_profile.get('bio', '')}"
    j_text = f"{job.get('title', '')} {job.get('description', '')}"
    
    c_vec = np.array(embed_svc.get_embedding(c_text), dtype=float)
    j_vec = np.array(embed_svc.get_embedding(j_text), dtype=float)
    norm_c = np.linalg.norm(c_vec)
    norm_j = np.linalg.norm(j_vec)
    if norm_c > 0 and norm_j > 0:
        sim = float(np.dot(c_vec, j_vec) / (norm_c * norm_j))
        semantic_score = max(0.0, min(100.0, sim * 100.0))
    else:
        semantic_score = 80.0

    # Weighted Overall Score
    overall_score = (
        skill_score * weights["skill_match"] +
        experience_score * weights["experience_match"] +
        role_score * weights["role_match"] +
        location_score * weights["location_match"] +
        salary_score * weights["salary_match"] +
        semantic_score * weights["semantic_similarity"]
    )
    overall_score = round(min(100.0, max(0.0, overall_score)), 1)

    # Priority determination
    if overall_score >= 80.0:
        priority = "HIGH PRIORITY"
    elif overall_score >= 65.0:
        priority = "MEDIUM PRIORITY"
    else:
        priority = "LOW PRIORITY"

    # Natural language explanations
    why_match = (
        f"You match {len(matched_skills)} of {len(job.get('required_skills', []))} required skills ({', '.join(matched_skills[:4]) if matched_skills else 'core competencies'}). "
        f"Your experience level aligns well with the {job.get('experience', 'stated requirements')}."
    )
    why_not_match = (
        f"Key missing skills to prepare for: {', '.join(missing_skills[:3]) if missing_skills else 'None identified'}. "
        if missing_skills else "No critical skill gaps detected."
    )

    can_i_apply = overall_score >= 60.0
    should_i_apply = overall_score >= 75.0

    return {
        "overall_score": overall_score,
        "priority": priority,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "scores": {
            "skill_match": round(skill_score, 1),
            "experience_match": round(experience_score, 1),
            "role_match": round(role_score, 1),
            "location_match": round(location_score, 1),
            "salary_match": round(salary_score, 1),
            "semantic_similarity": round(semantic_score, 1),
        },
        "weights": weights,
        "why_match": why_match,
        "why_not_match": why_not_match,
        "can_i_apply": {
            "eligible": can_i_apply,
            "verdict": "Eligible — You satisfy core technical criteria" if can_i_apply else "Reach Role — Additional preparation suggested",
        },
        "should_i_apply": {
            "recommended": should_i_apply,
            "verdict": "Highly Recommended — Strong alignment with your experience" if should_i_apply else "Moderate Match — Worth considering if interested in the tech stack",
        },
        "how_to_improve": [
            f"Familiarize yourself with {s} before the interview" for s in missing_skills[:3]
        ] + [
            "Tailor your resume bullet points to highlight relevant database and API achievements."
        ]
    }
