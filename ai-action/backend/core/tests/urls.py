"""Test-only routes, used via @pytest.mark.urls("core.tests.urls")."""

from django.contrib.auth.models import Group
from django.urls import include, path
from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response


class EchoSerializer(serializers.Serializer):
    text = serializers.ChoiceField(choices=["calm", "busy"])
    email = serializers.EmailField(required=False)


class TagsSerializer(serializers.Serializer):
    tags = serializers.MultipleChoiceField(choices=["calm", "busy"])


class FilterSerializer(serializers.Serializer):
    mood = serializers.ChoiceField(choices=["calm", "busy"])


def _public(methods: list[str]):  # type: ignore[no-untyped-def]
    def wrap(view):  # type: ignore[no-untyped-def]
        return api_view(methods)(authentication_classes([])(permission_classes([AllowAny])(view)))

    return wrap


@_public(["POST"])
def accepts_body(request: Request) -> Response:
    return Response({"ok": True})


@_public(["POST"])
def validates_body(request: Request) -> Response:
    EchoSerializer(data=request.data).is_valid(raise_exception=True)
    return Response({"ok": True})


@_public(["POST"])
def validates_tags(request: Request) -> Response:
    TagsSerializer(data=request.data).is_valid(raise_exception=True)
    return Response({"ok": True})


@_public(["GET"])
def validates_query(request: Request) -> Response:
    FilterSerializer(data=request.query_params).is_valid(raise_exception=True)
    return Response({"ok": True})


@_public(["GET", "POST"])
def boom(request: Request) -> Response:
    raise RuntimeError("-".join(["boom", "detail"]))  # runtime value, not in source frames


@_public(["POST"])
def writes_then_boom(request: Request) -> Response:
    Group.objects.create(name="half-done-write")
    raise RuntimeError("-".join(["boom", "detail"]))


urlpatterns = [
    path("api/v1/test/accepts-body", accepts_body),
    path("api/v1/test/validates-body", validates_body),
    path("api/v1/test/validates-tags", validates_tags),
    path("api/v1/test/validates-query", validates_query),
    path("api/v1/test/boom", boom),
    path("api/v1/test/writes-then-boom", writes_then_boom),
    path("", include("config.urls")),
]
