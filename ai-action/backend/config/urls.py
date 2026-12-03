from django.conf import settings
from django.urls import include, path, re_path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

from core.views import api_not_found

urlpatterns = [
    path("api/v1/", include("core.urls")),
    # Public: the schema holds no data. Swagger UI is dev-only.
    path("api/v1/schema/", SpectacularAPIView.as_view(), name="schema"),
]

if settings.DEBUG:
    urlpatterns.append(
        path("api/v1/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs")
    )

# Must stay last: unknown /api/ paths return the 404 envelope.
urlpatterns.append(re_path(r"^api/(?P<path>.*)$", api_not_found))
