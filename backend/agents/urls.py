from django.urls import path
from agents.views import (
    JobAnalysisAIView, ResumeOptimizationAIView, ResumeTailorAIView,
    CoverLetterAIView, OutreachGeneratorAIView, InterviewPrepAIView,
    MockInterviewEvaluateAIView, SkillSimulationAIView,
    CareerChatAIView, ConversationListView, ConversationDetailView,
    AgentExecutionsAuditView
)

urlpatterns = [
    path('job-analysis/', JobAnalysisAIView.as_view(), name='ai-job-analysis'),
    path('resume-analysis/', ResumeOptimizationAIView.as_view(), name='ai-resume-analysis'),
    path('resume/tailor/', ResumeTailorAIView.as_view(), name='ai-resume-tailor'),
    path('cover-letter/', CoverLetterAIView.as_view(), name='ai-cover-letter'),
    path('outreach/generate/', OutreachGeneratorAIView.as_view(), name='ai-outreach-generate'),
    path('interview-prep/', InterviewPrepAIView.as_view(), name='ai-interview-prep'),
    path('interview/evaluate/', MockInterviewEvaluateAIView.as_view(), name='ai-interview-evaluate'),
    path('skill-gaps/simulate/', SkillSimulationAIView.as_view(), name='ai-skill-simulate'),
    path('career-chat/', CareerChatAIView.as_view(), name='ai-career-chat'),
    path('conversations/', ConversationListView.as_view(), name='ai-conversations'),
    path('conversations/<str:conversation_id>/', ConversationDetailView.as_view(), name='ai-conversation-detail'),
    path('audit-logs/', AgentExecutionsAuditView.as_view(), name='ai-audit-logs'),
]
