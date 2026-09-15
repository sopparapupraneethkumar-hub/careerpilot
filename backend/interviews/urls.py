from django.urls import path
from interviews.views import InterviewPreparationView, InterviewPracticeProgressView

urlpatterns = [
    path('jobs/<str:job_id>/', InterviewPreparationView.as_view(), name='interview-prep'),
    path('jobs/<str:job_id>/progress/', InterviewPracticeProgressView.as_view(), name='interview-progress'),
]
