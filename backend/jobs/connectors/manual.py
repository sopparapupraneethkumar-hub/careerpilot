import re
import uuid
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from jobs.connectors.base import BaseJobConnector
from resumes.parsers import sanitize_text

class ManualJobConnector(BaseJobConnector):
    """Handles manually entered or pasted job descriptions."""

    @property
    def source_name(self) -> str:
        return "manual_input"

    def search_jobs(self, query: str, location: Optional[str] = None, limit: int = 20) -> List[Dict[str, Any]]:
        return []

    def fetch_job(self, external_id: str) -> Optional[Dict[str, Any]]:
        return None

    def normalize_job(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Normalizes user-submitted job input."""
        title = raw_data.get("title", "Imported Job Opportunity").strip()
        company = raw_data.get("company", "Direct Employer").strip()
        description = sanitize_text(raw_data.get("description", ""))
        location = raw_data.get("location", "Remote").strip()
        salary = raw_data.get("salary", "")
        experience = raw_data.get("experience", "Not specified")
        employment_type = raw_data.get("employment_type", "Full-Time")

        # Heuristic skill extraction if not explicitly provided
        skills = raw_data.get("required_skills", [])
        if not skills:
            skills = self._extract_skills_from_text(description)

        return {
            "title": title,
            "company": company,
            "location": location,
            "salary": salary,
            "experience": experience,
            "employment_type": employment_type,
            "description": description,
            "required_skills": skills,
            "preferred_skills": raw_data.get("preferred_skills", []),
            "responsibilities": raw_data.get("responsibilities", []),
            "qualifications": raw_data.get("qualifications", []),
            "technologies": skills,
            "industry": raw_data.get("industry", "Technology"),
            "source": self.source_name,
            "external_id": f"manual-{uuid.uuid4().hex[:12]}",
            "application_url": raw_data.get("application_url", ""),
            "posted_date": datetime.now(timezone.utc).isoformat(),
        }

    def _extract_skills_from_text(self, text: str) -> List[str]:
        known = [
            "Python", "Django", "FastAPI", "Flask", "React", "Node.js", "MongoDB", "PostgreSQL",
            "Redis", "Docker", "Kubernetes", "AWS", "GCP", "Git", "REST API", "GraphQL", "PyTorch",
            "TypeScript", "JavaScript", "SQL", "Microservices", "CI/CD", "Tailwind CSS"
        ]
        found = []
        for s in known:
            pattern = r'(?i)(?:\b|(?<=[^a-zA-Z0-9]))' + re.escape(s) + r'(?:\b|(?=[^a-zA-Z0-9]))'
            if re.search(pattern, text) and s not in found:
                found.append(s)
        return found
