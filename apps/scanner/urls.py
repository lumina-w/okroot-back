from django.urls import path

from . import views

urlpatterns = [
    path('scan/', views.ScanView.as_view(), name='scanner-scan'),
    path('history/', views.ScanHistoryView.as_view(), name='scanner-history'),
    path('<int:pk>/', views.ScanDetailView.as_view(), name='scanner-detail'),
]
