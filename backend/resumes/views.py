import os
from pathlib import Path
from datetime import datetime, timezone
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from core.database import resumes_col, resume_chunks_col, profiles_col, serialize_doc, serialize_docs
from core.responses import APIResponse
from core.security import enforce_user_isolation
from core.storage import validate_and_save_resume_file
from resumes.serializers import ResumeUploadSerializer, ResumeUpdateStructuredSerializer
from resumes.parsers import extract_text_from_file, extract_candidate_entities, calculate_ats_score, parse_resume_sections
from rag.chunker import chunk_resume_document
from rag.vector_store import index_resume_chunks

class ResumeUploadView(APIView):
    """Uploads a resume file, extracts text, performs entity extraction & ATS scoring."""
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = ResumeUploadSerializer(data=request.data)
        if not serializer.is_valid():
            return APIResponse.error(
                message="File upload validation failed.",
                code="validation_error",
                details=serializer.errors
            )

        uploaded_file = serializer.validated_data["file"]
        user_id = request.user.id

        try:
            # 1. Validate & Save securely
            rel_path, orig_filename, file_size = validate_and_save_resume_file(uploaded_file, user_id)
            full_path = Path(settings.MEDIA_ROOT) / rel_path

            # 2. Extract Text
            raw_text = extract_text_from_file(str(full_path))

            # 3. Extract candidate entities
            entities = extract_candidate_entities(raw_text)

            # 4. Calculate ATS Score
            ats_analysis = calculate_ats_score(raw_text, entities)

            # 5. Create Resume Document in MongoDB
            resume_doc = {
                "user_id": user_id,
                "filename": orig_filename,
                "file_path": rel_path,
                "file_size": file_size,
                "parsed_text": raw_text,
                "extracted_data": {
                    "full_name": entities.get("full_name", ""),
                    "email": entities.get("email", ""),
                    "phone": entities.get("phone", ""),
                    "skills": entities.get("skills", []),
                    "education": [],
                    "experience": [],
                    "projects": [],
                    "certifications": [],
                },
                "ats_score": ats_analysis,
                "processing_status": "completed",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
            res = resumes_col().insert_one(resume_doc)
            resume_id = str(res.inserted_id)
            resume_doc["_id"] = res.inserted_id

            # 6. Chunk & Index for RAG Vector Search
            try:
                chunks = chunk_resume_document(resume_id=resume_id, user_id=user_id, text=raw_text)
                index_resume_chunks(chunks)
            except Exception as e:
                # Log RAG chunking notice without breaking upload
                pass

            # 7. Update candidate profile & search preferences with dynamically extracted entities
            profile_updates = {
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
            if entities.get("skills"):
                profile_updates["skills"] = entities["skills"]
            if entities.get("title"):
                profile_updates["title"] = entities["title"]
            if entities.get("years_of_experience"):
                profile_updates["years_of_experience"] = entities["years_of_experience"]
            if entities.get("full_name"):
                profile_updates["full_name"] = entities["full_name"]
            if entities.get("email"):
                profile_updates["email"] = entities["email"]
            if entities.get("phone"):
                profile_updates["phone"] = entities["phone"]

            profiles_col().update_one(
                {"user_id": user_id},
                {"$set": profile_updates},
                upsert=True
            )

            # Automatically update career preferences to align with uploaded domain
            if entities.get("title"):
                preferences_col().update_one(
                    {"user_id": user_id},
                    {
                        "$set": {
                            "preferred_roles": [entities["title"]],
                            "updated_at": datetime.now(timezone.utc).isoformat()
                        }
                    },
                    upsert=True
                )

            return APIResponse.success(
                data=serialize_doc(resume_doc),
                message="Resume uploaded, parsed, and indexed successfully.",
                status_code=status.HTTP_201_CREATED
            )

        except Exception as e:
            return APIResponse.error(
                message=f"Resume processing error: {str(e)}",
                code="processing_failed",
                status_code=status.HTTP_400_BAD_REQUEST
            )

class ResumeListView(APIView):
    """Lists all resumes uploaded by the authenticated user."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        resumes = resumes_col().find({"user_id": user_id}, sort=[("created_at", -1)])
        return APIResponse.success(data=serialize_docs(resumes))

class ResumeDetailView(APIView):
    """Retrieves, updates, or deletes a specific resume."""
    permission_classes = [IsAuthenticated]

    def get(self, request, resume_id):
        user_id = request.user.id
        resume = resumes_col().find_one({"_id": resume_id}) or resumes_col().find_one({"id": resume_id})
        if not resume:
            return APIResponse.error("Resume not found.", status_code=status.HTTP_404_NOT_FOUND)

        enforce_user_isolation(request.user, resume["user_id"])
        return APIResponse.success(data=serialize_doc(resume))

    def patch(self, request, resume_id):
        user_id = request.user.id
        resume = resumes_col().find_one({"_id": resume_id}) or resumes_col().find_one({"id": resume_id})
        if not resume:
            return APIResponse.error("Resume not found.", status_code=status.HTTP_404_NOT_FOUND)

        enforce_user_isolation(request.user, resume["user_id"])

        serializer = ResumeUpdateStructuredSerializer(data=request.data, partial=True)
        if not serializer.is_valid():
            return APIResponse.error(
                message="Validation failed.",
                details=serializer.errors
            )

        extracted_data = resume.get("extracted_data", {})
        extracted_data.update(serializer.validated_data)

        resumes_col().update_one(
            {"_id": resume["_id"]},
            {
                "$set": {
                    "extracted_data": extracted_data,
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            }
        )
        updated = resumes_col().find_one({"_id": resume["_id"]})
        return APIResponse.success(data=serialize_doc(updated), message="Resume updated successfully.")

    def delete(self, request, resume_id):
        user_id = request.user.id
        resume = resumes_col().find_one({"_id": resume_id}) or resumes_col().find_one({"id": resume_id})
        if not resume:
            return APIResponse.error("Resume not found.", status_code=status.HTTP_404_NOT_FOUND)

        enforce_user_isolation(request.user, resume["user_id"])

        # Delete chunks from RAG collection
        resume_chunks_col().delete_many({"resume_id": str(resume["_id"]), "user_id": user_id})

        # Delete resume document
        resumes_col().delete_one({"_id": resume["_id"]})

        # Attempt to delete file from disk
        try:
            full_path = Path(settings.MEDIA_ROOT) / resume.get("file_path", "")
            if full_path.exists():
                os.remove(full_path)
        except Exception:
            pass

        return APIResponse.success(message="Resume and associated vector indices deleted successfully.")

class ResumeSyncToProfileView(APIView):
    """Syncs verified resume data to candidate profile."""
    permission_classes = [IsAuthenticated]

    def post(self, request, resume_id):
        user_id = request.user.id
        resume = resumes_col().find_one({"_id": resume_id}) or resumes_col().find_one({"id": resume_id})
        if not resume:
            return APIResponse.error("Resume not found.", status_code=status.HTTP_404_NOT_FOUND)

        enforce_user_isolation(request.user, resume["user_id"])

        data = resume.get("extracted_data", {})
        profile_update = {
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        if data.get("full_name"): profile_update["full_name"] = data["full_name"]
        if data.get("email"): profile_update["email"] = data["email"]
        if data.get("phone"): profile_update["phone"] = data["phone"]
        if data.get("skills"): profile_update["skills"] = data["skills"]
        if data.get("title"): profile_update["title"] = data["title"]
        if data.get("years_of_experience"): profile_update["years_of_experience"] = data["years_of_experience"]
        if data.get("education"): profile_update["education"] = data["education"]
        if data.get("experience"): profile_update["experience"] = data["experience"]
        if data.get("projects"): profile_update["projects"] = data["projects"]
        if data.get("certifications"): profile_update["certifications"] = data["certifications"]

        profiles_col().update_one(
            {"user_id": user_id},
            {"$set": profile_update},
            upsert=True
        )

        if data.get("title"):
            preferences_col().update_one(
                {"user_id": user_id},
                {
                    "$set": {
                        "preferred_roles": [data["title"]],
                        "updated_at": datetime.now(timezone.utc).isoformat()
                    }
                },
                upsert=True
            )

        updated_profile = profiles_col().find_one({"user_id": user_id})
        return APIResponse.success(
            data=serialize_doc(updated_profile),
            message="Profile successfully updated from resume."
        )


class ResumeJobFitAnalysisView(APIView):
    """Evaluates all uploaded resume versions against a specific target job."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        job_id = request.query_params.get("job_id")
        if not job_id:
            return APIResponse.error("job_id parameter is required.")

        from core.database import jobs_col
        job = jobs_col().find_one({"_id": job_id}) or jobs_col().find_one({"id": job_id})
        if not job:
            return APIResponse.error("Job not found.", status_code=status.HTTP_404_NOT_FOUND)

        required_skills = [s.lower() for s in job.get("required_skills", [])]
        resumes = list(resumes_col().find({"user_id": user_id}))

        if not resumes:
            return APIResponse.success(data={"fit_versions": [], "recommended_resume_id": None})

        fit_versions = []
        for r in resumes:
            extracted_skills = [s.lower() for s in r.get("extracted_data", {}).get("skills", [])]
            parsed_text = (r.get("parsed_text") or "").lower()

            matched_skills = [s for s in job.get("required_skills", []) if s.lower() in extracted_skills or s.lower() in parsed_text]
            missing_skills = [s for s in job.get("required_skills", []) if s.lower() not in extracted_skills and s.lower() not in parsed_text]

            skill_match_pct = (len(matched_skills) / len(required_skills) * 100) if required_skills else 80
            ats_overall = r.get("ats_score", {}).get("overall_score", 75)
            fit_score = int(round(0.7 * skill_match_pct + 0.3 * ats_overall))

            fit_versions.append({
                "resume_id": str(r.get("_id")),
                "filename": r.get("filename"),
                "fit_score": fit_score,
                "ats_score": ats_overall,
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
                "created_at": r.get("created_at"),
            })

        fit_versions.sort(key=lambda x: x["fit_score"], reverse=True)
        recommended_id = fit_versions[0]["resume_id"] if fit_versions else None

        return APIResponse.success(data={
            "job_title": job.get("title"),
            "company": job.get("company"),
            "recommended_resume_id": recommended_id,
            "fit_versions": fit_versions
        })

