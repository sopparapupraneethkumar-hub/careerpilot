from django.urls import path, include
from users.views import HealthCheckView
from core.views import DashboardStatsView, DailyCareerBriefingView, CareerReadinessView

urlpatterns = [
    # Health check
    path('api/health/', HealthCheckView.as_view(), name='api-health'),

    # Authentication
    path('api/auth/', include('users.urls')),

    # Candidate Profile & Preferences
    path('api/', include('profiles.urls')),

    # Resumes
    path('api/resumes/', include('resumes.urls')),

    # Jobs
    path('api/jobs/', include('jobs.urls')),

    # Recommendations
    path('api/recommendations/', include('recommendations.urls')),

    # Skill Gaps
    path('api/skill-gaps/', include('skills.urls')),

    # Applications (Kanban & Tracker)
    path('api/applications/', include('applications.urls')),

    # Interview Preparation
    path('api/interviews/', include('interviews.urls')),

    # AI & Agents
    path('api/ai/', include('agents.urls')),

    # Dashboard & Telemetry
    path('api/dashboard/stats/', DashboardStatsView.as_view(), name='dashboard-stats'),
    path('api/dashboard/daily-briefing/', DailyCareerBriefingView.as_view(), name='dashboard-daily-briefing'),
    path('api/dashboard/career-readiness/', CareerReadinessView.as_view(), name='dashboard-career-readiness'),
]
