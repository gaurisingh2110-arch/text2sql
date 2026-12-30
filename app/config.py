"""All settings come from .env, so no secrets live in the code."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def get(name: str, default: str = "") -> str:
    return os.getenv(name, "").strip() or default


def require(name: str) -> str:
    value = get(name)
    if not value:
        raise RuntimeError(f"{name} is missing from .env")
    return value
