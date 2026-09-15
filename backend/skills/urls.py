from django.urls import path
from skills.views import SkillGapDashboardView, JobSpecificSkillGapView

urlpatterns = [
    path('', SkillGapDashboardView.as_view(), name='skill-gap-dashboard'),
    path('jobs/<str:job_id>/', JobSpecificSkillGapView.as_view(), name='job-skill-gaps'),
]
