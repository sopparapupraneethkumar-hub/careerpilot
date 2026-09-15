import hashlib
import re
from typing import Dict, Any

def generate_job_fingerprint(job_data: Dict[str, Any]) -> str:
    """
    Generates a normalized MD5 fingerprint hash based on title, company, and location.
    Used for robust deduplication across varied sources.
    """
    def clean_str(s: str) -> str:
        s = (s or "").lower()
        s = re.sub(r'[^a-z0-9]', '', s)
        return s

    title_clean = clean_str(job_data.get("title", ""))
    company_clean = clean_str(job_data.get("company", ""))
    location_clean = clean_str(job_data.get("location", ""))

    payload = f"{title_clean}|{company_clean}|{location_clean}"
    return hashlib.md5(payload.encode('utf-8')).hexdigest()
