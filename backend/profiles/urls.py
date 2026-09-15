from django.urls import path
from profiles.views import ProfileView, PreferencesView, SkillsTaxonomyView

urlpatterns = [
    path('profile/', ProfileView.as_view(), name='candidate-profile'),
    path('preferences/', PreferencesView.as_view(), name='career-preferences'),
    path('skills/taxonomy/', SkillsTaxonomyView.as_view(), name='skills-taxonomy'),
]
