import re
import uuid
import logging
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from jobs.connectors.base import BaseJobConnector
from resumes.parsers import sanitize_text

logger = logging.getLogger(__name__)

class URLJobConnector(BaseJobConnector):
    """Imports job postings from user-provided job posting URLs."""

    @property
    def source_name(self) -> str:
        return "url_import"

    def search_jobs(self, query: str, location: Optional[str] = None, limit: int = 20) -> List[Dict[str, Any]]:
        return []

    def fetch_job(self, url: str) -> Optional[Dict[str, Any]]:
        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            resp = requests.get(url, headers=headers, timeout=10)
            if resp.status_code != 200:
                logger.warning(f"Failed to fetch job URL {url}, status code: {resp.status_code}")
                return None

            soup = BeautifulSoup(resp.text, "html.parser")

            # Extract Title
            title = ""
            for tag in ["h1", "title", "meta[property='og:title']"]:
                found = soup.select_one(tag)
                if found:
                    title = found.get("content", "") if tag.startswith("meta") else found.get_text()
                    if title:
                        break
            if not title:
                title = "Job Opportunity"

            # Clean Title
            title = re.sub(r'(\s*[-|–]\s*(Careers|Jobs|Hiring|Workday|Greenhouse|Lever).*$)', '', title, flags=re.IGNORECASE).strip()

            # Extract Company
            company = ""
            comp_tag = soup.select_one("meta[property='og:site_name']") or soup.select_one(".company-name, .employer, [data-company]")
            if comp_tag:
                company = comp_tag.get("content", "") if comp_tag.name == "meta" else comp_tag.get_text()
            if not company:
                # Try domain name
                from urllib.parse import urlparse
                domain = urlparse(url).netloc.replace("www.", "").split(".")[0].capitalize()
                company = domain if domain else "Direct Employer"

            # Extract Body Text / Description
            # Remove scripts, styles, nav, footer
            for element in soup(["script", "style", "nav", "header", "footer", "aside"]):
                element.extract()

            body_text = soup.get_text(separator="\n")
            cleaned_text = sanitize_text(body_text)

            raw_data = {
                "title": title,
                "company": company.strip(),
                "description": cleaned_text[:3000],
                "application_url": url,
                "location": "Remote / On-site",
                "salary": "",
                "experience": "Not specified",
            }
            return self.normalize_job(raw_data)

        except Exception as e:
            logger.error(f"Error extracting job from URL {url}: {e}")
            return None

    def normalize_job(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        description = raw_data.get("description", "")
        
        # Extract skills heuristics
        known = [
            "Python", "Django", "FastAPI", "Flask", "React", "Node.js", "MongoDB", "PostgreSQL",
            "Redis", "Docker", "Kubernetes", "AWS", "GCP", "Git", "REST API", "GraphQL", "TypeScript",
            "JavaScript", "SQL", "Pandas", "PyTorch", "Tailwind CSS", "Microservices"
        ]
        detected_skills = []
        for s in known:
            pattern = r'(?i)(?:\b|(?<=[^a-zA-Z0-9]))' + re.escape(s) + r'(?:\b|(?=[^a-zA-Z0-9]))'
            if re.search(pattern, description) and s not in detected_skills:
                detected_skills.append(s)

        return {
            "title": raw_data.get("title", "Imported Role"),
            "company": raw_data.get("company", "Direct Employer"),
            "location": raw_data.get("location", "Remote"),
            "salary": raw_data.get("salary", ""),
            "experience": raw_data.get("experience", "1-3 years"),
            "employment_type": "Full-Time",
            "description": description,
            "required_skills": detected_skills[:8],
            "preferred_skills": detected_skills[8:12] if len(detected_skills) > 8 else [],
            "responsibilities": [],
            "qualifications": [],
            "technologies": detected_skills,
            "industry": "Technology",
            "source": self.source_name,
            "external_id": f"url-{uuid.uuid4().hex[:12]}",
            "application_url": raw_data.get("application_url", ""),
            "posted_date": datetime.now(timezone.utc).isoformat(),
        }
