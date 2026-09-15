from datetime import datetime, timezone
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import status
from core.database import jobs_col, applications_col, profiles_col, serialize_doc, serialize_docs
from core.responses import APIResponse
from jobs.serializers import (
    JobSerializer, JobSearchQuerySerializer, JobManualImportSerializer, JobUrlImportSerializer
)
from jobs.connectors.manual import ManualJobConnector
from jobs.connectors.url_fetcher import URLJobConnector
from jobs.connectors.seed_connector import SeedMarketConnector
from jobs.deduplication import generate_job_fingerprint
from rag.chunker import chunk_job_document
from rag.vector_store import index_job_chunks
from agents.matching_agent import calculate_match_breakdown

class JobListView(APIView):
    """Lists and filters jobs with match scores for the current user."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        serializer = JobSearchQuerySerializer(data=request.query_params)
        if not serializer.is_valid():
            return APIResponse.error("Invalid search parameters.", details=serializer.errors)

        params = serializer.validated_data
        query_filter = {}

        # Text search
        q = params.get("q", "").strip()
        if q:
            query_filter["$or"] = [
                {"title": {"$regex": q, "$options": "i"}},
                {"company": {"$regex": q, "$options": "i"}},
                {"required_skills": {"$in": [q]}},
                {"description": {"$regex": q, "$options": "i"}},
            ]

        # Location filter
        location = params.get("location", "").strip()
        if location:
            query_filter["location"] = {"$regex": location, "$options": "i"}

        # Source filter
        source = params.get("source", "").strip()
        if source:
            query_filter["source"] = source

        # Fetch candidate profile for personalized match scores
        candidate_profile = profiles_col().find_one({"user_id": user_id}) or {}
        candidate_skills = candidate_profile.get("skills", [])

        # Fetch user saved/applied jobs
        user_apps = applications_col().find({"user_id": user_id})
        apps_map = {str(app.get("job_id")): app.get("status") for app in user_apps}

        all_jobs = jobs_col().find(query_filter, sort=[("posted_date", -1)])
        
        # If no jobs in DB yet, auto-ingest from SeedMarketConnector
        if not all_jobs:
            seed_connector = SeedMarketConnector()
            seed_jobs = seed_connector.search_jobs("")
            for sj in seed_jobs:
                sj["fingerprint"] = generate_job_fingerprint(sj)
                res = jobs_col().insert_one(sj)
                sj["_id"] = res.inserted_id
                # Index chunks
                try:
                    chunks = chunk_job_document(str(res.inserted_id), sj)
                    index_job_chunks(chunks)
                except Exception:
                    pass
            all_jobs = jobs_col().find(query_filter, sort=[("posted_date", -1)])

        enriched_jobs = []
        seen_job_keys = set()
        for job in all_jobs:
            c_name = (job.get("company") or "").strip().lower()
            t_name = (job.get("title") or "").strip().lower()
            job_key = (c_name, t_name)
            if job_key in seen_job_keys:
                continue
            seen_job_keys.add(job_key)

            j_clean = serialize_doc(job)
            j_id = str(j_clean.get("id"))

            # Calculate match score
            match_res = calculate_match_breakdown(candidate_profile, job)
            j_clean["match_score"] = match_res["overall_score"]
            j_clean["match_breakdown"] = match_res
            j_clean["application_status"] = apps_map.get(j_id)
            j_clean["is_saved"] = apps_map.get(j_id) == "Saved" or j_id in apps_map

            min_score = params.get("min_match_score", 0.0)
            if j_clean["match_score"] >= min_score:
                enriched_jobs.append(j_clean)

        # Sorting
        sort_by = params.get("sort", "match_score")
        if sort_by == "match_score":
            enriched_jobs.sort(key=lambda x: x.get("match_score", 0), reverse=True)
        elif sort_by == "latest":
            enriched_jobs.sort(key=lambda x: x.get("posted_date", ""), reverse=True)

        # Pagination
        page = params.get("page", 1)
        page_size = params.get("page_size", 12)
        total = len(enriched_jobs)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_data = enriched_jobs[start_idx:end_idx]

        return APIResponse.paginated(
            data=paginated_data,
            total=total,
            page=page,
            page_size=page_size
        )

class JobDetailView(APIView):
    """Fetches full job posting with deep AI matching analysis."""
    permission_classes = [IsAuthenticated]

    def get(self, request, job_id):
        user_id = request.user.id
        job = jobs_col().find_one({"_id": job_id}) or jobs_col().find_one({"id": job_id}) or jobs_col().find_one({"external_id": job_id})
        if not job:
            return APIResponse.error("Job posting not found.", status_code=status.HTTP_404_NOT_FOUND)

        j_clean = serialize_doc(job)
        j_id = str(j_clean.get("id"))

        # Candidate profile match
        candidate_profile = profiles_col().find_one({"user_id": user_id}) or {}
        match_analysis = calculate_match_breakdown(candidate_profile, job)
        j_clean["match_score"] = match_analysis["overall_score"]
        j_clean["match_analysis"] = match_analysis

        # Application state
        app = applications_col().find_one({"user_id": user_id, "job_id": j_id})
        j_clean["application_status"] = app.get("status") if app else None
        j_clean["is_saved"] = app is not None and app.get("status") == "Saved"

        return APIResponse.success(data=j_clean)

class JobSearchView(APIView):
    """Executes live job search across configured connectors (Seed, Manual, etc.)."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        query = request.data.get("query", "")
        location = request.data.get("location", "")
        
        connector = SeedMarketConnector()
        results = connector.search_jobs(query=query, location=location)

        ingested = []
        for raw_j in results:
            fp = generate_job_fingerprint(raw_j)
            raw_j["fingerprint"] = fp
            existing = jobs_col().find_one({"fingerprint": fp})
            if not existing:
                res = jobs_col().insert_one(raw_j)
                raw_j["_id"] = res.inserted_id
                # Chunk & index
                try:
                    chunks = chunk_job_document(str(res.inserted_id), raw_j)
                    index_job_chunks(chunks)
                except Exception:
                    pass
                ingested.append(serialize_doc(raw_j))
            else:
                ingested.append(serialize_doc(existing))

        return APIResponse.success(
            data=ingested,
            message=f"Retrieved and normalized {len(ingested)} job opportunities."
        )

class JobManualImportView(APIView):
    """Imports a manually pasted job description."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = JobManualImportSerializer(data=request.data)
        if not serializer.is_valid():
            return APIResponse.error("Validation failed.", details=serializer.errors)

        connector = ManualJobConnector()
        normalized = connector.normalize_job(serializer.validated_data)
        fp = generate_job_fingerprint(normalized)
        normalized["fingerprint"] = fp
        normalized["imported_by_user"] = request.user.id

        existing = jobs_col().find_one({"fingerprint": fp})
        if existing:
            return APIResponse.success(
                data=serialize_doc(existing),
                message="Job is already present in the catalog."
            )

        res = jobs_col().insert_one(normalized)
        normalized["_id"] = res.inserted_id
        job_id = str(res.inserted_id)

        # Index for RAG
        try:
            chunks = chunk_job_document(job_id, normalized)
            index_job_chunks(chunks)
        except Exception:
            pass

        return APIResponse.success(
            data=serialize_doc(normalized),
            message="Job description imported and analyzed successfully.",
            status_code=status.HTTP_201_CREATED
        )

class JobUrlImportView(APIView):
    """Imports job details from a URL."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = JobUrlImportSerializer(data=request.data)
        if not serializer.is_valid():
            return APIResponse.error("Invalid URL payload.", details=serializer.errors)

        url = serializer.validated_data["url"]
        connector = URLJobConnector()
        job_data = connector.fetch_job(url)

        if not job_data:
            return APIResponse.error(
                message="Could not automatically extract job details from the provided URL. Please paste the job description manually.",
                code="extraction_failed",
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        fp = generate_job_fingerprint(job_data)
        job_data["fingerprint"] = fp
        job_data["imported_by_user"] = request.user.id

        existing = jobs_col().find_one({"fingerprint": fp})
        if existing:
            return APIResponse.success(
                data=serialize_doc(existing),
                message="Job from this URL is already available in the catalog."
            )

        res = jobs_col().insert_one(job_data)
        job_data["_id"] = res.inserted_id
        job_id = str(res.inserted_id)

        try:
            chunks = chunk_job_document(job_id, job_data)
            index_job_chunks(chunks)
        except Exception:
            pass

        return APIResponse.success(
            data=serialize_doc(job_data),
            message="Job imported from URL successfully.",
            status_code=status.HTTP_201_CREATED
        )

class SaveJobView(APIView):
    """Bookmarks or un-bookmarks a job for the user."""
    permission_classes = [IsAuthenticated]

    def post(self, request, job_id):
        user_id = request.user.id
        job = jobs_col().find_one({"_id": job_id}) or jobs_col().find_one({"id": job_id})
        if not job:
            return APIResponse.error("Job not found.", status_code=status.HTTP_404_NOT_FOUND)

        clean_j_id = str(job.get("_id") or job_id)
        existing = applications_col().find_one({"user_id": user_id, "job_id": clean_j_id})
        if existing:
            applications_col().update_one(
                {"_id": existing["_id"]},
                {"$set": {"status": "Saved", "updated_at": datetime.now(timezone.utc).isoformat()}}
            )
        else:
            applications_col().insert_one({
                "user_id": user_id,
                "job_id": clean_j_id,
                "status": "Saved",
                "applied_date": None,
                "notes": "",
                "interview_date": None,
                "next_action": "Review application requirements",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })

        return APIResponse.success(message="Job saved to your bookmarks.")

    def delete(self, request, job_id):
        user_id = request.user.id
        job = jobs_col().find_one({"_id": job_id}) or jobs_col().find_one({"id": job_id})
        clean_j_id = str(job.get("_id") if job else job_id)

        applications_col().delete_one({"user_id": user_id, "job_id": clean_j_id, "status": "Saved"})
        return APIResponse.success(message="Job removed from saved bookmarks.")


class JobComparisonView(APIView):
    """Compares 2 to 4 jobs side-by-side with match score decomposition, skill overlap, and AI recommendation."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.id
        job_ids = request.data.get("job_ids", [])
        if not isinstance(job_ids, list) or len(job_ids) < 2:
            return APIResponse.error("Please provide at least 2 job IDs to compare (maximum 4).")

        job_ids = job_ids[:4]
        profile = profiles_col().find_one({"user_id": user_id}) or {}
        candidate_skills = set(s.lower() for s in profile.get("skills", []))

        compared_jobs = []
        all_unique_skills = set()

        for j_id in job_ids:
            job = jobs_col().find_one({"_id": j_id}) or jobs_col().find_one({"id": j_id}) or jobs_col().find_one({"external_id": j_id})
            if not job:
                continue
            clean_j = serialize_doc(job)
            match_res = calculate_match_breakdown(profile, job)
            clean_j["match_score"] = match_res["overall_score"]
            clean_j["match_breakdown"] = match_res
            clean_j["matched_skills"] = match_res["matched_skills"]
            clean_j["missing_skills"] = match_res["missing_skills"]
            compared_jobs.append(clean_j)

            for sk in clean_j.get("required_skills", []):
                all_unique_skills.add(sk)

        if len(compared_jobs) < 2:
            return APIResponse.error("Could not find enough valid jobs to perform comparison.")

        # Sort jobs by match score
        compared_jobs.sort(key=lambda x: x.get("match_score", 0), reverse=True)

        # Build skill comparison matrix
        skill_matrix = []
        for sk in sorted(list(all_unique_skills)):
            is_candidate_has = sk.lower() in candidate_skills
            job_requirements = {}
            for j in compared_jobs:
                j_reqs = [r.lower() for r in j.get("required_skills", [])]
                job_requirements[j["id"]] = sk.lower() in j_reqs

            skill_matrix.append({
                "skill": sk,
                "candidate_has": is_candidate_has,
                "jobs": job_requirements
            })

        # Generate comparative AI recommendation
        best_job = compared_jobs[0]
        second_job = compared_jobs[1] if len(compared_jobs) > 1 else None

        if best_job["match_score"] >= 85:
            recommendation_verdict = f"{best_job['title']} at {best_job['company']} is your strongest strategic opportunity with a {best_job['match_score']}% compatibility score."
        else:
            recommendation_verdict = f"{best_job['title']} at {best_job['company']} is currently your top match ({best_job['match_score']}%), but requires addressing key gaps before applying."

        analysis_points = [
            f"**Highest Match:** {best_job['company']} ({best_job['match_score']}%) aligns closely with your verified skills ({len(best_job['matched_skills'])} matched competencies).",
        ]
        if second_job:
            analysis_points.append(f"**Alternative Option:** {second_job['company']} ({second_job['match_score']}%) provides strong experience alignment, but requires additional preparation in {', '.join(second_job['missing_skills'][:2]) if second_job['missing_skills'] else 'domain specifics'}.")

        return APIResponse.success(data={
            "jobs": compared_jobs,
            "skill_matrix": skill_matrix,
            "summary": {
                "top_recommended_job_id": best_job["id"],
                "recommendation_verdict": recommendation_verdict,
                "analysis_points": analysis_points,
            }
        })

