# profmail

A CLI tool that generates personalised PhD inquiry emails to professors. It reads your background, CV, and professor info from Markdown files, uses OpenAI to analyse research fit and produce a detailed score breakdown, drafts a tailored email in your own voice, then runs a second pass to strip out AI-generated tells.

## Quick Start

```bash
# 1. Clone and enter the directory
git clone <repo-url> && cd profmail

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your OpenAI API key
cp .env.example .env
# Open .env and set OPENAI_API_KEY=sk-...

# 5. Copy the example input files
for f in inputs/*.md.example; do cp "$f" "${f%.example}"; done
# Windows (PowerShell):
# Get-ChildItem inputs\*.md.example | ForEach-Object { Copy-Item $_ ($_.FullName -replace '\.example$','') }

# 6. Fill in your details
# about_me.md and cv.md only need to be done once.
# Update professor.md and tips.md for each new professor.
```

## Web UI

### Starting the UI

```bash
# Mac / Linux
./start.sh
# then open http://localhost:8000

# Windows
start.bat
# then open http://localhost:8000

# Or manually from the profmail/ directory
uvicorn server:app --reload
# then open http://localhost:8000
```

### How to Use the UI

1. **First time:** fill in "About Me", "CV", and "Email Template" in the left panel, then click **Save My Info**. These are written to the `inputs/` files and will reload automatically on your next visit.
2. **For each professor:** paste their info into the "Professor" section using the `## Profile` / `## Recent Papers` / `## My Reaction` format. Optionally add must-mention bullet points in "Tips".
3. **Check fit first:** click **Analyze Fit Only** to run stage 1 and see the score before spending time on the full pipeline.
4. **Generate:** click **Generate Email** to run all three stages (takes 30–60 seconds). The fit score, score breakdown, and final email appear in the right panel.
5. **Copy:** click **Copy to Clipboard** in the Final Email panel and paste into your email client.
6. Every generation is auto-saved to `outputs/` and appears in the **Past Generations** section at the bottom of the right panel. Click any entry to view it.

### CLI Still Works

The original CLI (`python profmail.py`) still works exactly as before. The web UI is an optional layer on top — both use the same pipeline code in `profmail/`.

## Gmail Integration (Optional)

### Setup

1. Enable 2-Step Verification on your Google account (required for App Passwords)
2. Go to Google Account → Security → 2-Step Verification → App passwords
3. Create an App Password for "Mail"
4. Copy the 16-character password (no spaces)
5. Add to your `.env` file:
   ```
   GMAIL_ADDRESS=your.email@gmail.com
   GMAIL_APP_PASSWORD=your16charpassword
   ```
6. Restart the server

The top bar will show "✉ Gmail connected" in green when configured correctly.

### Sending vs Drafts

- **Send Now**: sends the email immediately from your Gmail address. A confirmation dialog appears first.
- **Save as Draft**: creates a draft in your Gmail Drafts folder — open Gmail, find the draft, and use Gmail's built-in "Schedule Send" to pick a date and time.

### CV Attachment

Upload your CV as a PDF using the **CV Attachment** section in the left panel. It is saved locally at `attachments/cv.pdf` and attached to every email you send until you click **✕ Remove**. You can drag and drop a PDF onto the upload area or click to browse.

### Security Note

Your App Password is stored in your local `.env` file and never leaves your machine. Never commit `.env` to git — it is already listed in `.gitignore`.

## Filling the Input Files

| File | What goes in it |
|---|---|
| `about_me.md` | Everything about you — degree, research interests, projects, motivation, language ability, visa status. Set once, reuse for every professor. |
| `cv.md` | A plain-text copy of your CV. Set once, reuse for every professor. |
| `email_template.md` | One or two real emails you have written before (not AI-generated). The model mirrors your sentence length and tone from this. |
| `professor.md` | The professor's profile, recent papers, and — most importantly — your honest reaction to their work. |
| `tips.md` | Bullet points of anything that must appear in the email (e.g. start date, funding question). Optional. |

**The `## My Reaction` section in `professor.md` is the most important input.** Without 2–3 sentences of genuine, specific reaction to a paper — naming the paper, naming the idea, saying why it connects to your own work — the email will sound generic regardless of how good the model is. See `inputs/professor.md.example` for examples of weak vs. strong reactions.

## Usage

```bash
# Standard run — analyze fit, draft email, humanize, save to outputs/
python profmail.py

# Use a named professor file instead of inputs/professor.md
python profmail.py --professor ./inputs/prof_smith.md

# Run only the fit analysis (stage 1); do not draft an email
python profmail.py --analyze-only

# Skip the humanize pass (stage 3); print the raw stage 2 draft
python profmail.py --no-humanize --verbose

# Print the final email only and copy it to clipboard
python profmail.py | tail -n +3 | pbcopy   # macOS
python profmail.py | tail -n +3 | clip     # Windows
```

The first line of stdout is always the fit score (`## Fit Score: X/10`), followed by a blank line, then the final email. Intermediate stage output from `--verbose` goes to stderr so piping still works cleanly.

## Workflow for Multiple Professors

For each new professor you only need to update two files:

1. Replace `inputs/professor.md` with the new professor's profile, papers, and your reaction.
2. Update `inputs/tips.md` with any email-specific requirements (or leave it empty).

Then run `python profmail.py`. Every run saves a separate file in `outputs/` named `{lastname}_{timestamp}.md` so nothing is ever overwritten.

For high-volume use, keep a file per professor and use the `--professor` flag:

```bash
python profmail.py --professor ./inputs/prof_schmidt.md
python profmail.py --professor ./inputs/prof_tanaka.md
```

## Tuning the Prompts

All prompt templates live in [`profmail/prompts.py`](profmail/prompts.py). Each stage is a pair of constants (`STAGE_N_SYSTEM` / `STAGE_N_USER`) that you can edit directly.

- **Stage 1 (fit analysis):** Adjust the scoring rubric if the four sub-scores don't match what matters in your field (e.g. add a "teaching fit" criterion for programs that value TA experience).
- **Stage 2 (email draft):** Add or remove phrases from the banned AI-tell list in `STAGE2_SYSTEM` as you notice new ones slipping through. Common additions: *"I am excited to"*, *"align with"*, *"motivated by"*.
- **Stage 3 (humanize):** Tune the voice rules here — for example, if you want to allow em-dashes or prefer shorter sentences than the current guidance produces.

## Switching to Anthropic Claude

1. Install the SDK and add your key:
   ```bash
   pip install anthropic
   # In .env, add: ANTHROPIC_API_KEY=sk-ant-...
   ```

2. Open [`profmail/llm.py`](profmail/llm.py) and find the `# SWAP POINT` comment.

3. Replace the client initialisation and API call:

   ```python
   # Before (OpenAI)
   client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
   response = client.chat.completions.create(
       model=config.OPENAI_MODEL,
       temperature=temperature,
       messages=[
           {"role": "system", "content": system},
           {"role": "user", "content": user},
       ],
   )
   return response.choices[0].message.content.strip()

   # After (Anthropic)
   import os, anthropic
   client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
   response = client.messages.create(
       model="claude-sonnet-4-6",
       max_tokens=1024,
       system=system,
       messages=[{"role": "user", "content": user}],
   )
   return response.content[0].text.strip()
   ```

   The `temperature` parameter maps to `temperature` in the Anthropic SDK as well; add it to `messages.create` if you want to keep it.

## How to Read the Fit Score

The 1–10 score is a rough advisory signal based only on the materials you provided — it is not a prediction of acceptance and the model says so explicitly.

**Use it comparatively.** Run profmail for 10 professors and sort by score. That ranking is more informative than any single number.

- **7–10:** Strong overlap. The email should focus on depth over breadth.
- **5–6:** Partial overlap. The email needs to work harder to draw the connection — be explicit about the bridge between your work and theirs.
- **3–4:** Weak overlap on paper. Only worth sending if the research genuinely excites you and you can articulate a specific reason why in `## My Reaction`.
- **1–2:** Significant mismatch. Consider whether this professor is the right target.

**The score breakdown matters more than the total.** A 6 with a low "evidence of genuine engagement" sub-score means you need a better `## My Reaction`. A 6 with a low "technical skill match" means you should address the gap directly in the email or skip it.
