from collections import Counter
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from core.database import profiles_col, jobs_col, serialize_doc
from core.responses import APIResponse
from agents.skill_gap_agent import analyze_skill_gaps, SKILL_RESOURCE_GUIDE

class SkillGapDashboardView(APIView):
    """Returns aggregated skill gaps across all active target market jobs."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        profile = profiles_col().find_one({"user_id": user_id}) or {}
        candidate_skills = [s.lower() for s in profile.get("skills", [])]

        all_jobs = list(jobs_col().find({}))
        if not all_jobs:
            return APIResponse.success(data={"gaps": [], "top_missing_skills": [], "total_jobs_analyzed": 0})

        # Count frequency of required skills across all jobs
        req_counts = Counter()
        for j in all_jobs:
            for s in j.get("required_skills", []):
                req_counts[s] += 1

        missing_frequency = []
        for s, count in req_counts.most_common():
            if s.lower() not in candidate_skills and not any(s.lower() in cs for cs in candidate_skills):
                guide = SKILL_RESOURCE_GUIDE.get(s, {
                    "importance": "High-demand market requirement.",
                    "learning_roadmap": f"Review standard patterns and documentation for {s}.",
                    "estimated_hours": 10,
                    "difficulty": "Medium"
                })
                missing_frequency.append({
                    "skill": s,
                    "job_count": count,
                    "market_demand_pct": round((count / len(all_jobs)) * 100, 1),
                    "criticality": "Critical" if count >= len(all_jobs) * 0.4 else "High" if count >= len(all_jobs) * 0.2 else "Medium",
                    "importance": guide["importance"],
                    "learning_roadmap": guide["learning_roadmap"],
                    "estimated_hours": guide["estimated_hours"],
                    "difficulty": guide["difficulty"]
                })

        return APIResponse.success(data={
            "total_jobs_analyzed": len(all_jobs),
            "candidate_skills_count": len(profile.get("skills", [])),
            "top_missing_skills": missing_frequency[:10],
            "total_missing_skills": len(missing_frequency),
        })

class JobSpecificSkillGapView(APIView):
    """Calculates skill gap for a specific job."""
    permission_classes = [IsAuthenticated]

    def get(self, request, job_id):
        user_id = request.user.id
        job = jobs_col().find_one({"_id": job_id}) or jobs_col().find_one({"id": job_id})
        if not job:
            return APIResponse.error("Job posting not found.", status_code=status.HTTP_404_NOT_FOUND)

        profile = profiles_col().find_one({"user_id": user_id}) or {}
        gaps = analyze_skill_gaps(
            candidate_skills=profile.get("skills", []),
            required_skills=job.get("required_skills", []),
            preferred_skills=job.get("preferred_skills", [])
        )
        return APIResponse.success(data=gaps)
