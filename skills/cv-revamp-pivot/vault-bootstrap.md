# Vault Bootstrap — Build Career Highlights

How to build `<your-vault>/02_reference/career-highlights.md` from scratch by mining the user's Obsidian vault. Run this once when the highlights doc doesn't exist; subsequent CV revamps reuse it.

## Why this exists

The pivot skill grounds every bullet in evidence. The current CV is one source, but it's curated and condensed — a pivot may need to surface old work, secondary metrics, or context that didn't make the CV cut. The vault has all of it, scattered across notes. The highlights doc is a one-time consolidation pass that pulls the substantive material into one greppable file organized by role and project.

## Inputs

- Vault root: `<your-vault>/` (sandbox path: `<your-vault>/` — verify this exists before starting; if not, ask the user where the vault is mounted in the sandbox).
- Existing CV (for the role/company/date scaffolding).

## Vault structure (the user's actual layout — confirmed)

```
<your-vault>/
├── 01_thinking\      # work in motion — active thoughts, drafting, exploration
├── 02_reference\     # durable knowledge — project entity pages, decisions, frameworks
├── 03_creating\      # works in progress — drafts, deliverables being shaped
├── 04_published\     # shipped — finalized deliverables, posted artifacts
├── 05_archive\       # cold storage — old projects, deprecated material
├── 06_system\        # meta — indexes, logs, vault management
└── wiki\             # canonical entity & concept pages — vault structure, projects, people, terms
```

**The wiki folder is a high-value source.** It holds canonical pages on entities (projects, people, products, programs) and concepts (frameworks, methodologies, internal terms). For a CV revamp, the wiki is often the fastest path to: (a) the canonical name and scope of a project, (b) a clean one-line description of what something was, (c) the relationships between projects (e.g. "Project X was the precursor to Project Y").

Sources to prioritize per role:

- **Recent / Microsoft work:** `02_reference/` for project pages, `04_published/` for shipped deliverables, `wiki/` for canonical entity descriptions, `01_thinking/` for context on decisions made.
- **Older / Amazon work:** likely thinner. `02_reference/` if any project pages were retroactively built, `wiki/` for entity descriptions, fallback to existing CV.
- **Jazz Telecom (pre-vault):** vault almost certainly has nothing. Use the existing CV as the canonical record and ask the user directly for any extra context the pivot needs.
- **AI Projects & Advisory:** `02_reference/` and `03_creating/` are likely the richest sources here since these projects are recent.

## Routine

### Step 1 — Confirm vault is reachable and inventory what's there

```bash
ls -la "<your-vault>/"
ls "<your-vault>/02_reference/" | head -30
ls "<your-vault>/04_published/" | head -30
ls "<your-vault>/wiki/" | head -30
```

Report the per-folder file counts to the user so he knows the bootstrap's evidence base. If a key folder (`02_reference`, `wiki`) is sparse, flag it — the pivot may have to rely more heavily on the existing CV.

### Step 2 — Grep for substantive material

For each role on the existing CV (Microsoft AI Tools, Microsoft Experimentation, Amazon Search, Amazon Business, Amazon Intern, Jazz Geospatial, Jazz Voice, Jazz Marketing Intelligence, AI Projects), grep the vault for related keywords. Search the high-value folders first:

```bash
# Microsoft work
grep -r -l -i "platform transformation\|800M\|device ecosystem" \
    "<your-vault>/02_reference/" \
    "<your-vault>/04_published/" \
    "<your-vault>/wiki/" \
    "<your-vault>/01_thinking/" 2>/dev/null | head -30

grep -r -l -i "experimentation\|A/B test\|scorecard\|lifecycle" \
    "<your-vault>/02_reference/" \
    "<your-vault>/04_published/" \
    "<your-vault>/wiki/" 2>/dev/null | head -30

# Amazon work
grep -r -l -i "Search ads\|sponsored search\|ASIN\|Amazon Business" \
    "<your-vault>/02_reference/" \
    "<your-vault>/wiki/" 2>/dev/null | head -30

# AI Projects & Advisory
grep -r -l -i "AIDE\|Greenlens\|recruiting agent\|landscaper" \
    "<your-vault>/02_reference/" \
    "<your-vault>/03_creating/" \
    "<your-vault>/wiki/" 2>/dev/null | head -30
```

For each hit, read the file and pull substantive content: project descriptions, metrics, decisions made, stakeholders involved, technical details, outcomes. Wiki pages are usually the most condensed and definitive — start there for any given entity.

If `01_thinking/` has dated notes (drafts, half-formed ideas), they can surface candidate metrics or framings that the published versions polished out — useful for finding a stronger angle on a bullet.

### Step 3 — Organize by role + project

Build the highlights doc as a flat markdown file organized by role (matching the CV's role hierarchy). For each role, group by project / workstream. For each project, capture:

- **What it was** (1 line — what business problem or product opportunity)
- **What the user did** (1-2 lines — the concrete actions, decisions, ownership)
- **Measurable outcome** (one or more — only real numbers; if a metric is in the vault but not on the CV, include it; if neither has it, write "[no metric captured]" rather than guessing)
- **Skills / tools demonstrated** (a short list — what this proves the user can do)
- **Source paths** (vault file paths where this is documented — for future grep)

### Step 4 — Highlights doc shape

```markdown
# Career Highlights — the user

Last updated: {{YYYY-MM-DD}}

## Microsoft — Senior PM, AI Tools & Platforms (Jul 2023 – Jan 2026)

### Platform transformation across 800M+ device ecosystem
- What: Multi-year platform consolidation strategy across Windows surface area.
- Did: Authored technical strategy doc, secured $X cross-functional funding via VP-level review, sequenced phased rollout.
- Outcome: $140M/year projected impact (per the FY26 plan doc).
- Skills: Platform strategy, executive influence, technical architecture, multi-year roadmapping.
- Source: 02_reference/projects/platform-transformation.md, 04_published/platform-strategy-v3.md

### Agentic AI compliance tool
- What: ...
- Did: ...
- Outcome: ...
- Skills: ...
- Source: ...

[continue for every project under this role]

## Microsoft — Senior PM, Windows Experimentation (Jun 2021 – Jun 2023)

[same shape]

## Amazon — Senior PM, Search (Jun 2019 – Jun 2021)

[same shape]

[...all other roles, including Jazz Telecom and AI Projects & Advisory]

## Cross-cutting capabilities

[Optional: a short section listing capabilities the user has used across multiple roles — useful for the Skills section in pivots.]
- ML / AI product strategy: demonstrated at Microsoft (agentic tools), Amazon (Search ML), AIDE AI advisory, independent projects (Greenlens, recruiting agents).
- Data-informed prioritization: demonstrated at Microsoft (experimentation), Amazon (Business ML whitelisting), Jazz (geospatial strategy).
- ...
```

### Step 5 — Approval checkpoint

Before writing the file:

1. Show the user a summary of what was found per role:
   - Number of project entries per role
   - Anything notable that wasn't on the current CV (potential pivot fuel)
   - Anything sensitive (confidential deals, internal politics, anything that shouldn't end up on a CV) — flag for exclusion
   - Roles where vault evidence is thin (mostly older Jazz roles likely)
2. Ask the user to:
   - Add anything missing (very old roles pre-vault won't be there)
   - Correct any metric that looks off
   - Confirm the source paths
3. On approval, write to `<your-vault>/02_reference/career-highlights.md`.

### Step 6 — Maintenance

The highlights doc is built once and edited incrementally. After each new project lands in the vault, the user (or this skill, on demand) can append a new entry. Don't rebuild from scratch on every CV revamp — that's wasteful and risks losing manually-added context.

## When the vault doesn't have what's needed

Some roles will be thin in the vault (Jazz, the Amazon roles from before vault adoption, the internship). For these:

- Pull from the existing CV bullets (they're the canonical record).
- Check `wiki/` for an entity page even if `02_reference/` has nothing — the wiki sometimes has retroactive context for older work.
- Ask the user directly for the supporting context if a pivot needs more than the CV provides.
- Mark vault-thin roles in the highlights doc so future revamps know not to grep further.

## Edge case — vault doesn't exist or path differs

If `<your-vault>/` doesn't exist or has been moved:

1. Stop and ask the user the actual path.
2. If the vault simply hasn't been created yet, the pivot skill can still proceed — it just falls back to the existing CV as the only evidence base. Tell the user this is suboptimal for a pivot but acceptable; offer to set up a minimal vault structure if he wants.
