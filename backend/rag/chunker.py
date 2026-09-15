from datetime import datetime, timezone
from typing import List, Dict, Any
from resumes.parsers import parse_resume_sections

def chunk_resume_document(resume_id: str, user_id: str, text: str) -> List[Dict[str, Any]]:
    """
    Chunks a resume into semantically meaningful section units:
    - Education
    - Skills
    - Experience
    - Projects
    - Certifications
    - Summary
    """
    sections = parse_resume_sections(text)
    chunks = []
    chunk_index = 0

    for sec_name, sec_text in sections.items():
        if not sec_text.strip():
            continue

        # If a section is large (e.g. detailed experience), split by paragraphs
        paragraphs = [p.strip() for p in sec_text.split("\n\n") if p.strip()]
        if not paragraphs:
            paragraphs = [sec_text]

        for p_idx, para in enumerate(paragraphs):
            chunk_doc = {
                "source_type": "resume",
                "source_id": str(resume_id),
                "resume_id": str(resume_id),
                "user_id": str(user_id),
                "chunk_index": chunk_index,
                "section": sec_name,
                "text": f"[{sec_name.upper()}] {para}",
                "word_count": len(para.split()),
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            chunks.append(chunk_doc)
            chunk_index += 1

    return chunks

def chunk_job_document(job_id: str, job_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Chunks a job posting into semantic blocks:
    - Overview / Role summary
    - Responsibilities
    - Required Skills
    - Preferred Skills
    - Qualifications
    - Company / Culture
    """
    chunks = []
    chunk_index = 0

    title = job_data.get("title", "Job Role")
    company = job_data.get("company", "Company")

    # Overview chunk
    overview_text = f"Job Title: {title} at {company}. Location: {job_data.get('location', 'Remote')}. Experience: {job_data.get('experience', 'Not specified')}."
    if job_data.get("description"):
        overview_text += f" Overview: {job_data['description'][:400]}"
    chunks.append({
        "source_type": "job",
        "source_id": str(job_id),
        "job_id": str(job_id),
        "chunk_index": chunk_index,
        "section": "overview",
        "text": overview_text,
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    chunk_index += 1

    # Responsibilities chunk
    responsibilities = job_data.get("responsibilities", [])
    if responsibilities:
        resp_text = f"Role Responsibilities for {title} at {company}:\n" + "\n".join(f"- {r}" for r in responsibilities)
        chunks.append({
            "source_type": "job",
            "source_id": str(job_id),
            "job_id": str(job_id),
            "chunk_index": chunk_index,
            "section": "responsibilities",
            "text": resp_text,
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
        chunk_index += 1

    # Required Skills chunk
    req_skills = job_data.get("required_skills", [])
    if req_skills:
        skills_text = f"Required Skills for {title} at {company}: " + ", ".join(req_skills)
        chunks.append({
            "source_type": "job",
            "source_id": str(job_id),
            "job_id": str(job_id),
            "chunk_index": chunk_index,
            "section": "required_skills",
            "text": skills_text,
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
        chunk_index += 1

    # Preferred Skills chunk
    pref_skills = job_data.get("preferred_skills", [])
    if pref_skills:
        pref_text = f"Preferred / Bonus Skills for {title} at {company}: " + ", ".join(pref_skills)
        chunks.append({
            "source_type": "job",
            "source_id": str(job_id),
            "job_id": str(job_id),
            "chunk_index": chunk_index,
            "section": "preferred_skills",
            "text": pref_text,
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
        chunk_index += 1

    return chunks
