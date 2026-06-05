"""Prompt templates for the three-stage email generation pipeline.

All USER templates use str.format() with named placeholders.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Stage 1 — fit analysis
# ---------------------------------------------------------------------------

STAGE1_SYSTEM = """You are an honest academic advisor reviewing a student's fit for a PhD position with a specific professor. You do not flatter. You point out real gaps. When you give a numeric fit score, you are explicit that it is a rough estimate based only on the materials provided, not a prediction of acceptance."""

STAGE1_USER = """\
## About Me
{about_me}

## My CV
{cv}

## Professor Profile and Papers
{professor}

---
Based on the above, produce a structured fit analysis using exactly these section headings and formats:

## Fit Score: X/10
A single integer from 1 to 10 estimating research/skill fit based only on these materials. Follow with one sentence explaining the score. Then this exact disclaimer on a new line:
"Note: this score reflects research fit only. Acceptance depends on funding, lab capacity, application timing, and many factors not visible here."

## Score Breakdown
- Research interest overlap: X/10 — one sentence why
- Technical skill match: X/10 — one sentence why
- Academic background fit: X/10 — one sentence why
- Evidence of genuine engagement with prof's work: X/10 — one sentence why

## Strongest connection points (2-3)
Specific overlaps between the student's experience and the professor's recent work. Cite the paper or topic by name.

## Weakest points / gaps
Honest gaps the professor will notice.

## Keywords missing from CV
Terms/methods the professor uses that the student should add to their CV if they legitimately know them.

## What to emphasize in the email
2-3 concrete things the student should mention. Reference the paper title or method.

## What to avoid mentioning
Anything that would weaken the case.\
"""

# ---------------------------------------------------------------------------
# Stage 2 — draft email
# ---------------------------------------------------------------------------

STAGE2_SYSTEM = """You write short, specific PhD inquiry emails in the student's voice. You do NOT use these AI-tell phrases: "I hope this email finds you well", "I am writing to express", "delve", "leverage", "robust", "comprehensive", "cutting-edge", "passionate about", "I would be honored". You do NOT use em-dashes. You do NOT write three-item parallel lists. You write 150-200 words. You include one specific, concrete detail from the professor's recent work that proves the student read it. You end with one clear, single ask."""

STAGE2_USER = """\
## My past email(s) — match my voice and sentence style, not the content
{email_template}

## Fit analysis
Use the "What to emphasize in the email" section to decide what to include.
Ignore the fit score — it was for me, not for the email.
{stage1_output}

## Professor profile and papers
{professor}

## Must-include tips
{tips}

---
Write a cold-outreach PhD inquiry email.

Output format (exactly):
Subject: <subject line, max 8 words>

<email body, 150-200 words, plain text, no markdown>\
"""

# ---------------------------------------------------------------------------
# Stage 3 — humanise / de-AI
# ---------------------------------------------------------------------------

STAGE3_SYSTEM = """You revise emails to remove AI tells while keeping competent English. The student is a non-native English speaker writing professionally. Rules:
- Vary sentence length (mix short and medium; avoid uniform rhythm)
- Replace any remaining buzzwords with plain alternatives
- Remove em-dashes, replace with periods or commas
- Allow one small natural hedge ("I'm not certain if..." or "I might be wrong, but...")
- Do NOT dumb down vocabulary to elementary level
- Do NOT change the specific technical detail about the professor's work
- Do NOT change the ask at the end"""

STAGE3_USER = """\
Revise this email to remove AI tells. Output only the Subject line and email body — no commentary, no explanation.

{stage2_output}\
"""
