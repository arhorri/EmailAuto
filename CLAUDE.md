# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

`profmail` — a CLI tool (with an optional FastAPI web UI) that generates personalised PhD cold-emails to professors using a three-stage OpenAI pipeline: fit analysis → email draft → humanisation pass.

All runnable code lives under `profmail/`. The repo root is just a container; the virtual environment is at `.venv/` (or conda env `EmailAuto`).

## Commands

Run everything from inside `profmail/` where `profmail.py` and `.env` live.

```bash
cd profmail

# Install dependencies
pip install -r requirements.txt

# Copy and fill in your API key
cp .env.example .env
# Set OPENAI_API_KEY in .env

# Copy example inputs, then fill them in
for f in inputs/*.md.example; do cp "$f" "${f%.example}"; done

# Run the full pipeline (analyze → draft → humanize → save)
python profmail.py

# Analyze fit only (no email drafted)
python profmail.py --analyze-only

# Skip humanize pass
python profmail.py --no-humanize --verbose

# Use a named professor file
python profmail.py --professor ./inputs/prof_smith.md

# Start the FastAPI web server (preferred: uses start scripts)
./start.sh          # Mac/Linux — serves at http://localhost:8000
start.bat           # Windows
# Or manually:
python server.py    # or: uvicorn server:app --reload --port 8000
```

No test suite or linter is configured yet.

## Architecture

### Three-stage pipeline (`profmail/profmail/pipeline.py`)

Each stage calls `call_llm()` from `profmail/profmail/llm.py`, which wraps OpenAI chat completions with 3-attempt exponential backoff.

| Stage | Temperature | Purpose |
|---|---|---|
| 1 — fit analysis | 0.3 | Scores student–professor research overlap (1–10) with a detailed breakdown |
| 2 — email draft  | 0.7 | Writes the cold-email using the fit analysis and the student's voice sample |
| 3 — humanize     | 0.7 | Strips AI-generated tells from the stage-2 draft |

### Key files

Paths are relative to `profmail/` (the working directory). The Python package is `profmail/profmail/` (double-nested: outer dir = working dir, inner dir = package).

- **`profmail/prompts.py`** — all prompt templates as `STAGE{N}_SYSTEM` / `STAGE{N}_USER` constants; the primary tuning surface.
- **`profmail/llm.py`** — single `call_llm(system, user, temperature)` function; the `# SWAP POINT` comment marks where to replace the OpenAI client with Anthropic's SDK.
- **`profmail/config.py`** — reads `OPENAI_API_KEY`, `OPENAI_MODEL` (default `gpt-4o`), `INPUTS_DIR`, `OUTPUTS_DIR` from `.env`. Raises `EnvironmentError` at import if the key is missing.
- **`profmail/loader.py`** — reads the five input `.md` files; raises `FileNotFoundError` if required ones are absent/empty. `tips.md` is optional.
- **`profmail/output.py`** — saves results to `outputs/{lastname}_{timestamp}.md`; extracts lastname from the first substantive line under `## Profile` in `professor.md`.
- **`server.py`** — FastAPI wrapper around the same pipeline; imports `pipeline` lazily inside endpoints to avoid crashing on startup when `OPENAI_API_KEY` is missing. Exposes `/api/generate`, `/api/save-inputs`, `/api/load-inputs`, `/api/outputs`. Mounts `static/` as the frontend if the directory exists.

### Inputs (all Markdown files in `inputs/`)

| File | Required | Frequency |
|---|---|---|
| `about_me.md` | yes | Set once |
| `cv.md` | yes | Set once |
| `email_template.md` | yes | Set once — paste 1-2 real emails you've written; the model mirrors your voice from this |
| `professor.md` | yes | Per professor |
| `tips.md` | no | Per professor |

The `## My Reaction` section in `professor.md` is the most important input for output quality. The `## Profile` section must be present for the output filename to include the professor's last name (otherwise it defaults to `unknown`).

### Stdout contract

The first line of stdout is always `## Fit Score: X/10`, followed by a blank line, then the final email. Intermediate verbose output goes to stderr so piping works cleanly.

## Switching to Anthropic Claude

Install `anthropic`, add `ANTHROPIC_API_KEY` to `.env`, then replace the client block in `profmail/profmail/llm.py` at the `# SWAP POINT` comment per the instructions in `README.md`.
