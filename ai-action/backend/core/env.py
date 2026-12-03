import os

from django.core.exceptions import ImproperlyConfigured


def require(name: str) -> str:
    """Return a required env var, or fail fast naming the variable (never its value)."""
    value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"Missing required env var {name}")
    return value


def csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]
