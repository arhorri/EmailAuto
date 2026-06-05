"""Loads and validates the five markdown input files."""

from __future__ import annotations

import os


def load_inputs(
    inputs_dir: str,
    professor_override: str | None = None,
) -> dict[str, str]:
    """Read the five input files and return their contents keyed by name.

    Args:
        inputs_dir: Directory that contains the input .md files.
        professor_override: If given, read professor info from this path instead
            of ``<inputs_dir>/professor.md``.

    Returns:
        Dict with keys ``about_me``, ``cv``, ``email_template``, ``professor``,
        ``tips``.

    Raises:
        FileNotFoundError: If any required file is absent or empty.
    """
    required: dict[str, str] = {
        "about_me": os.path.join(inputs_dir, "about_me.md"),
        "cv": os.path.join(inputs_dir, "cv.md"),
        "email_template": os.path.join(inputs_dir, "email_template.md"),
        "professor": (
            professor_override
            if professor_override is not None
            else os.path.join(inputs_dir, "professor.md")
        ),
    }
    optional: dict[str, str] = {
        "tips": os.path.join(inputs_dir, "tips.md"),
    }

    result: dict[str, str] = {}

    for key, path in required.items():
        if not os.path.isfile(path):
            raise FileNotFoundError(
                f"Required input file not found: '{path}'\n"
                f"Create it (see inputs/{key}.md.example for guidance)."
            )
        content = _read(path)
        if not content:
            raise FileNotFoundError(
                f"Required input file is empty: '{path}'"
            )
        result[key] = content

    for key, path in optional.items():
        try:
            content = _read(path)
        except OSError:
            content = ""
        result[key] = content

    return result


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read().strip()
