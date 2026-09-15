from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from core.database import (
    jobs_col, profiles_col, preferences_col, applications_col, serialize_doc, serialize_docs
)
from core.responses import APIResponse
from agents.matching_agent import calculate_match_breakdown
from agents.recommendation_agent import generate_personalized_recommendations

class RecommendationListView(APIView):
    """Returns ranked personalized job recommendations for the user."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        profile = profiles_col().find_one({"user_id": user_id}) or {}
        preferences = preferences_col().find_one({"user_id": user_id}) or {}

        # Fetch all available jobs
        all_jobs = list(jobs_col().find({}))
        recs = generate_personalized_recommendations(
            candidate_profile=profile,
            preferences=preferences,
            jobs=all_jobs,
            limit=20
        )

        # Attach application / saved status
        apps = applications_col().find({"user_id": user_id})
        apps_map = {str(a.get("job_id")): a.get("status") for a in apps}

        for r in recs:
            j_clean = serialize_doc(r["job"])
            j_id = str(j_clean.get("id"))
            r["job"] = j_clean
            r["is_saved"] = apps_map.get(j_id) == "Saved" or j_id in apps_map
            r["application_status"] = apps_map.get(j_id)

        return APIResponse.success(data=recs)

class JobMatchScoreView(APIView):
    """Calculates and explains match score for a specific job."""
    permission_classes = [IsAuthenticated]

    def get(self, request, job_id):
        user_id = request.user.id
        job = jobs_col().find_one({"_id": job_id}) or jobs_col().find_one({"id": job_id}) or jobs_col().find_one({"external_id": job_id})
        if not job:
            return APIResponse.error("Job posting not found.", status_code=status.HTTP_404_NOT_FOUND)

        profile = profiles_col().find_one({"user_id": user_id}) or {}
        analysis = calculate_match_breakdown(profile, job)
        return APIResponse.success(data=analysis)
