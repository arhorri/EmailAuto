"""Orchestrates the full three-stage email-generation pipeline."""

from __future__ import annotations

import sys

from profmail.llm import call_llm
from profmail.prompts import (
    STAGE1_SYSTEM,
    STAGE1_USER,
    STAGE2_SYSTEM,
    STAGE2_USER,
    STAGE3_SYSTEM,
    STAGE3_USER,
)


def run_stage1(inputs: dict[str, str]) -> str:
    """Analyze student-professor fit and produce fit score + detailed breakdown."""
    user_prompt = STAGE1_USER.format(
        about_me=inputs["about_me"],
        cv=inputs["cv"],
        professor=inputs["professor"],
    )
    return call_llm(STAGE1_SYSTEM, user_prompt, temperature=0.3)


def run_stage2(inputs: dict[str, str], stage1_output: str) -> str:
    """Draft the PhD inquiry email based on fit analysis."""
    user_prompt = STAGE2_USER.format(
        email_template=inputs["email_template"],
        stage1_output=stage1_output,
        professor=inputs["professor"],
        tips=inputs["tips"],
    )
    return call_llm(STAGE2_SYSTEM, user_prompt, temperature=0.7)


def run_stage3(stage2_output: str) -> str:
    """Remove AI tells from the drafted email."""
    user_prompt = STAGE3_USER.format(stage2_output=stage2_output)
    return call_llm(STAGE3_SYSTEM, user_prompt, temperature=0.7)


def run_pipeline(
    inputs: dict[str, str],
    analyze_only: bool = False,
    no_humanize: bool = False,
    verbose: bool = False,
) -> dict[str, str]:
    """Run the full 3-stage pipeline.

    Args:
        inputs: Dict returned by ``loader.load_inputs()``.
        analyze_only: Stop after stage 1 and return the fit analysis only.
        no_humanize: Skip stage 3; use the stage 2 draft as the final output.
        verbose: Print each stage's output to stderr as it completes.

    Returns:
        Dict with keys ``stage1``, ``stage2``, ``stage3``, ``final``.
        Skipped stages are stored as empty strings.
    """
    stage1 = run_stage1(inputs)
    if verbose:
        print("--- STAGE 1: FIT ANALYSIS ---", file=sys.stderr)
        print(stage1, file=sys.stderr)

    if analyze_only:
        return {"stage1": stage1, "stage2": "", "stage3": "", "final": ""}

    stage2 = run_stage2(inputs, stage1)
    if verbose:
        print("--- STAGE 2: DRAFT EMAIL ---", file=sys.stderr)
        print(stage2, file=sys.stderr)

    if no_humanize:
        return {"stage1": stage1, "stage2": stage2, "stage3": "", "final": stage2}

    stage3 = run_stage3(stage2)
    if verbose:
        print("--- STAGE 3: HUMANIZED ---", file=sys.stderr)
        print(stage3, file=sys.stderr)

    return {"stage1": stage1, "stage2": stage2, "stage3": stage3, "final": stage3}
