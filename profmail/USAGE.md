# How to Use profmail — Step-by-Step

---

## Prerequisites

- [Miniconda or Anaconda](https://docs.conda.io/en/latest/miniconda.html) installed
- An [OpenAI API key](https://platform.openai.com/api-keys)

---

## Part 1 — One-Time Setup

Run these steps once when you first set up the project.

### 1. Enter the project folder

```bash
cd profmail
```

### 2. Create the conda environment

```bash
conda create -n EmailAuto python=3.11 -y
```

### 3. Activate it

```bash
conda activate EmailAuto
```

Your prompt should now show `(EmailAuto)`.

### 4. Install project dependencies

```bash
pip install -r requirements.txt
```

### 5. Install the Jupyter kernel (notebook users only)

```bash
pip install ipykernel
python -m ipykernel install --user --name EmailAuto --display-name "Python (EmailAuto)"
```

You only need this if you plan to use `profmail_walkthrough.ipynb`.

### 6. Configure your API key and choose a model

Run the interactive setup script:

```bash
python setup_env.py
```

The script will:
1. Ask for your OpenAI API key (or confirm the existing one)
2. Fetch the live list of available chat models from OpenAI
3. Let you pick one by number
4. Write `OPENAI_API_KEY` and `OPENAI_MODEL` to `.env`

Example session:

```
=======================================================
  profmail — environment setup
=======================================================

Enter your OpenAI API key: sk-...

Fetching available models from OpenAI...

   1.  gpt-4o               ← default
   2.  gpt-4o-2024-11-20
   3.  gpt-4o-mini
   4.  gpt-4-turbo
   5.  o1
   6.  o3-mini
   ...

Choose [1-N]  (Enter = gpt-4o): 1

✓  .env written:
   OPENAI_API_KEY = sk-proj-...xyzA
   OPENAI_MODEL   = gpt-4o
```

> If you want to change the model later, just re-run `python setup_env.py`.

### 7. Create your input files

```bash
# Linux / macOS
for f in inputs/*.md.example; do cp "$f" "${f%.example}"; done

# Windows (PowerShell)
Get-ChildItem inputs\*.md.example | ForEach-Object { Copy-Item $_ ($_.FullName -replace '\.example$','') }
```

This creates the five `.md` files you will fill in next.

---

## Part 2 — Fill In Your Information

Open each file in `inputs/` and replace the placeholder content.

| File | Fill in once or per professor | What to write |
|---|---|---|
| `inputs/about_me.md` | **Once** | Your degree, research interests, projects, motivation, language level, visa status |
| `inputs/cv.md` | **Once** | Plain-text copy of your CV |
| `inputs/email_template.md` | **Once** | 1–2 real emails you have written before (not AI-generated) |
| `inputs/professor.md` | **Per professor** | Their profile, recent papers, and your honest reaction |
| `inputs/tips.md` | **Per professor** | Bullet points of must-include details (start date, funding question, etc.) |

### The most important section: `## My Reaction` in `professor.md`

Write 2–3 honest sentences that name a specific paper, name the specific idea that caught your attention, and say why it connects to your own work. Without this, the email will sound generic.

**Weak:** *"I found your work very interesting and relevant to my research."*

**Strong:** *"The way you reformulated X as a Y problem in [paper title] caught my attention because I hit the same bottleneck in my thesis project. I'm curious whether the approach generalises to the Z setting."*

---

## Part 3A — Run via the Notebook (recommended for first use)

The notebook lets you inspect each stage before moving on.

### 1. Open the notebook

Open `profmail_walkthrough.ipynb` in VS Code or JupyterLab.

### 2. Select the kernel

In VS Code: click the kernel name in the top-right corner → **Select Another Kernel** → **Python (EmailAuto)**.

### 3. Run cells top-to-bottom

| Cell | What it does |
|---|---|
| Setup | Sets working directory and `sys.path` |
| Step 1 | Installs dependencies (skips if already installed) |
| Step 2 | Checks your `.env` for a valid API key |
| Step 3 | Copies `.example` files to real `.md` files |
| Step 4 | Instructions for filling in the files (no code) |
| Step 5 | Loads and previews all five inputs |
| Step 6 | Imports the pipeline (raises a clear error if key is missing) |
| Stage 1 | Runs fit analysis — read this before continuing |
| Stage 2 | Drafts the email |
| Stage 3 | Humanizes the draft |
| Save | Writes all stages to `outputs/{lastname}_{timestamp}.md` |

There is also a **"Run All at Once"** cell near the bottom that does everything in one call if you prefer.

---

## Part 3B — Run via the CLI

Make sure the environment is active first:

```bash
conda activate EmailAuto
```

### Standard run (all 3 stages)

```bash
python profmail.py
```

Output: the fit score line, a blank line, then the final email. The file is saved to `outputs/`.

### Common options

```bash
# Use a named professor file instead of inputs/professor.md
python profmail.py --professor ./inputs/prof_schmidt.md

# Run only the fit analysis — no email drafted
python profmail.py --analyze-only

# Skip the humanize pass (stage 3)
python profmail.py --no-humanize

# Print each stage to the terminal as it runs
python profmail.py --verbose

# Copy the final email to clipboard
python profmail.py | tail -n +3 | pbcopy   # macOS
python profmail.py | tail -n +3 | clip     # Windows

# Show all options
python profmail.py --help
```

---

## Part 4 — Workflow for Multiple Professors

`about_me.md`, `cv.md`, and `email_template.md` stay the same for every professor.  
For each new professor, you only need to update two files:

1. Edit `inputs/professor.md` with the new professor's info  
   — or create a dedicated file like `inputs/prof_schmidt.md`
2. Update `inputs/tips.md` with any email-specific requirements

Then run again:

```bash
# Using the default professor.md
python profmail.py

# Using a dedicated file
python profmail.py --professor ./inputs/prof_schmidt.md
```

Every run saves a separate file in `outputs/` named `{lastname}_{YYYYMMDD_HHMMSS}.md`,  
so nothing is ever overwritten. You can run profmail for 10 professors and compare scores.

---

## Part 5 — Understanding the Output

### Fit score

The score is a rough advisory signal (1–10), not a prediction of acceptance.

| Score | What it means |
|---|---|
| 7–10 | Strong overlap — email should go deep on the connection |
| 5–6 | Partial overlap — the email needs to work harder to bridge the gap |
| 3–4 | Weak overlap on paper — only send if `## My Reaction` is very specific |
| 1–2 | Significant mismatch — consider a different professor |

**The breakdown below the score matters more than the total.** A low "evidence of genuine engagement" sub-score means your `## My Reaction` needs more specificity.

### Output file

Each saved file in `outputs/` contains all three stages:

```
## Fit Analysis & Score   ← the full stage 1 analysis
## Draft (pre-humanize)   ← the raw stage 2 draft
## Final Email            ← the humanized stage 3 output
```

Copy the **Final Email** section into your email client.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `EnvironmentError: OPENAI_API_KEY is not set` | Add your key to `.env`, then restart the kernel (notebook) or re-run (CLI) |
| `FileNotFoundError: Required input file not found` | Run the copy-examples step or create the missing file manually |
| Email sounds generic | Improve `## My Reaction` in `professor.md` — add the paper name and a specific detail |
| Email sounds AI-generated | Make sure `email_template.md` contains real emails you wrote, not AI drafts |
| Kernel not found in VS Code | Run `python -m ipykernel install --user --name EmailAuto --display-name "Python (EmailAuto)"` with the env active |
