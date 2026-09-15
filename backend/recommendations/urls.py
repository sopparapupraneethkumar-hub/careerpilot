from django.urls import path
from recommendations.views import RecommendationListView, JobMatchScoreView

urlpatterns = [
    path('', RecommendationListView.as_view(), name='recommendation-list'),
    path('jobs/<str:job_id>/match/', JobMatchScoreView.as_view(), name='job-match-score'),
]
