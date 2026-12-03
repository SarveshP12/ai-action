"""Production. Every secret is required: startup fails naming the missing variable."""

import dj_database_url

from core.env import csv, require

from .base import *  # noqa: F403

DEBUG = False
SECRET_KEY = require("SECRET_KEY")
DATABASES = {
    "default": dj_database_url.parse(
        require("DATABASE_URL"), conn_max_age=60, conn_health_checks=True
    )
}
DATABASES["default"]["ATOMIC_REQUESTS"] = True
ALLOWED_HOSTS = csv(require("ALLOWED_HOSTS"))
CORS_ALLOWED_ORIGINS = csv(require("CORS_ALLOWED_ORIGINS"))
CSRF_TRUSTED_ORIGINS = csv(require("CSRF_TRUSTED_ORIGINS"))

SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
