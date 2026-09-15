import logging
from typing import List, Dict, Any, Optional
from core.database import (
    resume_chunks_col, job_chunks_col, career_knowledge_col, vector_search, serialize_docs
)
from rag.embeddings import get_embedding_service

logger = logging.getLogger(__name__)

def index_resume_chunks(chunks: List[Dict[str, Any]]) -> int:
    """Computes embeddings and inserts resume chunks into MongoDB Atlas collection."""
    if not chunks:
        return 0

    embed_svc = get_embedding_service()
    for chunk in chunks:
        if "embedding" not in chunk or not chunk["embedding"]:
            chunk["embedding"] = embed_svc.get_embedding(chunk["text"])

    res = resume_chunks_col().insert_many(chunks)
    logger.info(f"Indexed {len(chunks)} resume chunks into MongoDB.")
    return len(chunks)

def index_job_chunks(chunks: List[Dict[str, Any]]) -> int:
    """Computes embeddings and inserts job chunks into MongoDB Atlas collection."""
    if not chunks:
        return 0

    embed_svc = get_embedding_service()
    for chunk in chunks:
        if "embedding" not in chunk or not chunk["embedding"]:
            chunk["embedding"] = embed_svc.get_embedding(chunk["text"])

    res = job_chunks_col().insert_many(chunks)
    logger.info(f"Indexed {len(chunks)} job chunks into MongoDB.")
    return len(chunks)

def search_resume_chunks(
    user_id: str,
    query_text: str,
    limit: int = 4,
    section: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Retrieves most relevant resume chunks for a specific user query.
    CRITICAL: Enforces strict user isolation by filtering on user_id at the DB level.
    """
    if not user_id:
        return []

    embed_svc = get_embedding_service()
    query_vector = embed_svc.get_embedding(query_text)

    filter_query: Dict[str, Any] = {"user_id": str(user_id)}
    if section:
        filter_query["section"] = section

    results = vector_search(
        collection_name="resume_chunks",
        query_vector=query_vector,
        index_name="resume_vector_index",
        limit=limit,
        filter_query=filter_query
    )
    return results

def search_job_chunks(
    query_text: str,
    job_id: Optional[str] = None,
    limit: int = 5
) -> List[Dict[str, Any]]:
    """Retrieves relevant chunks across job descriptions."""
    embed_svc = get_embedding_service()
    query_vector = embed_svc.get_embedding(query_text)

    filter_query: Dict[str, Any] = {}
    if job_id:
        filter_query["job_id"] = str(job_id)

    results = vector_search(
        collection_name="job_chunks",
        query_vector=query_vector,
        index_name="job_vector_index",
        limit=limit,
        filter_query=filter_query
    )
    return results

def search_career_knowledge(
    query_text: str,
    category: Optional[str] = None,
    limit: int = 3
) -> List[Dict[str, Any]]:
    """Retrieves career guidelines, ATS advice, and interview preparation knowledge."""
    embed_svc = get_embedding_service()
    query_vector = embed_svc.get_embedding(query_text)

    filter_query: Dict[str, Any] = {}
    if category:
        filter_query["category"] = category

    results = vector_search(
        collection_name="career_knowledge",
        query_vector=query_vector,
        index_name="career_knowledge_vector_index",
        limit=limit,
        filter_query=filter_query
    )
    return results
