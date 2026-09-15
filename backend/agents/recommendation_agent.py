from typing import Dict, Any, List
from agents.matching_agent import calculate_match_breakdown

def generate_personalized_recommendations(
    candidate_profile: Dict[str, Any],
    preferences: Dict[str, Any],
    jobs: List[Dict[str, Any]],
    limit: int = 10
) -> List[Dict[str, Any]]:
    """
    Ranks job opportunities for a candidate based on:
    - Match score
    - Career preferences (Roles, Work mode, Locations)
    - Experience alignment
    - Categorizes into HIGH / MEDIUM / LOW Priority with tailored justifications.
    """
    recommended = []
    seen_keys = set()
    preferred_roles = [r.lower() for r in preferences.get("preferred_roles", [])]
    work_pref = preferences.get("work_preference", "").lower()
    preferred_locations = [l.lower() for l in preferences.get("preferred_locations", [])]

    for job in jobs:
        c_name = (job.get("company") or "").strip().lower()
        t_name = (job.get("title") or "").strip().lower()
        key = (c_name, t_name)
        if key in seen_keys:
            continue
        seen_keys.add(key)

        match_analysis = calculate_match_breakdown(candidate_profile, job)
        score = match_analysis["overall_score"]
        
        # Boost score slightly if role matches preferred roles
        j_title_lower = job.get("title", "").lower()
        if any(pr in j_title_lower for pr in preferred_roles):
            score = min(100.0, score + 3.0)

        # Boost if location matches preference
        j_loc_lower = job.get("location", "").lower()
        if work_pref == "remote" and "remote" in j_loc_lower:
            score = min(100.0, score + 2.0)

        # Categorize Priority
        if score >= 82.0:
            priority = "HIGH PRIORITY"
            rationale = (
                f"Strong match ({score:.0f}%). Directly targets your strengths in "
                f"{', '.join(match_analysis['matched_skills'][:3]) if match_analysis['matched_skills'] else 'core tech'}."
            )
        elif score >= 68.0:
            priority = "MEDIUM PRIORITY"
            rationale = (
                f"Good opportunity ({score:.0f}%). Matches your foundation, with minor skill gaps in "
                f"{', '.join(match_analysis['missing_skills'][:2]) if match_analysis['missing_skills'] else 'specialized tools'}."
            )
        else:
            priority = "LOW PRIORITY"
            rationale = f"Potential stretch role ({score:.0f}%). Significant preparation recommended before applying."

        rec_entry = {
            "job": job,
            "match_score": round(score, 1),
            "priority": priority,
            "matched_skills": match_analysis["matched_skills"],
            "missing_skills": match_analysis["missing_skills"],
            "match_breakdown": match_analysis["scores"],
            "recommendation_reason": rationale,
            "why_match": match_analysis["why_match"],
            "why_not_match": match_analysis["why_not_match"],
            "can_i_apply": match_analysis["can_i_apply"],
            "should_i_apply": match_analysis["should_i_apply"],
            "how_to_improve": match_analysis["how_to_improve"],
        }
        recommended.append(rec_entry)

    # Sort descending by match score
    recommended.sort(key=lambda x: x["match_score"], reverse=True)
    return recommended[:limit]
