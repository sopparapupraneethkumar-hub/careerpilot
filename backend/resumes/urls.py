from django.urls import path
from resumes.views import (
    ResumeUploadView, ResumeListView, ResumeDetailView, ResumeSyncToProfileView, ResumeJobFitAnalysisView
)

urlpatterns = [
    path('upload/', ResumeUploadView.as_view(), name='resume-upload'),
    path('fit-analysis/', ResumeJobFitAnalysisView.as_view(), name='resume-fit-analysis'),
    path('', ResumeListView.as_view(), name='resume-list'),
    path('<str:resume_id>/', ResumeDetailView.as_view(), name='resume-detail'),
    path('<str:resume_id>/sync-to-profile/', ResumeSyncToProfileView.as_view(), name='resume-sync-profile'),
]

