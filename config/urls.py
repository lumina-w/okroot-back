from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("apps.users.urls")),
    path("api/scanner/", include("apps.scanner.urls")),
    path("api/diary/", include("apps.diary.urls")),
    path("api/recipes/", include("apps.recipes.urls")),
    path("api/insights/", include("apps.insights.urls")),
]
