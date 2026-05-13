---
name: cv-revamp-targeted
description: Targeted ATS pass on the user's CV for a specific job description. Revamps the Summary first, Microsoft experience bullets second, and Skills section (per sub-line) last by default. Allows last-step keyword overflow into Jazz Telecom or AI Projects & Advisory if critical JD must-haves can't be surfaced authentically in the primary three sections. Leaves Amazon, Education, and Interests untouched. Per-unit A+B+C loop with a single Agent D verdict that surfaces UNSUPPORTED gaps for the cover-letter handoff. Edits the existing .docx file in place to preserve the user's template (fonts, headers, section ordering, bullet styling). No vault dependency. Every claim must trace to the existing CV. Use when the user says "ATS this for [role/company]", "tailor my Summary and Microsoft bullets for this JD", or "quick CV pass for this role". Designed for high-frequency use across many job applications.
disable-model-invocation: false
argument-hint: [target-role-or-company-or-jd]
allowed-tools:
  - Bash(python3 *)
  - Bash(pandoc *)
  - Bash(ls *)
  - Bash(cp *)
  - Bash(date *)
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - Agent
---

# CV Revamp, Targeted (v6)

Lean orchestrator. Tailors the user's CV (Summary, Microsoft bullets, Skills sub-lines) for one specific JD and edits the existing `.docx` in place.

This file owns orchestration only. Writing rules, the angle library, and agent prompt templates live in helper files (see `## Files`). Do NOT inline them here.

Use `cv-revamp-pivot` for industry, function, or seniority-level changes.

## When to invoke

Triggers: "ATS this for [role]", "tailor my CV for [JD]", "quick CV pass", "run the targeted revamp".
Do NOT invoke for: industry / function / level pivots, cover letters, or editing Amazon / Education / Interests.

## Pre-flight

Two required inputs. Ask only if missing.

1. **JD.** Full text or path / URL.
2. **Positioning angle.** Always prompt, no default. Ask: *"Which positioning angle? Pick: ai-expert, platform-revamp, strategic-cross-functional, technical-pm, growth-experimentation. Or `custom: <description>`."* See `positioning-library.md` for what each angle emphasizes.

Confirm in one line and go:

```
Confirmed: {role} at {company}. Angle: {X}. Sections: {Y}. Source: {path}.
```

Default scope: Summary + every Microsoft bullet + 3 Skills sub-lines, processed in that order. User can narrow.
Default source: `<your-cv>.docx`. Ask if a different filename is in Downloads.

Copy source to working path (never edit source). `pandoc` working copy to `/tmp/cv-current.txt`.

### Pre-distill artifacts (created once, reused per subagent call)

Write a structured JD profile to `/tmp/jd-profile-{company-slug}.json`:

```json
{
  "role": "...",
  "company": "...",
  "seniority": "Senior PM | Group PM | Director | ...",
  "domain": "...",
  "top_3_priorities": ["...", "...", "..."],
  "top_3_disqualifiers": ["...", "...", "..."],
  "keywords": [
    {"term": "agentic AI", "weight": "high", "extrapolatable_from_cv": true},
    {"term": "RAG", "weight": "high", "extrapolatable_from_cv": false}
  ],
  "key_vocabulary": ["..."]
}
```

Mark each keyword `extrapolatable_from_cv: true|false`. Extrapolatable = capability inherently implied by work the CV already describes. Named techniques (RAG, MAB, learning-to-rank, transformer fine-tuning, named architectures) are NOT extrapolatable.

This file is the canonical JD reference for A, B, C, and D agents. Do not regenerate per unit.

Also pre-distill (in chat, not files):
- **Per-unit evidence brief** (less than 3 lines): facts elsewhere on the CV that anchor each unit.
- **Angle brief** (less than 3 lines): lead identity + Microsoft sub-role to sharpen + Skills emphasis + anchors. Pulled from `positioning-library.md`.

Pass JD profile + evidence brief + angle brief into each subagent. Never repaste the full JD or full CV.

## The loop (per unit, sequential, user approves before next)

**Processing order (default).** Summary first, then every Microsoft experience bullet, then the 3 Skills sub-lines last. Do not start a later section until the previous one has been approved unit-by-unit. Skills runs last so it can absorb leftover JD keywords the Summary and Microsoft bullets couldn't carry authentically.

1. **A drafts.** Spawn Agent A using `agent-a-writer.md`. Pass JD profile + angle brief + evidence brief + ORIGINAL + the relevant sub-section of `cv-style-guide.md` (Summary / Bullets / Skills) as `STYLE_RULES`. Output: revised text only.
2. **B critique.** Spawn Agent B using `agent-b-recruiter.md`. One round, less than 150 words.
3. **A finalizes.** Re-spawn A with B's suggestions appended; A incorporates valid ones, declines fabrication-leaning ones.
4. **C sniff test.** Spawn Agent C using `agent-c-sniff-test.md`. Less than 100 words. ACCEPT / REVISE / REJECT.
   - REVISE: A applies fix; re-spawn C only if substantive.
   - REJECT: A v2 grounded in C's reason; re-spawn C. Second REJECT, escalate.
5. Show user one trace block:

```
[{UNIT_LABEL}]
BEFORE: <original>
AFTER:  <final>
B flagged: <one line, or "(none)">
C verdict: ACCEPT / REVISE: ... / REJECT: ...
Approve? (y / edit / reject / skip)
```

6. On `y` / `edit`: stage in `/tmp/cv-changes.json`. Move to next unit.

Skills: each of 3 sub-lines is its own unit. Trainings + Interests never touched.

### Recency weighting

Microsoft units carry the highest signal in modern recruiting pipelines. Agents weight critique sharpness by recency:

- Microsoft (last 3 years): **3x.** Strictest scrutiny on JD fit, quantification, extrapolation-budget compliance, authenticity.
- Amazon: **1.5x.** Standard scrutiny.
- Earlier roles: **1x.** Light touch.

Enforced in agent-b and agent-c prompt templates.

## Final review (D, runs once after all approvals)

Spawn Agent D using `agent-d-final-review.md`. D returns:

1. **JD-fit ratings**, three numbers out of 10 (no descriptions): Hard tech skills, Soft skills, Experience level.
2. **Verdict** — `SHIP` / `FIX` / `BLOCK`, plus the UNSUPPORTED list.

Always surface the ratings AND the UNSUPPORTED list to the user, regardless of verdict.

- `SHIP` → apply edits.
- `FIX` → surface issues; do not apply until addressed.
- `BLOCK` → do not write; surface reason and pause.

The UNSUPPORTED list is the canonical handoff to the cover-letter skill.

## Apply + log

```bash
python3 edit-cv-inplace.py --input "Downloads\<your-cv> ({company-slug}).docx" --changes /tmp/cv-changes.json
```

Verify the docx opens; page count didn't grow.

Append to `Downloads\cv-revamp-targeted-{YYYY-MM-DD}-{company-slug}.md`: date, role, paths, angle, sections, before / after per change with one-line rationale, declined items, D ratings (hard tech / soft / experience, each /10), D verdict, page count, UNSUPPORTED list. No agent traces.

The cover-letter skill picks up Agent D's UNSUPPORTED list from the log file when run for the same company.

## Stop conditions

JD asks for evidence not in CV: flag, don't fabricate. C rejects same unit twice: escalate. D returns BLOCK: don't apply. User rejects 3 consecutive units: pause, ask what's miscalibrated.

## Files

- `SKILL.md`: orchestration (this file).
- `agent-a-writer.md`: Agent A drafting prompt template.
- `agent-b-recruiter.md`: Agent B recruiter-critique prompt template.
- `agent-c-sniff-test.md`: Agent C HR-exec sniff-test prompt template.
- `agent-d-final-review.md`: Agent D full-CV final-review prompt template.
- `cv-style-guide.md`: voice rules, Summary / Bullets / Skills rules, authenticity self-check, page-count rule.
- `positioning-library.md`: 5 positioning angle presets, angle-vs-JD mismatch flag, keyword-overflow rules.
- `edit-cv-inplace.py`: applies replacements; structural section detection (Summary / Skills / Microsoft / Jazz / AI Projects).
