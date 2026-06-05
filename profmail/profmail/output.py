"""Handles writing pipeline results to the outputs directory."""

from __future__ import annotations

import os
import re
from datetime import datetime


def save_output(
    results: dict[str, str],
    professor_text: str,
    outputs_dir: str,
) -> str:
    """Save pipeline results to a markdown file in outputs_dir.

    Args:
        results: Dict returned by ``pipeline.run_pipeline()``.
        professor_text: Raw content of the professor input file (used to
            extract the professor's last name for the filename).
        outputs_dir: Directory to write into; created if absent.

    Returns:
        Full path of the written file.
    """
    lastname = _extract_lastname(professor_text)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{lastname}_{timestamp}.md"

    os.makedirs(outputs_dir, exist_ok=True)
    filepath = os.path.join(outputs_dir, filename)

    date_str = datetime.now().strftime("%Y-%m-%d")
    final_email = results.get("stage3") or results.get("final", "")

    content = f"""\
# Email to Prof. {lastname} — {date_str}

## Fit Analysis & Score
{results["stage1"]}

## Draft (pre-humanize)
{results["stage2"]}

## Final Email
{final_email}
"""

    with open(filepath, "w", encoding="utf-8") as fh:
        fh.write(content)

    return filepath


def _extract_lastname(professor_text: str) -> str:
    """Return the last word of the first name-like line under ## Profile."""
    in_profile = False
    for line in professor_text.splitlines():
        stripped = line.strip()
        if re.match(r"^##\s*Profile", stripped, re.IGNORECASE):
            in_profile = True
            continue
        if in_profile:
            # Stop at the next section header
            if stripped.startswith("#"):
                break
            # Skip blank lines and comment lines
            if not stripped or stripped.startswith("#"):
                continue
            # First substantive line — take the last word as last name
            words = stripped.split()
            if words:
                return words[-1].rstrip(".,;:")
    return "unknown"
