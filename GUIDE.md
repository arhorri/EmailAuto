# ProfMail — Quick Start Guide

## 1. First-time setup

```bash
# Activate the conda environment
conda activate EmailAuto 

cd profmail

# Install dependencies
pip install -r requirements.txt

# Add your OpenAI API key
cp .env.example .env
# Open .env and set OPENAI_API_KEY=sk-...
```

## 2. Fill in your inputs

Copy the example files and edit them:

```bash
for f in inputs/*.md.example; do cp "$f" "${f%.example}"; done
```

| File | What to put in it | How often |
|---|---|---|
| `inputs/about_me.md` | Your background, degree, research interests | Once |
| `inputs/cv.md` | Plain-text copy of your CV | Once |
| `inputs/email_template.md` | 1–2 real emails you've written (so the AI matches your voice) | Once |
| `inputs/professor.md` | Professor profile, recent papers, and your reaction | Per professor |
| `inputs/tips.md` | Must-mention bullet points (funding, start date, etc.) | Per professor |

## 3. Run the web UI (recommended)

```bash
cd profmail

# Mac / Linux
./start.sh

# Windows
start.bat
```

Then open **http://localhost:8000** in your browser.

## 4. Run the CLI

```bash
cd profmail

# Full pipeline: analyze fit → draft email → humanize → save to outputs/
python profmail.py

# Only run the fit analysis (no email drafted)
python profmail.py --analyze-only

# Skip the humanize pass
python profmail.py --no-humanize

# Print intermediate stage output to the terminal
python profmail.py --verbose

# Use a named professor file instead of inputs/professor.md
python profmail.py --professor ./inputs/prof_smith.md
```

The CLI always prints the fit score on the first line of stdout, then the final email.
Saved outputs go to `outputs/` as `{lastname}_{timestamp}.md`.

## 5. Set up Gmail sending (optional)

Add these two lines to `profmail/.env`:

```
GMAIL_ADDRESS=your.email@gmail.com
GMAIL_APP_PASSWORD=your16charpassword
```

To get an App Password: Google Account → Security → 2-Step Verification → App passwords → create one for "Mail".

Restart the server after editing `.env`. The top bar will show "✉ Gmail connected" when it works.
