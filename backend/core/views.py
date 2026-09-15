from collections import Counter
from datetime import datetime, timezone
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from core.database import (
    jobs_col, applications_col, profiles_col, resumes_col, serialize_docs, serialize_doc
)
from core.responses import APIResponse
from agents.matching_agent import calculate_match_breakdown

class DashboardStatsView(APIView):
    """Provides high-level KPI metrics, application funnel data, and analytics for the executive dashboard."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        profile = profiles_col().find_one({"user_id": user_id}) or {}
        candidate_skills = [s.lower() for s in profile.get("skills", [])]

        # 1. Total Jobs
        all_jobs = list(jobs_col().find({}))
        total_jobs_count = len(all_jobs)

        # 2. Applications by status
        user_apps = list(applications_col().find({"user_id": user_id}))
        status_counts = Counter()
        for a in user_apps:
            status_counts[a.get("status", "Saved")] += 1

        # 3. Match Scores Distribution
        score_distribution = {"<60%": 0, "60-74%": 0, "75-84%": 0, "85-100%": 0}
        total_score_sum = 0
        scored_count = 0
        top_missing_skills = Counter()

        for j in all_jobs:
            m = calculate_match_breakdown(profile, j)
            s = m["overall_score"]
            total_score_sum += s
            scored_count += 1

            if s < 60: score_distribution["<60%"] += 1
            elif s < 75: score_distribution["60-74%"] += 1
            elif s < 85: score_distribution["75-84%"] += 1
            else: score_distribution["85-100%"] += 1

            for missing_s in m.get("missing_skills", []):
                top_missing_skills[missing_s] += 1

        avg_match = round(total_score_sum / scored_count, 1) if scored_count > 0 else 0.0

        # Format Top Missing Skills for charts
        missing_chart_data = [
            {"skill": skill, "count": count}
            for skill, count in top_missing_skills.most_common(5)
        ]

        # Format Application Funnel
        funnel_data = [
            {"stage": "Saved", "count": status_counts.get("Saved", 0)},
            {"stage": "Applied", "count": status_counts.get("Applied", 0)},
            {"stage": "Assessment", "count": status_counts.get("Assessment", 0)},
            {"stage": "Interview", "count": status_counts.get("Interview", 0)},
            {"stage": "Offer", "count": status_counts.get("Offer", 0)},
            {"stage": "Rejected", "count": status_counts.get("Rejected", 0)},
        ]

        # Format Match distribution for charts
        match_chart_data = [
            {"range": k, "count": v} for k, v in score_distribution.items()
        ]

        return APIResponse.success(data={
            "kpi": {
                "total_jobs_found": total_jobs_count,
                "saved_jobs": status_counts.get("Saved", 0),
                "applications_active": status_counts.get("Applied", 0) + status_counts.get("Assessment", 0) + status_counts.get("Interview", 0),
                "interviews_scheduled": status_counts.get("Interview", 0),
                "offers_received": status_counts.get("Offer", 0),
                "rejected_count": status_counts.get("Rejected", 0),
                "average_match_score": avg_match,
                "profile_skills_count": len(profile.get("skills", [])),
            },
            "charts": {
                "application_funnel": funnel_data,
                "match_distribution": match_chart_data,
                "top_missing_skills": missing_chart_data,
            }
        })


class DailyCareerBriefingView(APIView):
    """Generates an actionable daily career briefing grounded in live user data."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        profile = profiles_col().find_one({"user_id": user_id}) or {}
        all_jobs = list(jobs_col().find({}))
        user_apps = list(applications_col().find({"user_id": user_id}))

        # Calculate high match jobs
        high_match_jobs = []
        top_missing_skills = Counter()
        for j in all_jobs:
            m = calculate_match_breakdown(profile, j)
            if m["overall_score"] >= 85:
                clean_j = serialize_doc(j)
                clean_j["match_score"] = m["overall_score"]
                clean_j["recommendation_reason"] = m["why_match"]
                high_match_jobs.append(clean_j)
            for sk in m.get("missing_skills", []):
                top_missing_skills[sk] += 1

        high_match_jobs.sort(key=lambda x: x.get("match_score", 0), reverse=True)

        # Pending applications & follow-ups
        actionable_apps = []
        for app in user_apps:
            status = app.get("status", "Saved")
            if status in ["Applied", "Assessment", "Interview"]:
                actionable_apps.append({
                    "id": str(app.get("_id") or app.get("id")),
                    "job_id": str(app.get("job_id")),
                    "company": app.get("job", {}).get("company") if isinstance(app.get("job"), dict) else "Company",
                    "title": app.get("job", {}).get("title") if isinstance(app.get("job"), dict) else "Position",
                    "status": status,
                    "interview_date": app.get("interview_date"),
                    "next_action": app.get("next_action") or f"Follow up on {status} stage",
                })

        # Top critical missing skill
        primary_gap = top_missing_skills.most_common(1)[0][0] if top_missing_skills else "System Design"

        # Strongest domain / skill area
        skills = profile.get("skills", [])
        strongest_area = "Backend Systems & API Architecture" if any(s.lower() in ["python", "django", "fastapi"] for s in skills) else "Full-Stack Development"

        # Actionable recommendation
        if high_match_jobs:
            recommended_action = f"Review and apply to '{high_match_jobs[0]['title']}' at {high_match_jobs[0]['company']} ({high_match_jobs[0]['match_score']}% match)."
        elif actionable_apps:
            recommended_action = f"Follow up on your active application with {actionable_apps[0]['company']}."
        else:
            recommended_action = f"Add verified competencies in {primary_gap} to elevate your match scores across high-priority roles."

        return APIResponse.success(data={
            "briefing_date": datetime.now(timezone.utc).strftime("%B %d, %Y"),
            "high_match_count": len(high_match_jobs),
            "strongest_area": strongest_area,
            "primary_gap": primary_gap,
            "recommended_action": recommended_action,
            "top_opportunities": high_match_jobs[:3],
            "applications_attention": actionable_apps[:3],
        })


class CareerReadinessView(APIView):
    """Calculates multidimensional Career Readiness Index (0-100) from profile, resumes, and market fit."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        profile = profiles_col().find_one({"user_id": user_id}) or {}
        resumes = list(resumes_col().find({"user_id": user_id}))
        all_jobs = list(jobs_col().find({}))

        # 1. Profile Completeness (0-25)
        prof_score = 0
        if profile.get("full_name") and profile.get("title"): prof_score += 7
        if profile.get("bio") and len(profile.get("bio", "")) > 20: prof_score += 6
        if len(profile.get("experience", [])) > 0: prof_score += 6
        if len(profile.get("projects", [])) > 0: prof_score += 6
        prof_score = min(25, prof_score)

        # 2. Skills Depth & Taxonomy Coverage (0-25)
        candidate_skills = profile.get("skills", [])
        skills_score = min(25, int(len(candidate_skills) * 2.5))

        # 3. ATS Resume Health (0-25)
        highest_ats = 0
        for r in resumes:
            ats_val = r.get("ats_score", {}).get("overall_score", 0)
            if ats_val > highest_ats:
                highest_ats = ats_val
        ats_contrib = min(25, int(highest_ats * 0.25)) if resumes else 12

        # 4. Target Market Alignment (0-25)
        market_scores = []
        for j in all_jobs:
            m = calculate_match_breakdown(profile, j)
            market_scores.append(m["overall_score"])
        avg_market_match = (sum(market_scores) / len(market_scores)) if market_scores else 70
        alignment_score = min(25, int(avg_market_match * 0.25))

        total_readiness = int(prof_score + skills_score + ats_contrib + alignment_score)

        if total_readiness >= 85:
            verdict = "Exceptional Market Readiness"
            summary = "Your technical profile, ATS resume strength, and market alignment are highly competitive for target opportunities."
        elif total_readiness >= 70:
            verdict = "Strong Technical Profile"
            summary = "Well-rounded candidate profile with strong core skills. A few targeted ATS tweaks and addressing key skill gaps will push you to top-tier readiness."
        elif total_readiness >= 50:
            verdict = "Competitive Foundation"
            summary = "Good baseline skills. Uploading a tailored resume and adding project accomplishments will significantly boost your application response rate."
        else:
            verdict = "Developing Profile"
            summary = "Complete your career profile and upload a verified resume to unlock higher match scores."

        # Identifies top areas to improve
        improvements = []
        if len(candidate_skills) < 8:
            improvements.append("Expand verified technical skills in your candidate profile")
        if highest_ats < 75:
            improvements.append("Optimize resume keywords with ATS Optimizer")
        if not profile.get("projects"):
            improvements.append("Add 1-2 featured projects highlighting system architecture")
        if not improvements:
            improvements.append("Practice STAR behavioral responses for upcoming interviews")
            improvements.append("Explore learning roadmaps for AWS & System Design")

        return APIResponse.success(data={
            "readiness_score": total_readiness,
            "verdict": verdict,
            "summary": summary,
            "breakdown": {
                "profile_completeness": {"score": prof_score, "max": 25},
                "skills_depth": {"score": skills_score, "max": 25},
                "ats_health": {"score": ats_contrib, "max": 25, "raw_ats": highest_ats},
                "market_alignment": {"score": alignment_score, "max": 25, "avg_match": round(avg_market_match, 1)},
            },
            "improvements": improvements[:3],
            "strengths": [
                "Strong foundational proficiency in core backend stack",
                "Targeted alignment with active remote & hybrid roles",
                "Structured project & experience portfolio",
            ]
        })
