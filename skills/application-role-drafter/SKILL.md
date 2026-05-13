---
name: application-role-drafter
description: "Draft role-by-role application content (description + bullets + skills) for a specific job description. Use whenever the user needs to fill in the role-by-role boxes on a Workday/Greenhouse/Lever-style application form, or wants per-role write-ups tailored to a JD. Triggers: 'draft application content for this role', 'write out my roles for this JD', 'application form content', 'role-by-role write-up', 'Workday role descriptions', 'fill in my work history for this application', 'generate per-role bullets for this JD', 'tailor each of my roles to this JD'. Two-agent loop: Agent A (writer) drafts; Agent B (recruiter) sniff-tests; A revises once if B flags. One round max. Output is a single .md file with one section per role. Distinct from cv-revamp-targeted (which edits the CV .docx itself) and cover-letter (which writes a cover letter). Use this skill whenever the deliverable is per-role text destined for an application form, even if the user doesn't say 'application form' explicitly."
---

# Application Role Drafter

Per-role application content for a specific JD. CV + JD in. One `.md` file out, with a polished section per role.

Two agents: **A writes**, **B sniff-tests**. One round max per role.

## When to use

- Filling Workday / Greenhouse / Lever / iCIMS application forms that ask for per-role descriptions and bullets
- Producing role-by-role write-ups the user will paste into a long-form application
- Anything where the deliverable is per-role text mapped to a JD, not the CV `.docx` itself

If the deliverable is the CV file, use `cv-revamp-targeted` or `cv-revamp-pivot` instead. If it's a cover letter, use `cover-letter`.

## Inputs (ask only what's missing)

1. **CV.** File path or pasted text. Both are fine. If unclear, ask.
2. **JD.** File path or pasted text. Full text required, not just a title.
3. **Scope (optional).** Default is every role on the CV. the user can narrow: "just Microsoft and Amazon", "skip Jazz", etc. Education and Interests are never written up.

Confirm in one line and go:

```
Confirmed: {role-or-company} JD. Roles in scope: {list}. Output: outputs/application-roles-{company-slug}.md.
```

## Per-role output spec

Each role section follows this exact template. Order matters: header → description → bullets → skills.

```
### {Role Title} — {Company}, {Dates}

{2-line description, ~30-50 words, framing transferrable experience against the JD. Lead with what the role was, then the angle that maps to the target. Plain prose, no bullets.}

- {Bullet 1: achievement-first, ties to a clear skill cluster from the JD. ~25-40 words.}
- {Bullet 2: …}
- {Bullet 3: …}
- {Bullet 4: …}
- {Bullet 5 (optional): …}
- {Bullet 6 (optional): …}

**Skills used (transferrable to {target role}):** {comma-separated list, ~8-14 items, weighted toward technical and functional skills, with at most 2 behavioral skills}
```

### Defaults

- **Bullets per role:** 4-6. Use 4 for short roles, 6 for the most senior/relevant. Don't pad.
- **Description length:** 2 lines, ~30-50 words. Never exceed 60.
- **Bullet length:** ~25-40 words each. Tight, achievement-first.
- **Skills list:** ~8-14 items. Technical (e.g., SQL, Python, A/B testing, ML pipelines, system design) and functional (e.g., roadmap, pricing, GTM, lifecycle marketing, experimentation) get the bulk of the weight. Behavioral (e.g., stakeholder management, cross-functional leadership) capped at **2 items max** per role and only if the JD explicitly emphasizes them.

## The loop (per role, internal — don't show raw agent output)

For each role in scope, run this once:

1. **Agent A drafts** the full role section (description + bullets + skills). Read `agent-a-writer.md` for the prompt template; substitute placeholders.
2. **Agent B sniff-tests** the draft against the original CV evidence + JD. Read `agent-b-recruiter.md` for the prompt template. Output is `ACCEPT` or `REVISE: <numbered list of issues>`.
3. If `ACCEPT`: ship the draft as final.
4. If `REVISE`: Agent A redoes only the flagged bullets/lines, not the whole section. **One round only.** After A's revision, ship. Don't re-spawn B.

Process roles sequentially. Don't pause between roles unless the user asked for that explicitly.

## Output

Write to `outputs/application-roles-{company-slug}.md`. One `## {Company}` heading per company; if the user held multiple roles at one company, nest them under it with `### {Role Title}` subheadings.

At the top of the file, add a 3-line preamble:

```
# Application content — {Role} at {Company}
JD source: {path or "pasted"} | Generated: {YYYY-MM-DD} | Scope: {N roles}
Each role: 2-line description, 4-6 bullets, transferrable skills list.
```

After writing, surface the file with `present_files` and a one-line summary per role:

```
Microsoft (Senior PM, Windows Experimentation): 5 bullets, 11 skills. B verdict: ACCEPT.
Amazon (Senior PM, Sponsored Search): 6 bullets, 13 skills. B verdict: REVISE → fixed.
…
```

Don't dump the full `.md` content into chat. Let the user open the file.

## Voice rules (Agent A reads before drafting)

The output must read as human-written, not AI. Direct, polished, plain. Sounds like a sharp PM wrote it on a flight.

**No em dashes.** Use periods, commas, semicolons. The #1 AI tell.

**AI-favorite words to avoid:** leveraging, utilizing, comprehensive, nuanced, robust, seamless, holistic, synergies, transformative, world-class, results-oriented, passionate, foster, unlock, end-to-end, drive (as filler), elevate, spearhead.

**Hedge verbs to avoid:** helped, contributed to, assisted, supported, was involved in, played a role in.

**Description clichés to avoid:** experienced leader, track record of, proven ability to, passionate about, results-driven, team player, excellent collaborator, strategic thinker, excellent executor, dynamic.

**Bullets:**
- Achievement first. What was built, launched, grown, shipped, decided. Verb-first.
- One claim per bullet.
- Quantified only with metrics that exist in the original CV. Never invent a number.
- "Led" needs evidence in the CV.

**JD-keyword budget per bullet:** Max **2** JD-vocabulary keywords per bullet, of which **at most 1 may be an extrapolation**. The rest must trace directly to the CV. An extrapolation is a JD-vocabulary term naming a capability **inherently implied** by the work the CV describes, even if not stated verbatim. "Ranking" or "retrieval" is fair extrapolation when the CV describes a search ads platform; "production-grade ML" is fair when the CV says you shipped an ML system. **Named techniques are NOT extrapolations and require explicit CV support:** semantic search, learning-to-rank, MAB, RAG, transformer fine-tuning, named architectures, named ML methods. If a bullet reads as a keyword list with a verb, rewrite.

**Skills line:**
- ATS-heavy keywording is welcome here. Broader extrapolation than bullets is fine.
- Skills can be supported by EITHER (a) the role's bullet evidence OR (b) the candidate's CV-level skills sections (Technical, AI & ML, Product & Strategy). The bullets aren't expected to enumerate every skill used in the role.
- Re-order per JD priority (most relevant first).
- Keep technical and functional ahead of behavioral.

## Authenticity guardrails

Every claim in every section must be either traceable to the original CV or fall within the per-bullet extrapolation budget. Specifically:
- Verb scope matches CV scope (don't upgrade "contributed to" → "led").
- Every metric a