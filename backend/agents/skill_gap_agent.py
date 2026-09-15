from typing import Dict, Any, List

SKILL_RESOURCE_GUIDE = {
    "Docker": {
        "importance": "Essential for containerizing microservices and reproducible local development environments.",
        "learning_roadmap": "1. Dockerfile basics & multi-stage builds. 2. Docker Compose for multi-container orchestration. 3. Volume persistence and networking.",
        "estimated_hours": 8,
        "difficulty": "Medium"
    },
    "Kubernetes": {
        "importance": "Industry standard for container deployment, scaling, and automated management.",
        "learning_roadmap": "1. Pods, Deployments, and Services. 2. Ingress controllers and ConfigMaps. 3. Helm charts and cluster debugging.",
        "estimated_hours": 18,
        "difficulty": "High"
    },
    "AWS": {
        "importance": "Leading cloud provider used extensively for hosting compute (EC2/ECS), storage (S3), and serverless (Lambda).",
        "learning_roadmap": "1. IAM roles and security groups. 2. S3 & RDS provisioning. 3. ECS/Fargate container deployments.",
        "estimated_hours": 15,
        "difficulty": "Medium"
    },
    "Redis": {
        "importance": "Ultra-fast in-memory cache used for API caching, session storage, and task queues.",
        "learning_roadmap": "1. Key-value structures, sets, and hashes. 2. Cache invalidation strategies. 3. Pub/Sub and Celery broker usage.",
        "estimated_hours": 6,
        "difficulty": "Low"
    },
    "FastAPI": {
        "importance": "Modern, high-performance async Python framework for asynchronous APIs and AI microservices.",
        "learning_roadmap": "1. Pydantic schema validation. 2. Async route handlers & dependency injection. 3. OpenAPI auto-docs and background tasks.",
        "estimated_hours": 10,
        "difficulty": "Medium"
    },
    "GraphQL": {
        "importance": "Flexible API query language allowing clients to request precisely the data they need.",
        "learning_roadmap": "1. Schemas, Types, and Resolvers. 2. Mutations and Subscriptions. 3. DataLoader N+1 query prevention.",
        "estimated_hours": 8,
        "difficulty": "Medium"
    },
    "MongoDB": {
        "importance": "Document-oriented database powering flexible schema architectures and vector search.",
        "learning_roadmap": "1. Document modeling and BSON types. 2. Aggregation pipeline stages ($match, $group, $vectorSearch). 3. Index optimization.",
        "estimated_hours": 10,
        "difficulty": "Medium"
    },
    "LangChain": {
        "importance": "Framework for developing applications powered by large language models and multi-stage chains.",
        "learning_roadmap": "1. Prompts and Output Parsers. 2. Retrieval-Augmented Generation (RAG). 3. Tool binding and Agents.",
        "estimated_hours": 12,
        "difficulty": "Medium"
    },
    "LangGraph": {
        "importance": "Stateful multi-agent workflow orchestration and cyclical graph control.",
        "learning_roadmap": "1. StateGraph definitions and State schemas. 2. Nodes, conditional edges, and checkpoints. 3. Human-in-the-loop validation.",
        "estimated_hours": 14,
        "difficulty": "High"
    },
    "Java": {
        "importance": "Foundational enterprise programming language powering resilient distributed systems and financial engines.",
        "learning_roadmap": "1. Modern Java (17/21) functional streams & records. 2. Concurrency utilities and JVM memory tuning. 3. Maven/Gradle dependency architecture.",
        "estimated_hours": 14,
        "difficulty": "Medium"
    },
    "Spring Boot": {
        "importance": "Leading enterprise framework for rapid production-grade microservices development.",
        "learning_roadmap": "1. Dependency Injection and Auto-configuration. 2. Spring Data JPA repository modeling. 3. Spring Security JWT integration.",
        "estimated_hours": 16,
        "difficulty": "Medium"
    },
    "C++": {
        "importance": "Gold standard for low-latency systems programming, game engines, autonomous driving, and GPU runtime drivers.",
        "learning_roadmap": "1. Modern C++ (17/20) RAII and smart pointers. 2. STL containers, move semantics, and templates. 3. POSIX multithreading and memory profiling.",
        "estimated_hours": 20,
        "difficulty": "High"
    },
    "Selenium": {
        "importance": "Industry-standard automated browser testing framework for web application quality assurance.",
        "learning_roadmap": "1. WebDriver locators and Page Object Model (POM). 2. Dynamic explicit waits and alert handling. 3. Test runner integration (PyTest/JUnit/TestNG).",
        "estimated_hours": 8,
        "difficulty": "Medium"
    },
    "Cypress": {
        "importance": "Modern front-end JavaScript/TypeScript automated testing tool built directly for the browser.",
        "learning_roadmap": "1. Cypress architecture and DOM traversal. 2. Custom commands and API stubbing. 3. CI/CD headless execution and artifact capture.",
        "estimated_hours": 8,
        "difficulty": "Low"
    },
    "Playwright": {
        "importance": "Next-generation multi-browser end-to-end automation across Chromium, Firefox, and WebKit.",
        "learning_roadmap": "1. Async Playwright API and auto-waiting selectors. 2. Network mocking and authentication state reuse. 3. Trace viewer and parallel matrix runs.",
        "estimated_hours": 10,
        "difficulty": "Medium"
    },
    "PyTest": {
        "importance": "Versatile and extensible testing framework for Python APIs, unit testing, and automation suites.",
        "learning_roadmap": "1. Fixtures and yield teardown scoping. 2. Parametrization and test markers. 3. Mocking dependencies and coverage reporting.",
        "estimated_hours": 6,
        "difficulty": "Low"
    },
    "PostgreSQL": {
        "importance": "World's most advanced relational database with powerful JSONB and ACID transaction features.",
        "learning_roadmap": "1. Complex joins and CTE expressions. 2. B-Tree and GIN indexing strategies. 3. EXPLAIN ANALYZE query planning and transaction isolation.",
        "estimated_hours": 10,
        "difficulty": "Medium"
    },
    "TypeScript": {
        "importance": "Strongly typed JavaScript providing static type safety and enhanced maintainability at scale.",
        "learning_roadmap": "1. Generics, Union types, and Type narrowing. 2. Interface definitions and mapped types. 3. tsconfig compiler configuration and strict mode.",
        "estimated_hours": 8,
        "difficulty": "Low"
    }
}

def analyze_skill_gaps(candidate_skills: List[str], required_skills: List[str], preferred_skills: List[str] = None) -> Dict[str, Any]:
    """
    Analyzes missing skills and classifies gaps by criticality:
    - Critical: Required skills in high-frequency backend/cloud architecture
    - High: Standard required skills
    - Medium: Preferred / bonus skills
    - Low: Nice-to-have peripheral tools
    """
    preferred_skills = preferred_skills or []
    c_clean = [s.strip().lower() for s in candidate_skills if s]

    missing_req = []
    for s in required_skills:
        s_clean = s.strip().lower()
        if not any(s_clean == cs or s_clean in cs or cs in s_clean for cs in c_clean):
            missing_req.append(s)

    missing_pref = []
    for s in preferred_skills:
        s_clean = s.strip().lower()
        if not any(s_clean == cs or s_clean in cs or cs in s_clean for cs in c_clean):
            missing_pref.append(s)

    gaps = []
    critical_count = 0
    high_count = 0

    for i, s in enumerate(missing_req):
        guide = SKILL_RESOURCE_GUIDE.get(s, {
            "importance": f"Required for core job responsibilities in this tech stack.",
            "learning_roadmap": f"Review official documentation and build a sample project integrating {s}.",
            "estimated_hours": 10,
            "difficulty": "Medium"
        })
        
        # Mark first 2 missing required as Critical, rest as High
        criticality = "Critical" if i < 2 else "High"
        if criticality == "Critical":
            critical_count += 1
        else:
            high_count += 1

        gaps.append({
            "skill": s,
            "category": "Required",
            "criticality": criticality,
            "importance": guide["importance"],
            "learning_roadmap": guide["learning_roadmap"],
            "estimated_hours": guide["estimated_hours"],
            "difficulty": guide["difficulty"],
        })

    for s in missing_pref:
        guide = SKILL_RESOURCE_GUIDE.get(s, {
            "importance": f"Bonus skill that differentiates top candidates in interviews.",
            "learning_roadmap": f"Explore fundamentals and basic usage patterns of {s}.",
            "estimated_hours": 6,
            "difficulty": "Low"
        })
        gaps.append({
            "skill": s,
            "category": "Preferred",
            "criticality": "Medium",
            "importance": guide["importance"],
            "learning_roadmap": guide["learning_roadmap"],
            "estimated_hours": guide["estimated_hours"],
            "difficulty": guide["difficulty"],
        })

    return {
        "total_gaps": len(gaps),
        "critical_gaps_count": critical_count,
        "high_gaps_count": high_count,
        "gaps": gaps,
        "learning_time_hours": sum(g["estimated_hours"] for g in gaps),
        "summary": (
            f"Identified {len(gaps)} skill gaps ({critical_count} critical, {high_count} high priority). "
            f"Estimated learning investment: ~{sum(g['estimated_hours'] for g in gaps)} hours to reach 100% readiness."
        ) if gaps else "Outstanding! You possess all required and preferred skills for this position."
    }

def simulate_skill_acquisition(
    user_id: str,
    added_skills: List[str]
) -> Dict[str, Any]:
    """
    Interactive 'What-If' Skill Simulation:
    Calculates the impact of learning candidate-selected skills on:
    - Overall career readiness score
    - Average market match percentage
    - Number of unlocked high-match jobs (>= 75%)
    - Projected compensation uplift
    """
    from core.database import profiles_col, jobs_col, serialize_doc
    from agents.matching_agent import calculate_match_breakdown

    profile = profiles_col().find_one({"user_id": user_id}) or {}
    base_skills = profile.get("skills", ["Python", "Django", "PostgreSQL", "Docker", "Git"])
    simulated_skills = list(set(base_skills + added_skills))

    all_jobs = list(jobs_col().find({}))

    # Calculate baseline vs simulated matches
    base_matches = []
    simulated_matches = []

    mock_base_prof = dict(profile)
    mock_base_prof["skills"] = base_skills

    mock_sim_prof = dict(profile)
    mock_sim_prof["skills"] = simulated_skills

    for job in all_jobs:
        b_score = calculate_match_breakdown(mock_base_prof, {}, job)["overall_score"]
        s_score = calculate_match_breakdown(mock_sim_prof, {}, job)["overall_score"]
        base_matches.append(b_score)
        simulated_matches.append(s_score)

    avg_base = sum(base_matches) / max(1, len(base_matches))
    avg_sim = sum(simulated_matches) / max(1, len(simulated_matches))

    base_unlocked = sum(1 for s in base_matches if s >= 75)
    sim_unlocked = sum(1 for s in simulated_matches if s >= 75)

    salary_boost_per_skill = {
        "Kubernetes": 12000,
        "AWS": 10000,
        "Kafka": 14000,
        "PyTorch": 15000,
        "LangGraph": 16000,
        "Docker": 8000,
        "Redis": 6000,
        "FastAPI": 7000,
        "TypeScript": 8000,
        "React": 8000,
        "C++": 14000,
        "Java": 11000,
    }

    projected_salary_lift = sum(salary_boost_per_skill.get(s, 7000) for s in added_skills)

    # Find newly unlocked top jobs
    newly_unlocked_jobs = []
    for idx, job in enumerate(all_jobs):
        if base_matches[idx] < 75 and simulated_matches[idx] >= 75:
            j_clean = serialize_doc(job)
            j_clean["new_match_score"] = round(simulated_matches[idx], 1)
            j_clean["score_delta"] = f"+{round(simulated_matches[idx] - base_matches[idx], 1)}%"
            newly_unlocked_jobs.append(j_clean)

    return {
        "added_skills": added_skills,
        "base_avg_match": round(avg_base, 1),
        "simulated_avg_match": round(avg_sim, 1),
        "match_score_delta": f"+{round(max(0, avg_sim - avg_base), 1)}%",
        "base_unlocked_jobs_count": base_unlocked,
        "simulated_unlocked_jobs_count": sim_unlocked,
        "newly_unlocked_count": max(0, sim_unlocked - base_unlocked),
        "projected_salary_lift": f"+${projected_salary_lift:,}/yr",
        "newly_unlocked_jobs": newly_unlocked_jobs[:6],
    }

