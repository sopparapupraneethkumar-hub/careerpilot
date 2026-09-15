from datetime import datetime, timezone
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from core.database import (
    applications_col, application_history_col, jobs_col, serialize_doc, serialize_docs
)
from core.responses import APIResponse
from core.security import enforce_user_isolation
from applications.serializers import (
    ApplicationSerializer, ApplicationCreateSerializer, ApplicationUpdateSerializer
)

class ApplicationListCreateView(APIView):
    """Lists all user applications (Kanban & Table view) and tracks new applications."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        apps = applications_col().find({"user_id": user_id}, sort=[("updated_at", -1)])
        
        enriched = []
        for a in apps:
            a_clean = serialize_doc(a)
            j_id = a_clean.get("job_id")
            job_doc = jobs_col().find_one({"_id": j_id}) or jobs_col().find_one({"id": j_id})
            a_clean["job"] = serialize_doc(job_doc) if job_doc else {"title": "Unknown Position", "company": "Direct"}
            enriched.append(a_clean)

        return APIResponse.success(data=enriched)

    def post(self, request):
        user_id = request.user.id
        serializer = ApplicationCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return APIResponse.error("Validation failed.", details=serializer.errors)

        data = serializer.validated_data
        job_id = data["job_id"]

        job = jobs_col().find_one({"_id": job_id}) or jobs_col().find_one({"id": job_id})
        if not job:
            return APIResponse.error("Job posting not found.", status_code=status.HTTP_404_NOT_FOUND)

        now_iso = datetime.now(timezone.utc).isoformat()
        clean_j_id = str(job.get("_id") or job_id)

        # Check if exists
        existing = applications_col().find_one({"user_id": user_id, "job_id": clean_j_id})
        if existing:
            # Update status
            applications_col().update_one(
                {"_id": existing["_id"]},
                {
                    "$set": {
                        "status": data["status"],
                        "notes": data.get("notes", existing.get("notes", "")),
                        "applied_date": data.get("applied_date", now_iso if data["status"] == "Applied" else existing.get("applied_date")),
                        "next_action": data.get("next_action", existing.get("next_action", "")),
                        "updated_at": now_iso
                    }
                }
            )
            # Log history
            application_history_col().insert_one({
                "application_id": str(existing["_id"]),
                "user_id": user_id,
                "previous_status": existing.get("status"),
                "new_status": data["status"],
                "timestamp": now_iso
            })
            updated = applications_col().find_one({"_id": existing["_id"]})
            updated_clean = serialize_doc(updated)
            updated_clean["job"] = serialize_doc(job)
            return APIResponse.success(data=updated_clean, message="Application status updated.")

        app_doc = {
            "user_id": user_id,
            "job_id": clean_j_id,
            "status": data["status"],
            "applied_date": data.get("applied_date") or (now_iso if data["status"] == "Applied" else None),
            "notes": data.get("notes", ""),
            "interview_date": None,
            "next_action": data.get("next_action", "Follow up on status"),
            "created_at": now_iso,
            "updated_at": now_iso,
        }
        res = applications_col().insert_one(app_doc)
        app_id = str(res.inserted_id)
        app_doc["_id"] = res.inserted_id

        # Log history
        application_history_col().insert_one({
            "application_id": app_id,
            "user_id": user_id,
            "previous_status": None,
            "new_status": data["status"],
            "timestamp": now_iso
        })

        app_clean = serialize_doc(app_doc)
        app_clean["job"] = serialize_doc(job)
        return APIResponse.success(data=app_clean, message="Application created successfully.", status_code=status.HTTP_201_CREATED)

class ApplicationDetailView(APIView):
    """Retrieves, updates status, or deletes an application."""
    permission_classes = [IsAuthenticated]

    def get(self, request, application_id):
        user_id = request.user.id
        app = applications_col().find_one({"_id": application_id}) or applications_col().find_one({"id": application_id})
        if not app:
            return APIResponse.error("Application record not found.", status_code=status.HTTP_404_NOT_FOUND)

        enforce_user_isolation(request.user, app["user_id"])

        app_clean = serialize_doc(app)
        j_id = app_clean.get("job_id")
        job = jobs_col().find_one({"_id": j_id}) or jobs_col().find_one({"id": j_id})
        app_clean["job"] = serialize_doc(job) if job else None

        # Fetch status history
        history = application_history_col().find({"application_id": str(app["_id"])}, sort=[("timestamp", -1)])
        app_clean["status_history"] = serialize_docs(history)

        return APIResponse.success(data=app_clean)

    def patch(self, request, application_id):
        user_id = request.user.id
        app = applications_col().find_one({"_id": application_id}) or applications_col().find_one({"id": application_id})
        if not app:
            return APIResponse.error("Application record not found.", status_code=status.HTTP_404_NOT_FOUND)

        enforce_user_isolation(request.user, app["user_id"])

        serializer = ApplicationUpdateSerializer(data=request.data, partial=True)
        if not serializer.is_valid():
            return APIResponse.error("Validation failed.", details=serializer.errors)

        update_data = serializer.validated_data
        now_iso = datetime.now(timezone.utc).isoformat()
        update_data["updated_at"] = now_iso

        old_status = app.get("status")
        new_status = update_data.get("status")

        if new_status and new_status != old_status:
            if new_status == "Applied" and not update_data.get("applied_date"):
                update_data["applied_date"] = now_iso
            application_history_col().insert_one({
                "application_id": str(app["_id"]),
                "user_id": user_id,
                "previous_status": old_status,
                "new_status": new_status,
                "timestamp": now_iso
            })

        applications_col().update_one({"_id": app["_id"]}, {"$set": update_data})
        updated = applications_col().find_one({"_id": app["_id"]})
        updated_clean = serialize_doc(updated)
        
        j_id = updated_clean.get("job_id")
        job = jobs_col().find_one({"_id": j_id}) or jobs_col().find_one({"id": j_id})
        updated_clean["job"] = serialize_doc(job) if job else None

        return APIResponse.success(data=updated_clean, message="Application updated successfully.")

    def delete(self, request, application_id):
        user_id = request.user.id
        app = applications_col().find_one({"_id": application_id}) or applications_col().find_one({"id": application_id})
        if not app:
            return APIResponse.error("Application record not found.", status_code=status.HTTP_404_NOT_FOUND)

        enforce_user_isolation(request.user, app["user_id"])

        applications_col().delete_one({"_id": app["_id"]})
        application_history_col().delete_many({"application_id": str(app["_id"])})

        return APIResponse.success(message="Application deleted successfully.")
