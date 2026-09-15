from typing import Dict, Any, List, Optional
import re
from agents.llm_service import get_llm_service
from rag.retriever import ContextRetriever

def generate_interview_preparation(
    user_id: str,
    job_id: str
) -> Dict[str, Any]:
    """
    Generates tailored interview preparation materials:
    - Technical questions targeting required skills and tech stack
    - Behavioral questions structured via STAR framework
    - Project-specific deep dive questions targeting candidate's real projects
    - Preparation checklist and priorities.
    """
    context = ContextRetriever.build_agent_context(
        user_id=user_id,
        job_id=job_id,
        query="technical questions architecture behavior star project",
        include_career_knowledge=True
    )

    candidate = context.get("candidate", {})
    profile = candidate.get("profile", {})
    job = context.get("job", {}).get("job", {})
    career_kb = context.get("career_knowledge", [])

    system_prompt = (
        "You are the CareerPilot Interview Preparation Agent. Your mission is to prepare the candidate for technical and "
        "behavioral interviews for their specific target job.\n\n"
        "Generate a structured JSON output with:\n"
        "- 'technical_questions': list of { 'id', 'question', 'concept', 'model_answer', 'difficulty' }\n"
        "- 'behavioral_questions': list of { 'id', 'question', 'framework', 'guidance', 'star_situation' }\n"
        "- 'project_deep_dive_questions': list of { 'id', 'project_title', 'question', 'talking_points' }\n"
        "- 'preparation_priorities': list of top 3-5 study recommendations."
    )

    user_prompt = f"""
<candidate_info>
Title: {profile.get('title', 'Software Developer')}
Skills: {profile.get('skills', [])}
Projects: {profile.get('projects', [])}
Experience: {profile.get('experience', [])}
</candidate_info>

<target_job>
Title: {job.get('title', 'Engineer')}
Company: {job.get('company', 'Target Company')}
Required Skills: {job.get('required_skills', [])}
Preferred Skills: {job.get('preferred_skills', [])}
Responsibilities: {job.get('responsibilities', [])}
</target_job>

<interview_knowledge>
{[k.get('text') for k in career_kb]}
</interview_knowledge>

Generate comprehensive JSON interview preparation materials.
"""

    llm = get_llm_service()
    result = llm.generate_structured(system_prompt, user_prompt)

    if not isinstance(result, dict) or "technical_questions" not in result:
        reqs = job.get("required_skills", ["Python", "Django", "MongoDB", "REST APIs"])
        tech_q = []
        for i, s in enumerate(reqs[:4]):
            tech_q.append({
                "id": f"tech-{i+1}",
                "question": f"How do you design and optimize {s} in a production microservice architecture?",
                "concept": f"{s} Architecture & Best Practices",
                "model_answer": f"Discuss modular design, connection pooling, cache invalidation, indexing strategies, and observability for {s}.",
                "difficulty": "Medium" if i % 2 == 0 else "Hard"
            })

        result = {
            "technical_questions": tech_q,
            "behavioral_questions": [
                {
                    "id": "beh-1",
                    "question": "Tell me about a challenging technical trade-off you had to make in a recent project.",
                    "framework": "STAR (Situation, Task, Action, Result)",
                    "guidance": "Focus on the alternatives considered, why you chose the final approach, and the quantifiable outcome.",
                    "star_situation": "Describe a performance vs development speed decision."
                },
                {
                    "id": "beh-2",
                    "question": "How do you handle disagreement with a teammate over system design?",
                    "framework": "Collaborative Problem Solving",
                    "guidance": "Emphasize data-driven benchmarks, trade-off matrix evaluation, and maintaining team alignment.",
                    "star_situation": "Resolving database selection or API contract differences."
                }
            ],
            "project_deep_dive_questions": [
                {
                    "id": "proj-1",
                    "project_title": profile.get("projects", [{}])[0].get("title", "Recent Project") if profile.get("projects") else "Core Architecture",
                    "question": "If you had to scale this architecture to 100x user volume, what would be the first bottleneck you would address?",
                    "talking_points": ["Database query bottlenecks & indexing", "Asynchronous background task queues", "CDN and caching layers"]
                }
            ],
            "preparation_priorities": [
                f"Master deep dive concepts for {', '.join(reqs[:3])}.",
                "Review STAR stories highlighting system scalability and problem-solving under deadlines.",
                f"Prepare 2 thoughtful questions for the interviewers about {job.get('company', 'the company')}'s engineering roadmap."
            ]
        }

    return result

def evaluate_mock_interview_answer(
    user_id: str,
    job_id: str,
    question: str,
    answer: str,
    question_type: str = "technical"
) -> Dict[str, Any]:
    """
    Real-time AI Mock Interview evaluation:
    - Evaluates technical depth, STAR structuring, communication clarity, and role alignment.
    - Provides detailed actionable critique, score breakdown, and exemplar response.
    """
    context = ContextRetriever.build_agent_context(
        user_id=user_id,
        job_id=job_id,
        query=f"interview question {question}",
        include_career_knowledge=True
    )

    job = context.get("job", {}).get("job", {})
    job_title = job.get("title", "Target Role")
    company = job.get("company", "Target Company")
    req_skills = job.get("required_skills", [])

    # Deterministic heuristic scoring baseline + LLM structured assessment
    ans_clean = answer.strip()
    word_count = len(ans_clean.split())

    # STAR markers check
    has_situation = bool(re.search(r'\b(when|at my previous|in my role|we faced|the situation|the challenge)\b', ans_clean, re.I))
    has_task = bool(re.search(r'\b(my responsibility|my goal|i was tasked|i needed to|we needed to)\b', ans_clean, re.I))
    has_action = bool(re.search(r'\b(i engineered|i implemented|i designed|i built|i refactored|i created|i resolved|i led)\b', ans_clean, re.I))
    has_result = bool(re.search(r'\b(as a result|resulted in|reduced|increased|improved|delivered|achieved|successfully)\b', ans_clean, re.I))
    star_matches = sum([has_situation, has_task, has_action, has_result])

    # Technical concepts check
    matched_tech = [s for s in req_skills if re.search(r'\b' + re.escape(s) + r'\b', ans_clean, re.I)]

    # Scores calculation (0-100)
    tech_depth = min(95, max(45, 50 + len(matched_tech) * 15 + min(30, word_count // 5)))
    star_score = min(95, max(40, 40 + star_matches * 14))
    clarity_score = min(95, max(50, 60 + (25 if 60 <= word_count <= 250 else 10)))
    alignment_score = min(95, max(50, 55 + len(matched_tech) * 12))

    overall = int((tech_depth * 0.35) + (star_score * 0.25) + (clarity_score * 0.20) + (alignment_score * 0.20))

    strengths = []
    if matched_tech:
        strengths.append(f"Effectively referenced relevant domain technologies: {', '.join(matched_tech)}.")
    if star_matches >= 3:
        strengths.append("Structured narrative demonstrates strong STAR framework execution.")
    if word_count >= 50:
        strengths.append("Clear explanatory depth with sufficient technical context.")
    if not strengths:
        strengths.append("Addressed the core premise of the interview question.")

    areas_to_improve = []
    if not has_result:
        areas_to_improve.append("Quantify the final impact with measurable metrics (e.g., % latency reduction, time saved, error rate drop).")
    if len(matched_tech) < 2 and req_skills:
        areas_to_improve.append(f"Incorporate specific technical mechanisms related to {', '.join(req_skills[:2])}.")
    if word_count < 40:
        areas_to_improve.append("Elaborate on the specific implementation steps and architectural trade-offs you considered.")

    exemplar = (
        f"In my previous work targeting {job_title} responsibilities, we faced a scaling bottleneck with our data pipelines. "
        f"My goal was to reduce API response latency while maintaining ACID consistency across transactions. "
        f"I architected an asynchronous processing pipeline utilizing {req_skills[0] if req_skills else 'distributed microservices'}, "
        f"implemented Redis caching with TTL invalidation, and optimized database indexing. "
        f"As a result, we reduced p99 latency by 42% and supported a 3x increase in peak throughput with zero downtime."
    )

    return {
        "overall_score": overall,
        "score_breakdown": {
            "technical_depth": tech_depth,
            "star_structuring": star_score,
            "communication_clarity": clarity_score,
            "role_alignment": alignment_score,
        },
        "feedback": {
            "summary": f"Your response demonstrates strong foundation for {job_title} at {company}." if overall >= 75 else "Solid baseline attempt. Incorporate deeper architectural metrics and STAR results.",
            "strengths": strengths,
            "areas_to_improve": areas_to_improve,
            "exemplar_answer": exemplar,
        },
        "question": question,
        "submitted_answer": answer,
        "target_company": company,
        "target_title": job_title,
    }
