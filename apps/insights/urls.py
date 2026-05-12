from django.urls import path

from . import views

urlpatterns = [
    path('weekly/', views.WeeklySummaryView.as_view(), name='insights-weekly'),
    path('streak/', views.StreakView.as_view(), name='insights-streak'),
    path('glycemic/', views.GlycemicView.as_view(), name='insights-glycemic'),
    path('water/', views.WaterLogView.as_view(), name='insights-water'),
]
