from django.urls import path

from . import views

urlpatterns = [
    path("entries/", views.MealEntryListView.as_view(), name="diary-entries"),
    path(
        "entries/<int:pk>/",
        views.MealEntryDetailView.as_view(),
        name="diary-entry-detail",
    ),
    path("summary/", views.DailySummaryView.as_view(), name="diary-summary-daily"),
    path("summary/week/", views.WeeklySummaryView.as_view(), name="diary-summary-week"),
    path("health/", views.DailyHealthView.as_view(), name="diary-health-daily"),
    path("health/week/", views.WeeklyHealthView.as_view(), name="diary-health-week"),
]
