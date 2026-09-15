from datetime import datetime, timezone
from django.core.management.base import BaseCommand
from core.database import (
    users_col, profiles_col, preferences_col, jobs_col, applications_col, resumes_col, resume_chunks_col, job_chunks_col
)
from core.security import hash_password
from jobs.connectors.seed_connector import SAMPLE_JOBS_MARKET, SeedMarketConnector
from jobs.deduplication import generate_job_fingerprint
from rag.chunker import chunk_job_document, chunk_resume_document
from rag.vector_store import index_job_chunks, index_resume_chunks
from rag.knowledge_base import initialize_career_knowledge
from resumes.parsers import calculate_ats_score

class Command(BaseCommand):
    help = "Seeds CareerPilot with realistic candidate profile, demo user, market jobs, and RAG knowledge."

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Seeding CareerPilot demo database..."))

        # 1. Initialize Career Knowledge Base
        initialize_career_knowledge()

        # 2. Seed Demo User
        demo_email = "alex.rivera@example.com"
        demo_user = users_col().find_one({"email": demo_email})
        if not demo_user:
            user_doc = {
                "name": "Alex Rivera",
                "email": demo_email,
                "password_hash": hash_password("password123"),
                "role": "candidate",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }
            res = users_col().insert_one(user_doc)
            user_id = str(res.inserted_id)
            self.stdout.write(self.style.SUCCESS(f"Created demo user: {demo_email} (password: password123)"))
        else:
            user_id = str(demo_user["_id"])
            self.stdout.write(f"Using existing demo user: {demo_email}")

        # 3. Seed Candidate Profile
        profile_data = {
            "user_id": user_id,
            "full_name": "Alex Rivera",
            "email": demo_email,
            "phone": "+1 (555) 234-5678",
            "location": "San Francisco, CA",
            "title": "Full-Stack & Backend Python Engineer",
            "bio": "Passionate software engineer with 3+ years experience building scalable REST APIs in Python/Django, modern frontend SPAs in React, and architecting data solutions with MongoDB Atlas and Docker.",
            "years_of_experience": 3.5,
            "skills": [
                "Python", "Django", "React", "JavaScript", "TypeScript", "REST APIs",
                "MongoDB", "Docker", "Git", "SQL", "Tailwind CSS", "FastAPI", "Redis"
            ],
            "education": [
                {
                    "institution": "University of California, Berkeley",
                    "degree": "B.S. in Computer Science",
                    "field_of_study": "Software Systems & AI",
                    "start_year": "2018",
                    "end_year": "2022",
                    "grade": "3.8 GPA",
                    "description": "Coursework: Distributed Systems, Database Management, Algorithms & Data Structures."
                }
            ],
            "experience": [
                {
                    "company": "Vortex Cloud Solutions",
                    "role": "Software Engineer",
                    "location": "San Francisco, CA",
                    "start_date": "2022-07",
                    "end_date": "Present",
                    "is_current": True,
                    "responsibilities": [
                        "Architected scalable backend microservices using Python and Django REST Framework.",
                        "Designed MongoDB document schemas and integrated caching with Redis, cutting query latency by 45%.",
                        "Led migration of frontend components to React and Tailwind CSS with 100% responsive coverage.",
                        "Implemented CI/CD pipelines and Docker container orchestration for automated deployment."
                    ],
                    "technologies": ["Python", "Django", "MongoDB", "React", "Docker", "Redis"]
                },
                {
                    "company": "Apex Labs",
                    "role": "Junior Backend Developer (Intern)",
                    "location": "Remote",
                    "start_date": "2021-06",
                    "end_date": "2022-05",
                    "is_current": False,
                    "responsibilities": [
                        "Developed automated REST API endpoints for user ingestion and identity verification.",
                        "Wrote unit and integration test suites achieving 92% code coverage."
                    ],
                    "technologies": ["Python", "FastAPI", "SQL", "Git"]
                }
            ],
            "projects": [
                {
                    "title": "Agentic AI Career Copilot",
                    "description": "Multi-agent workflow orchestrator for semantic job discovery, automated ATS resume scoring, and interview flashcards.",
                    "technologies": ["Python", "Django", "React", "MongoDB Atlas", "LangGraph", "Docker"],
                    "github_url": "https://github.com/alexrivera/careerpilot",
                    "live_url": "https://careerpilot.demo.app",
                    "highlights": [
                        "Integrated MongoDB Atlas Vector Search for sub-50ms hybrid semantic document retrieval.",
                        "Engineered deterministic multi-criteria scoring algorithm across 6 compatibility dimensions."
                    ]
                },
                {
                    "title": "Real-Time Distributed Telemetry Dashboard",
                    "description": "High-throughput monitoring platform collecting 10k+ metric events per second.",
                    "technologies": ["Python", "FastAPI", "Redis", "React", "Tailwind CSS"],
                    "github_url": "https://github.com/alexrivera/telemetry-hub",
                    "live_url": "",
                    "highlights": ["Utilized Redis Pub/Sub and WebSocket streaming for sub-second UI updates."]
                }
            ],
            "certifications": [
                {
                    "name": "MongoDB Certified Developer Associate",
                    "issuer": "MongoDB",
                    "issue_date": "2023",
                    "credential_url": "https://mongodb.com/credentials/alex-rivera"
                },
                {
                    "name": "Docker Certified Associate (DCA)",
                    "issuer": "Docker Inc.",
                    "issue_date": "2023",
                    "credential_url": "https://docker.com/credentials/alex-rivera"
                }
            ],
            "achievements": [
                "First Place — UC Berkeley Hackathon 2022 (Best Enterprise AI Project)",
                "Published technical blog post on optimizing MongoDB aggregation pipelines with 25k+ reads."
            ],
            "linkedin_url": "https://linkedin.com/in/alexrivera-dev",
            "github_url": "https://github.com/alexrivera",
            "portfolio_url": "https://alexrivera.dev",
            "updated_at": datetime.now(timezone.utc).isoformat()
        }
        profiles_col().update_one({"user_id": user_id}, {"$set": profile_data}, upsert=True)

        # 4. Seed Career Preferences
        preferences_col().update_one(
            {"user_id": user_id},
            {
                "$set": {
                    "preferred_roles": ["Python Backend Engineer", "Full-Stack Engineer", "AI/ML Platform Engineer"],
                    "preferred_locations": ["Remote", "San Francisco, CA", "Bangalore"],
                    "work_preference": "Remote",
                    "experience_level": "Mid-Level",
                    "min_salary": 120000,
                    "salary_currency": "USD",
                    "employment_types": ["Full-Time"],
                    "industries": ["AI / Machine Learning", "Enterprise SaaS", "Cloud Infrastructure"],
                    "preferred_technologies": ["Python", "Django", "React", "MongoDB", "Docker", "FastAPI", "LangGraph"],
                    "updated_at": datetime.now(timezone.utc).isoformat()
                }
            },
            upsert=True
        )

        # 5. Seed Resume Document & Vector Chunks
        resume_text = f"""Alex Rivera
San Francisco, CA | alex.rivera@example.com | +1 (555) 234-5678 | github.com/alexrivera

SUMMARY
Full-Stack & Backend Python Engineer with 3+ years experience building scalable REST APIs in Python/Django, modern frontend SPAs in React, and architecting data solutions with MongoDB Atlas and Docker.

TECHNICAL SKILLS
Languages: Python, JavaScript, TypeScript, SQL, HTML/CSS
Backend & Web: Django, FastAPI, Flask, REST APIs, Microservices
Frontend: React, Tailwind CSS, Redux
Databases & Cloud: MongoDB, Redis, Docker, Git, CI/CD

PROFESSIONAL EXPERIENCE
Vortex Cloud Solutions — Software Engineer (2022 - Present)
• Architected scalable backend microservices using Python and Django REST Framework.
• Designed MongoDB document schemas and integrated caching with Redis, cutting query latency by 45%.
• Led migration of frontend components to React and Tailwind CSS with 100% responsive coverage.
• Implemented CI/CD pipelines and Docker container orchestration for automated deployment.

Apex Labs — Junior Backend Developer Intern (2021 - 2022)
• Developed automated REST API endpoints for user ingestion and identity verification.
• Wrote unit and integration test suites achieving 92% code coverage.

EDUCATION
University of California, Berkeley — B.S. in Computer Science (2018 - 2022)
"""
        ats_eval = calculate_ats_score(resume_text, {"full_name": "Alex Rivera", "email": demo_email, "phone": "+1 555 234 5678", "skills": profile_data["skills"]})

        resume_doc = {
            "user_id": user_id,
            "filename": "Alex_Rivera_Resume_2026.pdf",
            "file_path": f"resumes/{user_id}/alex_rivera_resume.pdf",
            "file_size": 248000,
            "parsed_text": resume_text,
            "extracted_data": {
                "full_name": "Alex Rivera",
                "email": demo_email,
                "phone": "+1 (555) 234-5678",
                "skills": profile_data["skills"],
                "education": profile_data["education"],
                "experience": profile_data["experience"],
                "projects": profile_data["projects"],
                "certifications": profile_data["certifications"],
            },
            "ats_score": ats_eval,
            "processing_status": "completed",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        res_res = resumes_col().insert_one(resume_doc)
        resume_id = str(res_res.inserted_id)

        # Index resume chunks
        r_chunks = chunk_resume_document(resume_id=resume_id, user_id=user_id, text=resume_text)
        index_resume_chunks(r_chunks)

        # 6. Seed Market Jobs
        connector = SeedMarketConnector()
        all_seed_jobs = connector.search_jobs("")
        job_ids = []

        for j in all_seed_jobs:
            fp = generate_job_fingerprint(j)
            j["fingerprint"] = fp
            existing_j = jobs_col().find_one({"fingerprint": fp})
            if not existing_j:
                res_j = jobs_col().insert_one(j)
                j_id = str(res_j.inserted_id)
                job_ids.append(j_id)
                # Chunk & index
                j_chunks = chunk_job_document(j_id, j)
                index_job_chunks(j_chunks)
            else:
                job_ids.append(str(existing_j["_id"]))

        # 7. Seed Sample Applications (Kanban)
        if job_ids:
            # Saved
            applications_col().update_one(
                {"user_id": user_id, "job_id": job_ids[0]},
                {"$set": {"status": "Saved", "notes": "Strong match on Django and MongoDB. Tailored cover letter drafted.", "next_action": "Review application requirements", "updated_at": datetime.now(timezone.utc).isoformat()}},
                upsert=True
            )
            # Applied
            if len(job_ids) > 1:
                applications_col().update_one(
                    {"user_id": user_id, "job_id": job_ids[1]},
                    {"$set": {"status": "Applied", "applied_date": "2026-08-25", "notes": "Applied via referral on company portal.", "next_action": "Follow up with hiring manager on Friday", "updated_at": datetime.now(timezone.utc).isoformat()}},
                    upsert=True
                )
            # Interview
            if len(job_ids) > 2:
                applications_col().update_one(
                    {"user_id": user_id, "job_id": job_ids[2]},
                    {"$set": {"status": "Interview", "applied_date": "2026-08-18", "interview_date": "2026-09-02", "notes": "Round 2 Technical Deep Dive on Agentic Workflows scheduled.", "next_action": "Review LangGraph state machine concepts", "updated_at": datetime.now(timezone.utc).isoformat()}},
                    upsert=True
                )

        self.stdout.write(self.style.SUCCESS("[SUCCESS] CareerPilot Demo Data seeded successfully!"))
