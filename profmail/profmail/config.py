"""Environment-based configuration for profmail."""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()

_raw_api_key = os.getenv("OPENAI_API_KEY", "")
if not _raw_api_key:
    raise EnvironmentError(
        "OPENAI_API_KEY is not set. "
        "Copy .env.example to .env and add your key."
    )

OPENAI_API_KEY: str = _raw_api_key
OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o")
INPUTS_DIR: str = os.getenv("INPUTS_DIR", "./inputs")
OUTPUTS_DIR: str = os.getenv("OUTPUTS_DIR", "./outputs")

GMAIL_ADDRESS: str = os.getenv("GMAIL_ADDRESS", "")
GMAIL_APP_PASSWORD: str = os.getenv("GMAIL_APP_PASSWORD", "")
