from typing import Dict, Any, List, Optional
from core.database import profiles_col, jobs_col, preferences_col
from rag.vector_store import search_resume_chunks, search_job_chunks, search_career_knowledge

class ContextRetriever:
    """Hybrid context retrieval engine combining structured candidate/job models with semantic vector search."""

    @staticmethod
    def get_candidate_context(user_id: str, query: Optional[str] = None, limit_chunks: int = 4) -> Dict[str, Any]:
        """Retrieves structured candidate profile + semantically relevant resume chunks (strictly isolated by user_id)."""
        profile = profiles_col().find_one({"user_id": str(user_id)}) or {}
        preferences = preferences_col().find_one({"user_id": str(user_id)}) or {}

        relevant_chunks = []
        if query:
            relevant_chunks = search_resume_chunks(user_id=str(user_id), query_text=query, limit=limit_chunks)

        return {
            "profile": profile,
            "preferences": preferences,
            "relevant_resume_chunks": relevant_chunks,
        }

    @staticmethod
    def get_job_context(job_id: str, query: Optional[str] = None) -> Dict[str, Any]:
        """Retrieves structured job posting + semantically relevant job requirement chunks."""
        job = jobs_col().find_one({"_id": str(job_id)}) or jobs_col().find_one({"id": str(job_id)}) or {}
        
        relevant_chunks = []
        if query and job:
            relevant_chunks = search_job_chunks(query_text=query, job_id=str(job.get("_id") or job_id), limit=4)

        return {
            "job": job,
            "relevant_job_chunks": relevant_chunks,
        }

    @staticmethod
    def build_agent_context(
        user_id: str,
        job_id: Optional[str] = None,
        query: Optional[str] = None,
        include_career_knowledge: bool = False
    ) -> Dict[str, Any]:
        """Builds unified multi-source grounded context for agent orchestration."""
        context = {
            "candidate": ContextRetriever.get_candidate_context(user_id=user_id, query=query),
        }
        if job_id:
            context["job"] = ContextRetriever.get_job_context(job_id=job_id, query=query)

        if include_career_knowledge and query:
            context["career_knowledge"] = search_career_knowledge(query_text=query, limit=3)

        return context
