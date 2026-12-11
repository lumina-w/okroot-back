from django.urls import path

from . import views

urlpatterns = [
    path("batch/", views.BatchSyncView.as_view(), name="sync-batch"),
]
