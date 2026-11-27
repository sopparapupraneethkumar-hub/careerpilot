import requests
import json
import sys

BASE_URL = "http://127.0.0.1:8000/api"

def run_tests():
    print("=" * 60)
    print("CAREERPILOT END-TO-END AI & RAG VERIFICATION TEST SUITE")
    print("=" * 60)

    # 1. Health Check
    print("\n[1/10] Testing /api/health/ ...")
    r = requests.get(f"{BASE_URL}/health/")
    assert r.status_code == 200, f"Health check failed: {r.text}"
    health_data = r.json()
    print(f"  --> Status: {health_data['data']['status']}, AI Provider: {health_data['data']['ai_service']['llm_provider']}")

    # 2. Authentication (Login)
    print("\n[2/10] Testing /api/auth/login/ ...")
    r = requests.post(f"{BASE_URL}/auth/login/", json={
        "email": "alex.rivera@example.com",
        "password": "password123"
    })
    assert r.status_code == 200, f"Login failed: {r.text}"
    auth_data = r.json()["data"]
    token = auth_data["token"]
    user_id = auth_data["user"]["id"]
    headers = {"Authorization": f"Bearer {token}"}
    print(f"  --> Logged in as: {auth_data['user']['name']} (User ID: {user_id})")

    # 3. Retrieve Catalog Jobs & Get a Test Job
    print("\n[3/10] Testing /api/jobs/ ...")
    r = requests.get(f"{BASE_URL}/jobs/", headers=headers)
    assert r.status_code == 200, f"Jobs fetch failed: {r.text}"
    jobs = r.json()["data"]
    assert len(jobs) > 0, "No jobs in catalog!"
    target_job = jobs[0]
    job_id = target_job.get("_id") or target_job.get("id") or target_job.get("external_id")
    print(f"  --> Retrieved {len(jobs)} jobs. Selected: '{target_job['title']}' at {target_job['company']} (ID: {job_id})")

    # 4. 6-Factor Deterministic Matching & Job Analysis
    print("\n[4/10] Testing /api/ai/job-analysis/ (6-Factor Matching) ...")
    r = requests.post(f"{BASE_URL}/ai/job-analysis/", headers=headers, json={"job_id": job_id})
    assert r.status_code == 200, f"Job analysis failed: {r.text}"
    analysis = r.json()["data"]
    match = analysis["match_analysis"]
    print(f"  --> Overall Compatibility: {match['overall_score']}% ({match.get('priority', 'HIGH')})")
    print(f"  --> Scores: Skills={match['scores'].get('skill_match') or match['scores'].get('skills')}%, Exp={match['scores'].get('experience_match') or match['scores'].get('experience')}%, Role={match['scores'].get('role_match') or match['scores'].get('role')}%, Semantic={match['scores'].get('semantic_similarity') or match['scores'].get('semantic')}%")

    # 5. AI Resume Tailoring with Visual Diff & ATS Delta
    print("\n[5/10] Testing /api/ai/resume/tailor/ (Visual Diff Engine) ...")
    r = requests.post(f"{BASE_URL}/ai/resume/tailor/", headers=headers, json={"job_id": job_id})
    assert r.status_code == 200, f"Resume tailor failed: {r.text}"
    tailor = r.json()["data"]
    print(f"  --> Base ATS: {tailor['base_ats_score']}% -> Tailored ATS: {tailor['tailored_ats_score']}% (Delta: {tailor['ats_score_delta']})")
    print(f"  --> Diff Matrix Sections: {len(tailor['diff_matrix'])} sections rewritten with metrics")

    # 6. Tailored Interview Kit
    print("\n[6/10] Testing /api/ai/interview-prep/ ...")
    r = requests.post(f"{BASE_URL}/ai/interview-prep/", headers=headers, json={"job_id": job_id})
    assert r.status_code == 200, f"Interview prep failed: {r.text}"
    prep = r.json()["data"]
    tech_count = len(prep.get("technical_questions", []))
    beh_count = len(prep.get("behavioral_questions", []))
    print(f"  --> Generated {tech_count} Technical questions and {beh_count} STAR Behavioral questions")

    # 7. Real-Time AI Mock Interview Simulator Evaluation
    print("\n[7/10] Testing /api/ai/interview/evaluate/ (Mock Simulator Evaluation) ...")
    sample_answer = (
        "In my previous project, we faced high latency under peak traffic. My goal was to optimize database throughput. "
        "I engineered an asynchronous Celery task queue, implemented Redis caching with TTL invalidation, and optimized query indexing. "
        "As a result, we reduced p99 latency by 45% and handled 50k requests per minute with zero downtime."
    )
    r = requests.post(f"{BASE_URL}/ai/interview/evaluate/", headers=headers, json={
        "job_id": job_id,
        "question": "How do you optimize system performance and handle high throughput?",
        "answer": sample_answer,
        "question_type": "technical"
    })
    assert r.status_code == 200, f"Mock interview evaluation failed: {r.text}"
    eval_res = r.json()["data"]
    print(f"  --> Candidate Overall Score: {eval_res['overall_score']}/100")
    print(f"  --> Score Breakdown: Tech Depth={eval_res['score_breakdown']['technical_depth']}%, STAR={eval_res['score_breakdown']['star_structuring']}%, Clarity={eval_res['score_breakdown']['communication_clarity']}%")
    print(f"  --> AI Feedback Summary: {eval_res['feedback']['summary']}")

    # 8. Interactive "What-If" Skill Simulator Sandbox
    print("\n[8/10] Testing /api/ai/skill-gaps/simulate/ (What-If Sandbox) ...")
    r = requests.post(f"{BASE_URL}/ai/skill-gaps/simulate/", headers=headers, json={
        "added_skills": ["Kubernetes", "Kafka", "AWS"]
    })
    assert r.status_code == 200, f"Skill simulation failed: {r.text}"
    sim = r.json()["data"]
    print(f"  --> Base Match: {sim['base_avg_match']}% -> Simulated Match: {sim['simulated_avg_match']}% ({sim['match_score_delta']})")
    print(f"  --> Unlocked High-Match Jobs: {sim['simulated_unlocked_jobs_count']} (+{sim['newly_unlocked_count']} new)")
    print(f"  --> Projected Salary Uplift: {sim['projected_salary_lift']}")

    # 9. Multi-Channel Recruiter Outreach & LinkedIn InMail Generator
    print("\n[9/10] Testing /api/ai/outreach/generate/ (Recruiter InMail Generator) ...")
    r = requests.post(f"{BASE_URL}/ai/outreach/generate/", headers=headers, json={"job_id": job_id})
    assert r.status_code == 200, f"Outreach generation failed: {r.text}"
    outreach = r.json()["data"]
    channels = list(outreach.get("messages", {}).keys())
    print(f"  --> Generated {len(channels)} channels: {', '.join(channels)}")
    print(f"  --> Sample InMail Subject: '{outreach['messages']['recruiter_inmail']['subject']}'")

    # 10. Conversational Career Assistant with RAG Vector Retrieval & Agentic Execution Trace
    print("\n[10/10] Testing /api/ai/career-chat/ (RAG Copilot + Execution Trace) ...")
    r = requests.post(f"{BASE_URL}/ai/career-chat/", headers=headers, json={
        "message": "Find high match backend jobs and analyze my top skill gaps."
    })
    assert r.status_code == 200, f"Career chat failed: {r.text}"
    chat = r.json()["data"]
    msg = chat["message"]
    trace = msg.get("agentic_trace", {})
    tools = [t["tool"] for t in msg.get("tools", [])]
    print(f"  --> Tools Executed: {tools}")
    print(f"  --> Intent Classified: '{trace.get('intent')}' (Confidence: {trace.get('confidence_score')})")
    print(f"  --> RAG Pipeline Stages: {len(trace.get('stages', []))} stages completed in {trace.get('duration_ms')}ms")
    print(f"  --> Retrieved Vector Chunks: {len(trace.get('vector_chunks', []))} chunks with Cosine Similarity")
    print(f"  --> Assistant Response snippet: {msg['content'][:120]}...")

    print("\n" + "=" * 60)
    print("ALL 10 END-TO-END AI, RAG & PLATFORM CHECKS PASSED 100% OK!")
    print("=" * 60)

if __name__ == "__main__":
    try:
        run_tests()
    except Exception as e:
        print(f"\n[ERROR] Verification failed: {e}", file=sys.stderr)
        sys.exit(1)
