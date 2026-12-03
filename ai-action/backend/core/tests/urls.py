"""Test-only routes, used via @pytest.mark.urls("core.tests.urls")."""

from django.urls import include, path
from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response


class EchoSerializer(serializers.Serializer):
    text = serializers.ChoiceField(choices=["calm", "busy"])
    email = serializers.EmailField(required=False)


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def accepts_body(request: Request) -> Response:
    return Response({"ok": True})


@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def validates_body(request: Request) -> Response:
    EchoSerializer(data=request.data).is_valid(raise_exception=True)
    return Response({"ok": True})


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def boom(request: Request) -> Response:
    raise RuntimeError("boom")


urlpatterns = [
    path("api/v1/test/accepts-body", accepts_body),
    path("api/v1/test/validates-body", validates_body),
    path("api/v1/test/boom", boom),
    path("", include("config.urls")),
]
