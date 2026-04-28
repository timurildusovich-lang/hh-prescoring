from __future__ import annotations

import os

from dotenv import load_dotenv


def load_env() -> None:
    load_dotenv(override=False)


def require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def get_openai_config() -> tuple[str, str]:
    load_env()
    api_key = require_env("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL") or "gpt-4.1-mini"
    return api_key, model

