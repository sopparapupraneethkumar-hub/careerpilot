from django.urls import path
from jobs.views import (
    JobListView, JobDetailView, JobSearchView, JobManualImportView, JobUrlImportView, SaveJobView, JobComparisonView
)

urlpatterns = [
    path('', JobListView.as_view(), name='job-list'),
    path('search/', JobSearchView.as_view(), name='job-search'),
    path('import/', JobManualImportView.as_view(), name='job-manual-import'),
    path('from-url/', JobUrlImportView.as_view(), name='job-url-import'),
    path('compare/', JobComparisonView.as_view(), name='job-compare'),
    path('<str:job_id>/', JobDetailView.as_view(), name='job-detail'),
    path('<str:job_id>/save/', SaveJobView.as_view(), name='job-save'),
]

