from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from core.database import jobs_col, interview_preparation_col, serialize_doc
from core.responses import APIResponse
from agents.interview_prep_agent import generate_interview_preparation

class InterviewPreparationView(APIView):
    """Retrieves or generates role-specific interview preparation kits."""
    permission_classes = [IsAuthenticated]

    def get(self, request, job_id):
        user_id = request.user.id
        job = jobs_col().find_one({"_id": job_id}) or jobs_col().find_one({"id": job_id}) or jobs_col().find_one({"external_id": job_id})
        if not job:
            return APIResponse.error("Job posting not found.", status_code=status.HTTP_404_NOT_FOUND)

        prep_data = generate_interview_preparation(user_id=user_id, job_id=str(job.get("_id") or job_id))
        prep_data["job"] = serialize_doc(job)
        return APIResponse.success(data=prep_data)


class InterviewPracticeProgressView(APIView):
    """Tracks candidate practice progress (practiced / needs review) across interview questions."""
    permission_classes = [IsAuthenticated]

    def post(self, request, job_id):
        user_id = request.user.id
        practiced_indexes = request.data.get("practiced_indexes", [])
        total_questions = request.data.get("total_questions", 10)

        readiness_pct = min(100, int((len(practiced_indexes) / max(1, total_questions)) * 100))

        interview_prep_col().update_one(
            {"user_id": user_id, "job_id": job_id},
            {
                "$set": {
                    "practiced_indexes": practiced_indexes,
                    "readiness_percentage": readiness_pct,
                }
            },
            upsert=True
        )

        return APIResponse.success(data={
            "job_id": job_id,
            "practiced_count": len(practiced_indexes),
            "total_questions": total_questions,
            "readiness_percentage": readiness_pct
        })
