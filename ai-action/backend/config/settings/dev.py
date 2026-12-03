"""Local development. Reads backend/.env (copied from .env.example) if present."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env before base.py reads os.environ.
load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")

from core.env import csv  # noqa: E402

from .base import *  # noqa: E402, F403
from .base import SECRET_KEY  # noqa: E402

DEBUG = True
SECRET_KEY = SECRET_KEY or "dev-insecure-not-for-prod"  # noqa: S105
ALLOWED_HOSTS = csv(os.environ.get("ALLOWED_HOSTS", "localhost,127.0.0.1")) + ["testserver"]
CORS_ALLOWED_ORIGINS = ["http://localhost:3000"]
