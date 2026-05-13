---
name: cv-revamp-pivot
description: Full-overhaul revamp of the user's CV for a meaningful pivot — different industry, different function, or different seniority level than his recent Microsoft / Amazon work. Three-agent base loop (recruiter + HR-exec sniff test + full-CV reviewer) plus a translator agent that re-frames Big-Tech PM experience into the target industry's vocabulary. Tied to the user's Obsidian vault at <your-vault> for evidence — pulls from the career-highlights reference doc, project pages, and the existing CV. Edits the existing .docx in place to preserve the user's template (fonts, headers, section ordering, the Skills-at-bottom layout). Use when the user says "rewrite my CV for a [different industry/function]", "I'm pivoting to X — overhaul my CV", "full revamp for this JD", or whenever the target role isn't a same-industry, same-function, same-level move from his current trajectory.
disable-model-invocation: false
argument-hint: [target-role-or-company-or-industry]
allowed-tools:
  - Bash(python3 *)
  - Bash(pandoc *)
  - Bash(ls *)
  - Bash(cp *)
  - Bash(date *)
  - Bash(grep *)
  - Bash(find *)
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Agent
---

# CV Revamp — Pivot (Secondary)

Full multi-phase rewrite of the user's CV for a meaningful pivot. Designed for the rare case where the next role is in a different industry (e.g. tech → climate, tech → consulting, tech → healthtech), a different function (PM → strategy, PM → engineering management, PM → founder-in-residence), or a different seniority level (Senior PM → Director / Principal). Same-industry, same-function ATS tweaks belong in `cv-revamp-targeted`, not here.

The pivot case fails two ways that the targeted skill doesn't have to handle:

1. **Vocabulary mismatch.** Big-Tech PM language ("0→1 launch", "ASIN", "L1 review", "device ecosystem", "experimentation lifecycle") doesn't read the same to a healthcare hiring manager or a strategy partner. Direct keyword translation isn't enough — the framing has to shift.
2. **Evidence gap.** The current CV is curated for the most recent trajectory. A pivot may surface old experience (consulting-style work at Jazz, the Amazon Business B2B work, the AI Projects advisory work) that should now be foregrounded — and the supporting detail for that lives in the user's vault, not in the CV.

This skill addresses both: a translator agent (E) re-frames each bullet for the target industry, and the vault is the evidence backbone for surfacing the right past work.

## When to invoke

Triggers:
- "Overhaul my CV for [industry/function]"
- "I'm pivoting to X — rewrite my CV"
- "Full revamp for this JD"
- "Rewrite my CV from scratch for this role"

Do NOT invoke for:
- Same-industry, same-function ATS pass (use `cv-revamp-targeted`).
- Cover letters (different shape — separate skill).
- LinkedIn profile updates (different formatting/voice).

## Inputs to collect (ask the user if not given)

1. **Target JD** — pasted full text, or path / URL. Hard-required. Do not proceed without it.
2. **Target role + company + industry** — extract from JD, confirm back to the user before starting. Industry is critical input for Agent E.
3. **Pivot framing** (optional but high-value) — one sentence on how the user wants to position the move. E.g. "tech-PM background applied to climate hardware", "Big-Tech rigor brought into early-stage strategy", "PM-engineering hybrid for AI-native startups". This shapes the Summary and the translator agent.
4. **Current CV path** — default: `<your-cv>.docx`. Confirm it exists; ask if the filename has changed.
5. **Vault location** — default: `<your-vault>`. Confirm the path; ask if it has moved.
6. **Special instructions** (optional) — e.g. "lean into AI Projects, drop Jazz", "play down platform work, lead with experimentation", "this is a Director role — emphasize org scope".

## Environment

Current date:
```!
date '+%Y-%m-%d (%A)'
```

Paths:
- Vault root: `<your-vault>/`
  - `01_thinking\` — work in motion, draft thoughts (secondary evidence source)
  - `02_reference\` — durable knowledge, project entity pages (primary evidence source)
  - `03_creating\` — works in progress (where this skill writes drafts)
  - `04_published\` — shipped deliverables (primary evidence source)
  - `05_archive\` — old projects (rarely needed; check only if 02/04 are thin)
  - `06_system\` — vault meta (do not touch)
  - `wiki\` — canonical entity & concept pages (high-value evidence — start here for any project name, person, or concept)
- Career highlights (build-once, then reuse): `<your-vault>/02_reference/career-highlights.md`
- Source CV (input): `<your-cv>.docx`
- Working copy + output: `<your-cv> ({company-slug}).docx`
- Draft markdown (vault): `<your-vault>/cv/cv-draft-{YYYY-MM-DD}-{company-slug}.md`
- Change log (vault): `<your-vault>/cv/cv-revamp-log-{YYYY-MM-DD}-{company-slug}.md`

Evidence-grounding precedence (when Agent A or the highlights bootstrap is looking for source material):

1. `wiki/` — canonical entity / concept pages, usually the cleanest descriptions.
2. `02_reference/` — project pages with detail.
3. `04_published/` — shipped artifacts that confirm outcomes.
4. `01_thinking/` — drafts and exploration notes (useful for finding stronger framings or pre-polish metrics).
5. `05_archive/` — only if 1–4 are thin for an old role.
6. Existing CV — the canonical record for everything pre-vault (especially Jazz Telecom).

The skill never overwrites the source CV. It always copies first, then edits the copy. The markdown draft and change log live in the vault for future reference.

If `<your-vault>/cv/` doesn't exist, create it before writing.

## Constraints (non-negotiable)

Read `cv-style-guide.md` before drafting anything. Key rules for this skill:
- **Template preservation.** Edit the existing .docx in place via `edit-cv-inplace.py` (with `--allow-out-of-scope` since we're touching every section). Do NOT regenerate from markdown. Do NOT change fonts, header styles, section order, bullet glyphs, or the Skills-at-bottom layout. The pivot changes content, not template.
- **Two pages max** at the existing template's font and margins.
- **Every bullet ≤ 2 lines** at the existing CV's font size and margins.
- **No fabrication.** Every claim must trace to the existing CV, the career-highlights doc, or a grep-able vault source. The translator agent re-frames; it does NOT invent.
- **Authentic re-framing, not impersonation.** Agent E may translate "ASIN portfolio" to "product portfolio" for a generalist audience, but cannot translate "Senior PM" to "Director" or "advised on" to "led".
- **Section structure stays** — Header → Summary → WORK EXPERIENCE → AI PROJECTS & ADVISORY → EDUCATION → TECHNICAL SKILLS, TRAININGS & INTERESTS. The pivot may re-balance the relative weight (e.g. AI Projects gets 4 bullets instead of 3) but the section list and order is fixed.

## The four agents

### Agent A — the user's voice (main Claude)

You play this role directly. You have the existing CV (read via pandoc), the career-highlights doc, and grep access to the vault. You write each bullet with clarity, active voice, quantified impact, and tight formatting. You ground every claim in evidence — vault first, CV second.

### Agent B — Target-company recruiter (subagent)

Spawn via `Agent` tool with `subagent_type: general-purpose`. Use the prompt in `agent-b-recruiter.md`. **Fresh context per bullet.** B critiques against the JD using the target industry's language and seniority signals.

### Agent C — Senior HR exec sniff-test (subagent)

Spawn via `Agent` tool with `subagent_type: general-purpose`. Use the prompt in `agent-c-sniff-test.md`. **Fresh context per bullet.** C catches scope inflation, role mismatches, unbelievable metrics, and — specific to the pivot skill — over-translation that severs the bullet from the user's actual experience.

### Agent E — Industry translator (subagent)

Spawn via `Agent` tool with `subagent_type: general-purpose`. Use the prompt in `agent-e-translator.md`. **Fresh context per bullet.** E runs BEFORE B on each bullet and re-frames Big-Tech PM vocabulary into the target industry's terms. E is the pivot-specific addition; the targeted skill doesn't have it.

### Agent D — Full-CV reviewer (subagent)

Spawned ONCE at the end of Phase 4, before Phase 5 assembly. Use the prompt in `agent-d-full-review.md`. Catches whole-CV-level issues — tone consistency across translated roles, keyword distribution, narrative arc for the pivot story, page-count feasibility, ATS red flags.

## The loop

### Phase 0 — Setup (once per session)

1. Confirm JD is provided. If not, stop and ask.
2. Confirm CV path and vault path. Default if not given. Copy source CV to working path:
   ```bash
   cp "<your-cv>.docx" "<your-cv> ({company-slug}).docx"
   ```
3. Convert the working copy to text:
   ```bash
   pandoc "<your-cv> ({company-slug}).docx" -t plain -o /tmp/cv-current.txt
   ```
   Read it.
4. Check for career-highlights doc at `<your-vault>/02_reference/career-highlights.md`. If missing, run the **Build career highlights** routine in `vault-bootstrap.md`, get the user's approval, then proceed.
5. Extract from the JD:
   - Target role title
   - Target company + industry
   - Top 3-5 themes / keywords Agent B will anchor on
   - Top 3-5 vocabulary patterns Agent E will translate to (e.g. "the JD uses 'GTM' not 'launch'; uses 'portfolio' not 'product line'; uses 'partner' not 'stakeholder'")
   - Seniority level
   - Hard must-haves
   - Disqualifying mismatches (flag for the user before drafting)
6. Summarize back to the user:
   - Role + company + industry extracted
   - Pivot framing (the one-sentence positioning, if the user gave one)
   - Highlights doc status (existed / built / skipped)
   - Top 3-5 JD themes
   - Top 3-5 translation patterns
   - Current CV section inventory + bullet counts
   - Proposed re-balancing (e.g. "give AI Projects 4 bullets instead of 3, drop Jazz Team Lead one-liner to fit")
7. Wait for the user's "go" before Phase 1.

### Phase 1 — Summary + Skills (section-level approval)

1. Agent A drafts a new Summary (3-4 lines), incorporating the pivot framing.
2. Agent E translates Summary into target industry vocabulary.
3. Agent A drafts revised Skills block. Keep the existing 4-category structure (AI & ML / Product & Strategy / Technical / Trainings; Interests stays). Re-weight aggressively for the pivot — categories may stay, but keyword content within each may shift substantially.
4. Spawn Agent B for critique against JD (section-level variant).
5. Agent A revises based on B + E.
6. Spawn Agent C for sniff test on the revised section.
7. If C rejects, loop B+E+A once more. If C rejects again, escalate to the user with all four agents' reasoning.
8. Show the user before/after for both Summary and Skills, with E's translation, B's critique, and C's verdict. the user approves, edits, or rejects.
9. On approval, hold changes in memory + write to the markdown draft in the vault. Do NOT touch the docx yet.

### Phase 2 — Experience bullets (bullet-by-bullet approval)

For each role on the current CV (Microsoft AI Tools, Microsoft Experimentation, Amazon Search, Amazon Business, Amazon Intern, Jazz Geospatial, Jazz Voice, Jazz Marketing Intelligence — and any consolidations the pivot suggests), for each bullet:

1. Agent A drafts the bullet. Ground in highlights doc first, vault grep second, existing CV third. If no evidence, flag to the user — do not invent.
2. Agent E translates into target industry vocabulary. (Skip E if the JD is in the same industry as the role being translated — e.g. a pivot to FinTech doesn't need translation of FinTech experience if the user had it.)
3. Spawn Agent B: critique against JD.
4. Agent A revises based on B's feedback while staying authentic to E's translation. Do not adopt B's suggestion if it requires a claim the user didn't make.
5. Spawn Agent C: sniff test the revised bullet — both for fabrication AND for over-translation that severs the bullet from the user's actual scope.
6. If C rejects: loop B+E+A once more. If C rejects a second time, escalate to the user with all four agents' outputs.
7. If C accepts: show the user the full trace (see "What to show the user" below). the user approves, edits, or rejects.
8. On approval, append to draft markdown + change log. Move to next bullet.

### Phase 3 — AI Projects & Advisory + Education (section-level approval)

1. AI Projects: each bullet through the same A → E → B → A → C loop. The pivot may want to re-balance which projects get bullets and which get cut.
2. Education: light pass. Format consistency, keyword alignment if relevant (e.g. surface "Marketing & Business Analytics" prominently for an analytics-heavy pivot).
3. One round of B + C per section, then the user approves.

### Phase 4 — Full-CV review (Agent D)

After every section is approved, before touching the docx:

1. Assemble the approved markdown draft into a complete CV.
2. Spawn Agent D once. D sees the whole assembled CV against the JD. D outputs READY TO SUBMIT / MINOR FIXES / NEEDS WORK plus specific issues.
3. Apply D's MINOR FIXES if the user approves them. For NEEDS WORK, decide with the user whether to redo specific bullets, restructure, or abandon the JD.
4. Verify two-page feasibility: word count first (~450-550 words per page at the template's density), then if borderline render and physically check.

### Phase 5 — Final assembly

1. Once the markdown draft is fully approved, generate the change set as `changes.json`:
   - One replacement entry per touched paragraph, with `find` (original text) and `replace` (new text).
   - Use `section: "any"` since the pivot touches everything; the script must be run with `--allow-out-of-scope`.
2. Run the in-place edit:
   ```bash
   python3 <plugin-path>/cv-revamp-pivot/edit-cv-inplace.py \
     --input "<your-cv> ({company-slug}).docx" \
     --changes /tmp/cv-changes.json \
     --allow-out-of-scope
   ```
3. Verify the docx still opens and the page count is within 2 pages. If overflow, trim and re-run.
4. Write the change log to `<your-vault>/cv/cv-revamp-log-{YYYY-MM-DD}-{company-slug}.md` with JD, all four agents' outputs, the assembled diff, and the final docx path.
5. Show the user the docx path, the markdown draft path, the change log path, and a one-line summary of the pivot framing.

## Rules for running subagents

- **Fresh context per bullet** for B, C, and E. Never reuse a subagent across bullets.
- **Agent ordering:** A (draft) → E (translate) → B (recruiter critique) → A (revise) → C (sniff test). E runs BEFORE B because B needs to critique the translated version against the JD vocabulary.
- **Sequential, not parallel.** Each agent depends on the prior step's output.
- **Word caps.** B ≤ 150 words, C ≤ 100 words, D ≤ 400 words, E ≤ 100 words. Enforce in the subagent prompt.
- **No silent retries.** If a subagent returns something off-target, tell the user, don't retry silently.

## What to show the user per bullet

```
[ROLE @ COMPANY — Bullet N of M]

BEFORE: <original bullet from CV>

AFTER (A's v1, evidence-grounded): <rewrite from highlights / vault / CV>

AGENT E (translation to {{target_industry}}): <translated version, ≤100 words explanation>

AGENT B (recruiter critique): <≤150 words>

AFTER (A's v2 post-B+E): <revision, or "unchanged — B's suggestion would require fabrication">

AGENT C (sniff test): ACCEPT | REVISE | REJECT — <reason>

[If ACCEPT] Approve? (y / edit / reject)
```

## Stop conditions

Stop and ask the user if:
- A bullet cannot be grounded in evidence (existing CV + highlights + vault grep).
- Agent C rejects twice in a row on the same bullet.
- Agent E's translation severs the bullet from the user's actual experience (over-pivot).
- A section threatens the 2-page limit and trimming isn't obvious.
- The JD contradicts a core part of the user's experience (e.g. JD is for an Engineering Director when the user is a PM). Suggest reconsidering or reframing the pitch.
- the user rejects three bullets in a row — calibration issue; pause and ask what's off.
- The pivot framing isn't holding together by mid-Phase-2 — pause and revisit positioning before continuing.

## In-place docx editing — how the script works

`edit-cv-inplace.py` is the same script used by the targeted skill, with `--allow-out-of-scope` to enable edits across all sections. It opens the existing .docx with python-docx, finds each paragraph by exact text match, and replaces the text while copying font name, size, bold/italic state, and color from the FIRST run of the original paragraph. Paragraph style, indentation, bullet glyphs, spacing, and alignment are untouched — those stay as the existing template defines them.

If a paragraph's text can't be matched, the script aborts and prints the closest matches it found so the change set can be corrected.

## Files in this skill

- `SKILL.md` — this file (orchestration + the loop)
- `cv-style-guide.md` — ATS rules, formatting constraints, bullet-writing principles for the pivot context
- `vault-bootstrap.md` — instructions for building `career-highlights.md` from the Obsidian vault
- `agent-b-recruiter.md` — recruiter critique subagent prompt
- `agent-c-sniff-test.md` — HR-exec sniff test subagent prompt (with over-translation check)
- `agent-d-full-review.md` — final whole-CV reviewer subagent prompt
- `agent-e-translator.md` — industry translator subagent prompt (pivot-specific)
- `edit-cv-inplace.py` — script to apply text replacements in the existing .docx while preserving template
