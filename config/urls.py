from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/schema/swagger/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/schema/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
    path("api/auth/", include("apps.users.urls")),
    path("api/scanner/", include("apps.scanner.urls")),
    path("api/diary/", include("apps.diary.urls")),
    path("api/recipes/", include("apps.recipes.urls")),
    path("api/insights/", include("apps.insights.urls")),
    path("api/market/", include("apps.market.urls")),
    path("api/payments/", include("apps.payments.urls")),
    path("api/sync/", include("apps.sync.urls")),
]

if settings.DEBUG:
    import debug_toolbar

    urlpatterns += [
        path("__debug__/", include(debug_toolbar.urls)),
    ]
