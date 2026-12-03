from django.conf import settings
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.exceptions import NotFound
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthSerializer(serializers.Serializer):
    status = serializers.CharField()
    version = serializers.CharField()


class HealthView(APIView):
    """Liveness check. Public, no data. T-002 adds DB, detector and Gemini-breaker checks."""

    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(responses=HealthSerializer, auth=[])
    def get(self, request: Request) -> Response:
        # ponytail: version from env GIT_SHA; set by host build in T-002
        return Response({"status": "ok", "version": settings.GIT_SHA})


@extend_schema(exclude=True)
@api_view(["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"])
@authentication_classes([])
@permission_classes([AllowAny])
def api_not_found(request: Request, path: str = "") -> Response:
    """Catch-all for unknown /api/ paths so they get the JSON envelope, never Django's HTML 404
    (which DEBUG=True would otherwise show)."""
    raise NotFound()
