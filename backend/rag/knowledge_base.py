import logging
from datetime import datetime, timezone
from typing import List, Dict, Any
from core.database import career_knowledge_col
from rag.embeddings import get_embedding_service

logger = logging.getLogger(__name__)

CAREER_KNOWLEDGE_DOCS = [
    {
        "category": "resume_ats",
        "title": "ATS Optimization & Action Verbs",
        "text": "Applicant Tracking Systems (ATS) scan for matching hard technical skills, job titles, and standard section headers like Experience, Education, and Skills. Bullet points should follow the Google X-Y-Z formula: Accomplished [X] as measured by [Y], by doing [Z]. Use strong action verbs such as Engineered, Architected, Refactored, Scaled, and Standardized.",
    },
    {
        "category": "interview_prep",
        "title": "STAR Behavioral Interview Method",
        "text": "For behavioral and leadership questions, structure answers using the STAR method: Situation (set the context), Task (explain your responsibility), Action (describe the specific engineering actions and tools you used), and Result (quantify the outcome, e.g., reduced query latency by 40% or boosted uptime to 99.9%).",
    },
    {
        "category": "technical_prep",
        "title": "System Design & Backend Architecture Framework",
        "text": "When answering backend system design questions, follow this order: 1. Functional & Non-functional requirements and scale estimation. 2. API Design & Data models. 3. High-level architecture (Load Balancer, API Gateway, Services, Databases, Caching with Redis). 4. Deep dives into bottlenecks, database indexing, sharding, and fault tolerance.",
    },
    {
        "category": "career_strategy",
        "title": "Targeting High-Match Job Opportunities",
        "text": "Candidates have the highest interview callback rate when applying to jobs with at least an 75-80% core skill overlap within the first 48 hours of posting. Prioritize roles where you possess all non-negotiable required skills, and treat missing preferred skills as growth opportunities during technical interviews.",
    },
    {
        "category": "cover_letter",
        "title": "Tailored Cover Letter Guidelines",
        "text": "An effective cover letter is concise (3-4 paragraphs) and specifically connects your real past projects and quantifiable impact to the company's stated tech stack and mission. Avoid generic platitudes; focus on relevant technologies and solving specific business challenges.",
    },
]

def initialize_career_knowledge():
    """Initializes and indexes default career knowledge documents into MongoDB collection."""
    col = career_knowledge_col()
    if col.count_documents({}) > 0:
        return

    logger.info("Initializing CareerPilot Career Knowledge Base...")
    embed_svc = get_embedding_service()
    
    docs_to_insert = []
    for doc in CAREER_KNOWLEDGE_DOCS:
        doc_entry = {
            "category": doc["category"],
            "title": doc["title"],
            "text": doc["text"],
            "embedding": embed_svc.get_embedding(doc["text"]),
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        docs_to_insert.append(doc_entry)

    col.insert_many(docs_to_insert)
    logger.info(f"Initialized {len(docs_to_insert)} career knowledge base documents.")
