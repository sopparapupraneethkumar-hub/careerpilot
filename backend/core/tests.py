import json
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from core.database import users_col, profiles_col, jobs_col, resumes_col, applications_col
from core.security import hash_password, generate_jwt_token
from agents.matching_agent import calculate_match_breakdown
from agents.skill_gap_agent import analyze_skill_gaps
from agents.recommendation_agent import generate_personalized_recommendations
from resumes.parsers import calculate_ats_score, extract_candidate_entities

class CareerPilotTestSuite(TestCase):
    def setUp(self):
        self.client = APIClient()

        # Clean up any previous test accounts & test jobs
        users_col().delete_many({"email": {"$in": [
            "testuser_a@careerpilot.io", "testuser_b@careerpilot.io", "new.candidate@example.com"
        ]}})
        jobs_col().delete_many({"company": "TechCorp AI"})

        # Seed Test User A
        self.user_a_email = "testuser_a@careerpilot.io"
        user_a_doc = {
            "name": "Test Candidate A",
            "email": self.user_a_email,
            "password_hash": hash_password("testpass123"),
            "role": "candidate",
        }
        res_a = users_col().insert_one(user_a_doc)
        self.user_a_id = str(res_a.inserted_id)
        self.token_a = generate_jwt_token(self.user_a_id, self.user_a_email)

        # Profile A
        profiles_col().delete_many({"user_id": self.user_a_id})
        profiles_col().insert_one({
            "user_id": self.user_a_id,
            "full_name": "Test Candidate A",
            "email": self.user_a_email,
            "skills": ["Python", "Django", "MongoDB", "Docker", "REST APIs"],
            "years_of_experience": 3.0,
            "title": "Backend Python Developer",
            "location": "Remote",
        })

        # Seed Test User B (for user isolation tests)
        self.user_b_email = "testuser_b@careerpilot.io"
        user_b_doc = {
            "name": "Test Candidate B",
            "email": self.user_b_email,
            "password_hash": hash_password("testpass123"),
            "role": "candidate",
        }
        res_b = users_col().insert_one(user_b_doc)
        self.user_b_id = str(res_b.inserted_id)
        self.token_b = generate_jwt_token(self.user_b_id, self.user_b_email)

        # Seed Test Job
        self.test_job = {
            "title": "Python Backend Engineer",
            "company": "TechCorp AI",
            "location": "Remote",
            "experience": "2-4 years",
            "required_skills": ["Python", "Django", "MongoDB", "Docker", "AWS"],
            "preferred_skills": ["FastAPI", "Redis"],
            "responsibilities": ["Build scalable APIs in Django", "Manage MongoDB databases"],
            "description": "Seeking Python Backend Engineer proficient in Django, MongoDB, Docker, and AWS.",
        }
        res_j = jobs_col().insert_one(self.test_job)
        self.test_job_id = str(res_j.inserted_id)

    def test_01_health_check(self):
        resp = self.client.get('/api/health/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['data']['status'], 'healthy')

    def test_02_register_and_login_flow(self):
        # Register new user
        reg_payload = {
            "name": "New Candidate",
            "email": "new.candidate@example.com",
            "password": "securepassword123",
            "confirm_password": "securepassword123",
        }
        reg_resp = self.client.post('/api/auth/register/', reg_payload, format='json')
        self.assertEqual(reg_resp.status_code, status.HTTP_201_CREATED)
        self.assertIn("token", reg_resp.json()["data"])

        # Login
        login_payload = {
            "email": "new.candidate@example.com",
            "password": "securepassword123"
        }
        login_resp = self.client.post('/api/auth/login/', login_payload, format='json')
        self.assertEqual(login_resp.status_code, status.HTTP_200_OK)
        self.assertIn("token", login_resp.json()["data"])

    def test_03_profile_crud_and_user_isolation(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token_a}')
        
        # Get own profile
        resp = self.client.get('/api/profile/')
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.json()['data']['full_name'], 'Test Candidate A')

        # Update own profile
        patch_resp = self.client.patch('/api/profile/', {"title": "Senior Python Architect"}, format='json')
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.json()['data']['title'], 'Senior Python Architect')

    def test_04_matching_agent_deterministic_formula(self):
        profile = {
            "skills": ["Python", "Django", "Docker"],
            "years_of_experience": 3.0,
            "title": "Python Developer",
            "location": "Remote",
        }
        job = {
            "title": "Python Backend Engineer",
            "required_skills": ["Python", "Django", "Docker", "AWS"],
            "experience": "2-4 years",
            "location": "Remote",
            "salary": "$120k",
            "description": "Python Django backend engineer position.",
        }
        match_breakdown = calculate_match_breakdown(profile, job)
        self.assertIn("overall_score", match_breakdown)
        self.assertIn("scores", match_breakdown)
        self.assertIn("why_match", match_breakdown)
        self.assertIn("can_i_apply", match_breakdown)
        self.assertIn("should_i_apply", match_breakdown)
        self.assertGreaterEqual(match_breakdown["overall_score"], 70)
        self.assertIn("AWS", match_breakdown["missing_skills"])

    def test_05_skill_gap_agent_classification(self):
        res = analyze_skill_gaps(candidate_skills=["Python", "Django"], required_skills=["Python", "Django", "AWS", "Kubernetes"])
        gaps = res["gaps"]
        self.assertEqual(len(gaps), 2)
        gap_names = [g["skill"] for g in gaps]
        self.assertIn("AWS", gap_names)
        self.assertIn("Kubernetes", gap_names)
        self.assertIn("learning_roadmap", gaps[0])

    def test_06_recommendation_agent_ranking(self):
        profile = {"skills": ["Python", "Django", "MongoDB", "Docker"], "years_of_experience": 3, "title": "Python Developer", "location": "Remote"}
        preferences = {"preferred_roles": ["Python Developer"], "work_preference": "Remote", "preferred_locations": ["Remote"]}
        jobs = [self.test_job]
        recs = generate_personalized_recommendations(profile, preferences, jobs)
        self.assertGreater(len(recs), 0)
        self.assertIn("priority", recs[0])
        self.assertIn("recommendation_reason", recs[0])

    def test_07_ats_scoring_engine(self):
        sample_resume_text = """
        ALEX RIVERA
        Email: alex.rivera@example.com | Phone: 555-0199 | Location: San Francisco, CA
        
        PROFESSIONAL SUMMARY
        Experienced Python developer specializing in Django, MongoDB, Docker, REST APIs, and AWS with 5 years experience.
        
        WORK EXPERIENCE
        Senior Backend Engineer - Vortex Solutions (2021 - Present)
        - Designed and implemented high-throughput REST APIs handling 50,000+ daily requests.
        - Built and optimized MongoDB aggregation pipelines reducing latency by 42%.
        
        TECHNICAL SKILLS
        Python, Django, MongoDB, Docker, AWS, Git, REST APIs, PostgreSQL.
        
        EDUCATION
        B.S. Computer Science - University of California
        """
        entities = extract_candidate_entities(sample_resume_text)
        self.assertIn("Python", entities["skills"])
        self.assertIn("Django", entities["skills"])

        ats = calculate_ats_score(sample_resume_text, entities)
        self.assertGreaterEqual(ats["overall_score"], 50)
        self.assertIn("breakdown", ats)

    def test_08_applications_kanban_lifecycle(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token_a}')
        
        # Create application
        create_resp = self.client.post('/api/applications/', {
            "job_id": self.test_job_id,
            "status": "Saved",
            "notes": "Interested in their distributed system architecture."
        }, format='json')
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        app_id = create_resp.json()['data']['id']

        # Transition to Interview stage
        patch_resp = self.client.patch(f'/api/applications/{app_id}/', {
            "status": "Interview",
            "interview_date": "2026-09-15"
        }, format='json')
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.json()['data']['status'], 'Interview')

    def test_09_ai_career_chat_multi_turn(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token_a}')
        chat_resp = self.client.post('/api/ai/career-chat/', {
            "message": "Find Python backend jobs that match my profile."
        }, format='json')
        self.assertEqual(chat_resp.status_code, status.HTTP_200_OK)
        data = chat_resp.json()['data']
        self.assertIn("message", data)
        self.assertIn("tools_executed", data)

    def test_10_dashboard_and_briefing_endpoints(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token_a}')
        
        # Stats
        stats_resp = self.client.get('/api/dashboard/stats/')
        self.assertEqual(stats_resp.status_code, status.HTTP_200_OK)
        self.assertIn("kpi", stats_resp.json()['data'])

        # Daily Briefing
        briefing_resp = self.client.get('/api/dashboard/daily-briefing/')
        self.assertEqual(briefing_resp.status_code, status.HTTP_200_OK)
        self.assertIn("recommended_action", briefing_resp.json()['data'])

        # Career Readiness
        readiness_resp = self.client.get('/api/dashboard/career-readiness/')
        self.assertEqual(readiness_resp.status_code, status.HTTP_200_OK)
        self.assertIn("readiness_score", readiness_resp.json()['data'])
