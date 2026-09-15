from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from core.database import (
    jobs_col, resumes_col, profiles_col, conversations_col, agent_executions_col, serialize_doc, serialize_docs
)
from core.responses import APIResponse
from core.security import enforce_user_isolation
from agents.matching_agent import calculate_match_breakdown
from agents.skill_gap_agent import analyze_skill_gaps, simulate_skill_acquisition
from agents.resume_opt_agent import generate_resume_optimization_suggestions, tailor_resume_for_job
from agents.cover_letter_agent import generate_tailored_cover_letter, generate_outreach_messages
from agents.interview_prep_agent import generate_interview_preparation, evaluate_mock_interview_answer
from agents.career_assistant_agent import CareerAssistantAgent
from agents.orchestrator import WorkflowOrchestrator

class JobAnalysisAIView(APIView):
    """Executes deep AI analysis comparing candidate against a specific job."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.id
        job_id = request.data.get("job_id")
        if not job_id:
            return APIResponse.error("job_id is required.")

        job = jobs_col().find_one({"_id": job_id}) or jobs_col().find_one({"id": job_id}) or jobs_col().find_one({"external_id": job_id})
        if not job:
            return APIResponse.error("Job posting not found.", status_code=status.HTTP_404_NOT_FOUND)

        profile = profiles_col().find_one({"user_id": user_id}) or {}
        match_analysis = calculate_match_breakdown(profile, job)
        gaps = analyze_skill_gaps(
            profile.get("skills", []),
            job.get("required_skills", []),
            job.get("preferred_skills", [])
        )

        return APIResponse.success(data={
            "match_analysis": match_analysis,
            "skill_gaps": gaps,
            "job": serialize_doc(job),
        })

class ResumeOptimizationAIView(APIView):
    """Generates ATS resume improvement recommendations for a specific target job."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.id
        job_id = request.data.get("job_id")
        if not job_id:
            return APIResponse.error("job_id is required.")

        suggestions = generate_resume_optimization_suggestions(user_id=user_id, job_id=job_id)
        return APIResponse.success(data=suggestions)

class ResumeTailorAIView(APIView):
    """Generates an AI-tailored resume draft with side-by-side diff and projected ATS score delta."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.id
        job_id = request.data.get("job_id")
        resume_id = request.data.get("resume_id")
        if not job_id:
            return APIResponse.error("job_id is required.")

        tailored_data = tailor_resume_for_job(user_id=user_id, job_id=job_id, resume_id=resume_id)
        return APIResponse.success(data=tailored_data)

class CoverLetterAIView(APIView):
    """Generates a tailored, grounded cover letter for the candidate."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.id
        job_id = request.data.get("job_id")
        tone = request.data.get("tone", "Professional & Confident")
        if not job_id:
            return APIResponse.error("job_id is required.")

        letter_data = generate_tailored_cover_letter(user_id=user_id, job_id=job_id, tone=tone)
        return APIResponse.success(data=letter_data)

class OutreachGeneratorAIView(APIView):
    """Generates targeted LinkedIn InMail, Hiring Manager Pitch, and Referral Request notes."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.id
        job_id = request.data.get("job_id")
        if not job_id:
            return APIResponse.error("job_id is required.")

        outreach_data = generate_outreach_messages(user_id=user_id, job_id=job_id)
        return APIResponse.success(data=outreach_data)

class InterviewPrepAIView(APIView):
    """Generates job-specific technical, behavioral, and project interview questions."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.id
        job_id = request.data.get("job_id")
        if not job_id:
            return APIResponse.error("job_id is required.")

        prep_data = generate_interview_preparation(user_id=user_id, job_id=job_id)
        return APIResponse.success(data=prep_data)

class MockInterviewEvaluateAIView(APIView):
    """Real-time scoring and feedback for candidate's mock interview answers."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.id
        job_id = request.data.get("job_id")
        question = request.data.get("question", "").strip()
        answer = request.data.get("answer", "").strip()
        q_type = request.data.get("question_type", "technical")

        if not job_id or not question or not answer:
            return APIResponse.error("job_id, question, and answer are required.")

        eval_result = evaluate_mock_interview_answer(
            user_id=user_id,
            job_id=job_id,
            question=question,
            answer=answer,
            question_type=q_type
        )
        return APIResponse.success(data=eval_result)

class SkillSimulationAIView(APIView):
    """Simulates the acquisition of candidate-selected skills and projects market readiness delta."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.id
        added_skills = request.data.get("added_skills", [])
        if not isinstance(added_skills, list):
            return APIResponse.error("added_skills must be a list of skill names.")

        sim_result = simulate_skill_acquisition(user_id=user_id, added_skills=added_skills)
        return APIResponse.success(data=sim_result)

class CareerChatAIView(APIView):
    """Conversational AI Career Assistant endpoint."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user_id = request.user.id
        message = request.data.get("message", "").strip()
        conversation_id = request.data.get("conversation_id")

        if not message:
            return APIResponse.error("Message content cannot be empty.")

        chat_response = CareerAssistantAgent.handle_message(
            user_id=user_id,
            message=message,
            conversation_id=conversation_id
        )
        return APIResponse.success(data=chat_response)

class ConversationListView(APIView):
    """Retrieves all conversation sessions for the authenticated user."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        convs = list(conversations_col().find({"user_id": user_id}).sort("updated_at", -1))
        return APIResponse.success(data=serialize_docs(convs))

class ConversationDetailView(APIView):
    """Retrieves a specific conversation with all turns and grounding sources."""
    permission_classes = [IsAuthenticated]

    def get(self, request, conversation_id):
        user_id = request.user.id
        conv = conversations_col().find_one({"_id": conversation_id, "user_id": user_id})
        if not conv:
            return APIResponse.error("Conversation not found.", status_code=status.HTTP_404_NOT_FOUND)
        return APIResponse.success(data=serialize_doc(conv))

class AgentExecutionsAuditView(APIView):
    """Audits agent execution history and telemetry metrics."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user_id = request.user.id
        logs = list(agent_executions_col().find({"user_id": user_id}).sort("created_at", -1).limit(50))
        return APIResponse.success(data=serialize_docs(logs))
