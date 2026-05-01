from django.urls import path

from . import views

urlpatterns = [
    path("analyze/", views.ScanAnalyzeView.as_view(), name="scanner-analyze"),
    path("history/", views.ScanHistoryView.as_view(), name="scanner-history"),
]
