from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

urlpatterns = [
    path("register/", views.RegisterView.as_view(), name="auth-register"),
    path("login/", views.LoginView.as_view(), name="auth-login"),
    path("refresh/", TokenRefreshView.as_view(), name="auth-refresh"),
    path("logout/", views.LogoutView.as_view(), name="auth-logout"),
    path("me/", views.MeView.as_view(), name="auth-me"),
    path("profile/", views.ProfileUpdateView.as_view(), name="auth-profile"),
    path("onboarding/", views.OnboardingView.as_view(), name="auth-onboarding"),
    path("triggers/", views.UserTriggerListView.as_view(), name="auth-triggers"),
    path(
        "triggers/<int:pk>/",
        views.UserTriggerDetailView.as_view(),
        name="auth-trigger-detail",
    ),
]
