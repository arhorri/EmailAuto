"""OpenAI API wrapper for email generation."""

from __future__ import annotations

import time

import openai

from profmail import config

_MAX_ATTEMPTS = 3
_BACKOFF_DELAYS = [1, 2, 4]  # seconds; index i used after attempt i


def call_llm(system: str, user: str, temperature: float = 0.7) -> str:
    """Send *system* and *user* messages to the OpenAI chat completions endpoint.

    Retries up to ``_MAX_ATTEMPTS`` times with exponential backoff on transient
    API errors.

    Returns:
        The assistant reply text, stripped of surrounding whitespace.

    Raises:
        RuntimeError: If all attempts fail.
    """
    # SWAP POINT: replace OpenAI client with Anthropic SDK here
    client = openai.OpenAI(api_key=config.OPENAI_API_KEY)

    last_error: Exception | None = None

    for attempt in range(_MAX_ATTEMPTS):
        try:
            response = client.chat.completions.create(
                model=config.OPENAI_MODEL,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            )
            return response.choices[0].message.content.strip()
        except (
            openai.APIConnectionError,
            openai.RateLimitError,
            openai.APIError,
        ) as exc:
            last_error = exc
            if attempt < _MAX_ATTEMPTS - 1:
                time.sleep(_BACKOFF_DELAYS[attempt])

    raise RuntimeError(
        f"LLM API call failed after {_MAX_ATTEMPTS} attempts: {last_error}"
    )
