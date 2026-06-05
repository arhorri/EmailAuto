"""profmail — CLI entry point for generating professor cold-emails."""

from __future__ import annotations

import argparse
import sys

from profmail import config
from profmail import loader
from profmail import output
from profmail import pipeline


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="profmail",
        description="Generate a personalised PhD cold-email in three AI stages.",
    )
    p.add_argument(
        "--inputs",
        default=config.INPUTS_DIR,
        metavar="DIR",
        help="Directory containing input .md files (default: %(default)s).",
    )
    p.add_argument(
        "--professor",
        default=None,
        metavar="FILE",
        help="Override path for professor.md (use a named file per professor).",
    )
    p.add_argument(
        "--no-humanize",
        action="store_true",
        help="Skip stage 3; output the stage 2 draft as the final email.",
    )
    p.add_argument(
        "--analyze-only",
        action="store_true",
        help="Run only stage 1 and print the fit analysis; do not draft an email.",
    )
    p.add_argument(
        "--verbose",
        action="store_true",
        help="Print intermediate stage outputs to stderr.",
    )
    return p


def _extract_fit_score_line(stage1: str) -> str:
    """Return the '## Fit Score: X/10' line from stage1, or a fallback."""
    for line in stage1.splitlines():
        if line.strip().startswith("## Fit Score"):
            return line.strip()
    return "## Fit Score: (not found)"


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    try:
        inputs = loader.load_inputs(args.inputs, args.professor)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        results = pipeline.run_pipeline(
            inputs,
            analyze_only=args.analyze_only,
            no_humanize=args.no_humanize,
            verbose=args.verbose,
        )
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        sys.exit(0)

    if args.analyze_only:
        print(results["stage1"])
        return

    filepath = output.save_output(results, inputs["professor"], config.OUTPUTS_DIR)
    print(_extract_fit_score_line(results["stage1"]))
    print()
    print(results["final"])
    print(f"Saved to: {filepath}", file=sys.stderr)


if __name__ == "__main__":
    main()
