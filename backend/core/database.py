import os
import re
import logging
import numpy as np
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from bson import ObjectId
from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

logger = logging.getLogger(__name__)

# Global MongoDB Client instance
_mongo_client: Optional[MongoClient] = None
_in_memory_store: Dict[str, List[Dict[str, Any]]] = {}
_use_in_memory: bool = False
_local_db_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".local_db.json")

def _load_local_db():
    global _in_memory_store
    if os.path.exists(_local_db_file):
        try:
            import json
            with open(_local_db_file, "r", encoding="utf-8") as f:
                raw = json.load(f)
                # Convert string _id back to ObjectId
                for col_name, docs in raw.items():
                    for d in docs:
                        if "_id" in d and isinstance(d["_id"], str) and ObjectId.is_valid(d["_id"]):
                            d["_id"] = ObjectId(d["_id"])
                _in_memory_store = raw
        except Exception as e:
            logger.warning(f"Error loading local_db.json: {e}")

def _save_local_db():
    try:
        import json
        serializable = {}
        for col_name, docs in _in_memory_store.items():
            col_docs = []
            for d in docs:
                item = {}
                for k, v in d.items():
                    if isinstance(v, ObjectId):
                        item[k] = str(v)
                    elif isinstance(v, datetime):
                        item[k] = v.isoformat()
                    else:
                        item[k] = v
                col_docs.append(item)
            serializable[col_name] = col_docs
        with open(_local_db_file, "w", encoding="utf-8") as f:
            json.dump(serializable, f, indent=2)
    except Exception as e:
        logger.warning(f"Error saving local_db.json: {e}")

_load_local_db()

def get_mongo_client() -> Optional[MongoClient]:
    global _mongo_client, _use_in_memory
    if _use_in_memory:
        return None
    if _mongo_client is None:
        mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/careerpilot")
        try:
            client = MongoClient(mongo_uri, serverSelectionTimeoutMS=2000)
            # Test connection
            client.admin.command('ping')
            _mongo_client = client
            logger.info("Connected to MongoDB Atlas / Local MongoDB successfully.")
        except (ConnectionFailure, ServerSelectionTimeoutError, Exception) as e:
            logger.warning(f"Could not connect to MongoDB ({e}). Falling back to in-memory store for development/testing.")
            _use_in_memory = True
            return None
    return _mongo_client

def get_db_name() -> str:
    return os.getenv("MONGODB_DATABASE", "careerpilot")

class MongoCollectionWrapper:
    """Wrapper that routes calls to live PyMongo Collection or in-memory collection."""
    def __init__(self, collection_name: str):
        self.name = collection_name

    def _get_live_collection(self):
        client = get_mongo_client()
        if client:
            return client[get_db_name()][self.name]
        return None

    def insert_one(self, doc: Dict[str, Any]) -> Any:
        doc = dict(doc)
        if "_id" not in doc:
            doc["_id"] = ObjectId()
        if "created_at" not in doc:
            doc["created_at"] = datetime.now(timezone.utc).isoformat()
        if "updated_at" not in doc:
            doc["updated_at"] = datetime.now(timezone.utc).isoformat()

        live_col = self._get_live_collection()
        if live_col is not None:
            res = live_col.insert_one(doc)
            return res

        # In-memory storage
        if self.name not in _in_memory_store:
            _in_memory_store[self.name] = []
        _in_memory_store[self.name].append(doc)
        _save_local_db()
        
        class InsertResult:
            inserted_id = doc["_id"]
        return InsertResult()

    def insert_many(self, docs: List[Dict[str, Any]]) -> Any:
        inserted_ids = []
        for d in docs:
            res = self.insert_one(d)
            inserted_ids.append(res.inserted_id)
        class InsertManyResult:
            pass
        res = InsertManyResult()
        res.inserted_ids = inserted_ids
        return res

    def find_one(self, filter_query: Dict[str, Any] = None) -> Optional[Dict[str, Any]]:
        filter_query = filter_query or {}
        live_col = self._get_live_collection()
        if live_col is not None:
            return live_col.find_one(self._normalize_query(filter_query))

        items = _in_memory_store.get(self.name, [])
        for item in items:
            if self._matches_filter(item, filter_query):
                return dict(item)
        return None

    def find(self, filter_query: Dict[str, Any] = None, sort=None, skip: int = 0, limit: int = 0) -> List[Dict[str, Any]]:
        filter_query = filter_query or {}
        live_col = self._get_live_collection()
        if live_col is not None:
            cursor = live_col.find(self._normalize_query(filter_query))
            if sort:
                cursor = cursor.sort(sort)
            if skip:
                cursor = cursor.skip(skip)
            if limit:
                cursor = cursor.limit(limit)
            return list(cursor)

        items = _in_memory_store.get(self.name, [])
        matched = [dict(item) for item in items if self._matches_filter(item, filter_query)]
        if sort:
            # Handle basic sorting in memory
            for sort_field, direction in reversed(sort):
                matched.sort(
                    key=lambda x: (x.get(sort_field) is None, x.get(sort_field)),
                    reverse=(direction == DESCENDING or direction == -1)
                )
        if skip:
            matched = matched[skip:]
        if limit:
            matched = matched[:limit]
        return matched

    def update_one(self, filter_query: Dict[str, Any], update_data: Dict[str, Any], upsert: bool = False) -> Any:
        live_col = self._get_live_collection()
        if live_col is not None:
            return live_col.update_one(self._normalize_query(filter_query), update_data, upsert=upsert)

        items = _in_memory_store.get(self.name, [])
        for item in items:
            if self._matches_filter(item, filter_query):
                if "$set" in update_data:
                    for k, v in update_data["$set"].items():
                        item[k] = v
                if "$push" in update_data:
                    for k, v in update_data["$push"].items():
                        if k not in item or not isinstance(item[k], list):
                            item[k] = []
                        item[k].append(v)
                item["updated_at"] = datetime.now(timezone.utc).isoformat()
                _save_local_db()
                class UpdateResult:
                    matched_count = 1
                    modified_count = 1
                return UpdateResult()

        if upsert:
            new_doc = dict(filter_query)
            if "$set" in update_data:
                new_doc.update(update_data["$set"])
            return self.insert_one(new_doc)

        class UpdateResultZero:
            matched_count = 0
            modified_count = 0
        return UpdateResultZero()

    def update_many(self, filter_query: Dict[str, Any], update_data: Dict[str, Any]) -> Any:
        live_col = self._get_live_collection()
        if live_col is not None:
            return live_col.update_many(self._normalize_query(filter_query), update_data)

        items = _in_memory_store.get(self.name, [])
        count = 0
        for item in items:
            if self._matches_filter(item, filter_query):
                if "$set" in update_data:
                    for k, v in update_data["$set"].items():
                        item[k] = v
                item["updated_at"] = datetime.now(timezone.utc).isoformat()
                count += 1
        _save_local_db()
        class UpdateManyResult:
            matched_count = count
            modified_count = count
        return UpdateManyResult()

    def delete_one(self, filter_query: Dict[str, Any]) -> Any:
        live_col = self._get_live_collection()
        if live_col is not None:
            return live_col.delete_one(self._normalize_query(filter_query))

        items = _in_memory_store.get(self.name, [])
        for i, item in enumerate(items):
            if self._matches_filter(item, filter_query):
                del items[i]
                _save_local_db()
                class DeleteResult:
                    deleted_count = 1
                return DeleteResult()
        class DeleteResultZero:
            deleted_count = 0
        return DeleteResultZero()

    def delete_many(self, filter_query: Dict[str, Any]) -> Any:
        live_col = self._get_live_collection()
        if live_col is not None:
            return live_col.delete_many(self._normalize_query(filter_query))

        items = _in_memory_store.get(self.name, [])
        initial_len = len(items)
        _in_memory_store[self.name] = [item for item in items if not self._matches_filter(item, filter_query)]
        deleted = initial_len - len(_in_memory_store[self.name])
        _save_local_db()
        class DeleteManyResult:
            deleted_count = deleted
        return DeleteManyResult()

    def count_documents(self, filter_query: Dict[str, Any] = None) -> int:
        filter_query = filter_query or {}
        live_col = self._get_live_collection()
        if live_col is not None:
            return live_col.count_documents(self._normalize_query(filter_query))

        items = _in_memory_store.get(self.name, [])
        return sum(1 for item in items if self._matches_filter(item, filter_query))

    def create_index(self, keys, **kwargs):
        live_col = self._get_live_collection()
        if live_col is not None:
            try:
                return live_col.create_index(keys, **kwargs)
            except Exception as e:
                logger.warning(f"Index creation warning on {self.name}: {e}")
        return None

    def aggregate(self, pipeline: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        live_col = self._get_live_collection()
        if live_col is not None:
            return list(live_col.aggregate(pipeline))

        # Basic in-memory pipeline handler for $match and $limit
        items = [dict(item) for item in _in_memory_store.get(self.name, [])]
        for stage in pipeline:
            if "$match" in stage:
                items = [item for item in items if self._matches_filter(item, stage["$match"])]
            elif "$limit" in stage:
                items = items[:stage["$limit"]]
        return items

    def _normalize_query(self, query: Dict[str, Any]) -> Dict[str, Any]:
        normalized = {}
        for k, v in query.items():
            if k == "_id" and isinstance(v, str) and ObjectId.is_valid(v):
                normalized[k] = ObjectId(v)
            else:
                normalized[k] = v
        return normalized

    def _matches_filter(self, doc: Dict[str, Any], query: Dict[str, Any]) -> bool:
        for k, v in query.items():
            if k == "$or" and isinstance(v, list):
                if not any(self._matches_filter(doc, sub_q) for sub_q in v):
                    return False
                continue
            if k == "$and" and isinstance(v, list):
                if not all(self._matches_filter(doc, sub_q) for sub_q in v):
                    return False
                continue
            
            doc_val = doc.get(k)
            
            # Handle ObjectId vs string comparison
            if (isinstance(doc_val, ObjectId) or isinstance(v, ObjectId)) and str(doc_val) == str(v):
                continue

            if isinstance(v, dict):
                # Operator support
                if "$in" in v:
                    if doc_val not in v["$in"] and not (isinstance(doc_val, list) and any(item in v["$in"] for item in doc_val)):
                        return False
                if "$nin" in v:
                    if doc_val in v["$nin"]:
                        return False
                if "$gte" in v:
                    if doc_val is None or doc_val < v["$gte"]:
                        return False
                if "$lte" in v:
                    if doc_val is None or doc_val > v["$lte"]:
                        return False
                if "$regex" in v:
                    pattern = v["$regex"]
                    flags = re.IGNORECASE if v.get("$options") == "i" else 0
                    if not doc_val or not re.search(pattern, str(doc_val), flags):
                        return False
                if "$exists" in v:
                    exists = k in doc and doc[k] is not None
                    if exists != v["$exists"]:
                        return False
            else:
                if doc_val != v:
                    return False
        return True


# Collection accessors
def get_collection(name: str) -> MongoCollectionWrapper:
    return MongoCollectionWrapper(name)

# Specific collections as specified in specification
def users_col(): return get_collection("users")
def profiles_col(): return get_collection("profiles")
def resumes_col(): return get_collection("resumes")
def resume_chunks_col(): return get_collection("resume_chunks")
def skills_col(): return get_collection("skills")
def education_col(): return get_collection("education")
def experience_col(): return get_collection("experience")
def projects_col(): return get_collection("projects")
def certifications_col(): return get_collection("certifications")
def preferences_col(): return get_collection("preferences")
def jobs_col(): return get_collection("jobs")
def job_sources_col(): return get_collection("job_sources")
def job_chunks_col(): return get_collection("job_chunks")
def recommendations_col(): return get_collection("recommendations")
def skill_gaps_col(): return get_collection("skill_gaps")
def applications_col(): return get_collection("applications")
def application_history_col(): return get_collection("application_history")
def interview_preparation_col(): return get_collection("interview_preparation")
def career_knowledge_col(): return get_collection("career_knowledge")
def conversations_col(): return get_collection("conversations")
def agent_executions_col(): return get_collection("agent_executions")
def audit_logs_col(): return get_collection("audit_logs")

def init_db_indexes():
    """Initializes necessary indexes on MongoDB Atlas collections."""
    try:
        users_col().create_index([("email", ASCENDING)], unique=True)
        profiles_col().create_index([("user_id", ASCENDING)], unique=True)
        resumes_col().create_index([("user_id", ASCENDING)])
        resume_chunks_col().create_index([("user_id", ASCENDING), ("resume_id", ASCENDING)])
        jobs_col().create_index([("external_id", ASCENDING)], unique=False)
        jobs_col().create_index([("title", TEXT), ("company", TEXT), ("description", TEXT)])
        jobs_col().create_index([("posted_date", DESCENDING)])
        job_chunks_col().create_index([("job_id", ASCENDING)])
        recommendations_col().create_index([("user_id", ASCENDING), ("job_id", ASCENDING)])
        skill_gaps_col().create_index([("user_id", ASCENDING), ("job_id", ASCENDING)])
        applications_col().create_index([("user_id", ASCENDING), ("status", ASCENDING)])
        conversations_col().create_index([("user_id", ASCENDING), ("updated_at", DESCENDING)])
        agent_executions_col().create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
        logger.info("MongoDB indexes successfully created.")
    except Exception as e:
        logger.warning(f"Notice: Index setup warning: {e}")

def serialize_doc(doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Converts MongoDB ObjectId and datetime fields into JSON-serializable strings."""
    if not doc:
        return None
    res = {}
    for k, v in doc.items():
        if isinstance(v, ObjectId):
            res[k] = str(v)
        elif isinstance(v, datetime):
            res[k] = v.isoformat()
        elif isinstance(v, list):
            res[k] = [serialize_doc(item) if isinstance(item, dict) else str(item) if isinstance(item, ObjectId) else item for item in v]
        elif isinstance(v, dict):
            res[k] = serialize_doc(v)
        else:
            res[k] = v
    if "_id" in res and "id" not in res:
        res["id"] = res["_id"]
    return res

def serialize_docs(docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return [serialize_doc(d) for d in docs if d is not None]


# Vector Search Layer with Atlas & Fallback Support
def vector_search(
    collection_name: str,
    query_vector: List[float],
    index_name: str = "vector_index",
    path: str = "embedding",
    num_candidates: int = 50,
    limit: int = 5,
    filter_query: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """
    Performs vector similarity search.
    If connected to MongoDB Atlas, runs the native $vectorSearch aggregation pipeline.
    Otherwise, executes high-performance cosine similarity on documents.
    """
    filter_query = filter_query or {}
    col = get_collection(collection_name)
    live_col = col._get_live_collection()

    # If live MongoDB connection exists, try Atlas $vectorSearch
    if live_col is not None:
        try:
            vector_stage = {
                "$vectorSearch": {
                    "index": index_name,
                    "path": path,
                    "queryVector": query_vector,
                    "numCandidates": num_candidates,
                    "limit": limit,
                }
            }
            if filter_query:
                vector_stage["$vectorSearch"]["filter"] = filter_query

            pipeline = [
                vector_stage,
                {
                    "$project": {
                        "score": {"$meta": "vectorSearchScore"},
                        "embedding": 0,  # exclude raw embedding vector for efficiency
                    }
                }
            ]
            results = list(live_col.aggregate(pipeline))
            return serialize_docs(results)
        except Exception as e:
            logger.info(f"Atlas Vector Search stage bypassed (fallback search active): {e}")

    # In-memory / Fallback cosine similarity search
    all_docs = col.find(filter_query)
    if not all_docs:
        return []

    q_vec = np.array(query_vector, dtype=float)
    norm_q = np.linalg.norm(q_vec)
    if norm_q == 0:
        norm_q = 1e-9

    scored_docs = []
    for d in all_docs:
        emb = d.get(path)
        if emb and isinstance(emb, list):
            doc_vec = np.array(emb, dtype=float)
            norm_doc = np.linalg.norm(doc_vec)
            if norm_doc > 0:
                sim = float(np.dot(q_vec, doc_vec) / (norm_q * norm_doc))
                doc_copy = dict(d)
                doc_copy["score"] = round(sim, 4)
                if "embedding" in doc_copy:
                    del doc_copy["embedding"]
                scored_docs.append(doc_copy)

    scored_docs.sort(key=lambda x: x.get("score", 0), reverse=True)
    return serialize_docs(scored_docs[:limit])
