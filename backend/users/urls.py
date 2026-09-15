from django.urls import path
from users.views import (
    RegisterView, LoginView, MeView, LogoutView, HealthCheckView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='auth-register'),
    path('login/', LoginView.as_view(), name='auth-login'),
    path('me/', MeView.as_view(), name='auth-me'),
    path('logout/', LogoutView.as_view(), name='auth-logout'),
    path('health/', HealthCheckView.as_view(), name='system-health'),
]
