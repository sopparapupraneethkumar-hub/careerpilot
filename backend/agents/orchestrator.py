import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from core.database import profiles_col, preferences_col, jobs_col, agent_executions_col
from agents.matching_agent import calculate_match_breakdown
from agents.skill_gap_agent import analyze_skill_gaps
from agents.recommendation_agent import generate_personalized_recommendations
from jobs.connectors.seed_connector import SeedMarketConnector

logger = logging.getLogger(__name__)

class WorkflowOrchestrator:
    """
    Controlled graph orchestrator managing multi-agent workflows:
    - User Profile & Preferences Loader
    - Job Search & Ingestion Agent
    - Job Analysis Agent
    - RAG Resume Context Retrieval
    - Deterministic Matching Agent
    - Skill Gap Detection Agent
    - Recommendation Ranking Agent
    """

    @staticmethod
    def run_job_search_workflow(
        user_id: str,
        query: str = "",
        min_match_score: float = 0.0,
        limit: int = 10
    ) -> Dict[str, Any]:
        workflow_id = f"wf-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
        start_time = datetime.now(timezone.utc)
        execution_steps = []

        # Step 1: Load User Profile & Preferences
        execution_steps.append({"step": "LoadCandidateContext", "status": "started"})
        profile = profiles_col().find_one({"user_id": user_id}) or {}
        preferences = preferences_col().find_one({"user_id": user_id}) or {}
        execution_steps[-1]["status"] = "completed"

        # Step 2: Ingest / Retrieve Jobs
        execution_steps.append({"step": "JobSearchAgent", "status": "started"})
        all_jobs = list(jobs_col().find({}))
        if not all_jobs:
            seed = SeedMarketConnector()
            all_jobs = seed.search_jobs(query)
            for j in all_jobs:
                res = jobs_col().insert_one(j)
                j["_id"] = res.inserted_id
        execution_steps[-1]["status"] = "completed"
        execution_steps[-1]["jobs_evaluated"] = len(all_jobs)

        # Step 3: Run Matching Agent on candidate profile vs jobs
        execution_steps.append({"step": "MatchingAgent", "status": "started"})
        matched_jobs = []
        for job in all_jobs:
            analysis = calculate_match_breakdown(profile, job)
            if analysis["overall_score"] >= min_match_score:
                matched_jobs.append(job)
        execution_steps[-1]["status"] = "completed"
        execution_steps[-1]["matches_found"] = len(matched_jobs)

        # Step 4: Run Recommendation Agent
        execution_steps.append({"step": "RecommendationAgent", "status": "started"})
        ranked_recs = generate_personalized_recommendations(profile, preferences, matched_jobs, limit=limit)
        execution_steps[-1]["status"] = "completed"

        # Step 5: Run Skill Gap Agent across top opportunities
        execution_steps.append({"step": "SkillGapAgent", "status": "started"})
        top_req_skills = []
        for r in ranked_recs[:3]:
            top_req_skills.extend(r["job"].get("required_skills", []))
        aggregated_gaps = analyze_skill_gaps(profile.get("skills", []), list(set(top_req_skills)))
        execution_steps[-1]["status"] = "completed"

        end_time = datetime.now(timezone.utc)
        duration_ms = int((end_time - start_time).total_seconds() * 1000)

        # Log orchestration trace
        agent_executions_col().insert_one({
            "workflow_id": workflow_id,
            "user_id": user_id,
            "agent": "WorkflowOrchestrator",
            "task": "end_to_end_job_search",
            "status": "completed",
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "duration_ms": duration_ms,
            "steps": execution_steps,
        })

        return {
            "workflow_id": workflow_id,
            "duration_ms": duration_ms,
            "recommendations": ranked_recs,
            "skill_gaps": aggregated_gaps,
            "execution_steps": execution_steps,
        }
