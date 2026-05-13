---
name: cv-job-fit-analyzer
description: "Use this skill whenever the user wants to analyze how well their CV/resume fits a specific job role, assess job fit, identify skill gaps, or evaluate whether a role is right for them. Triggers include: any mention of 'job fit', 'CV analysis', 'resume fit', 'skill gap', 'am I a good fit', 'analyze my CV against this role', 'how does my resume match', 'should I apply', 'is this role right for me', or when the user provides both a CV/resume and a job description and asks for comparison or analysis. Also trigger when the user pastes a JD and asks how well it matches their background, or says things like 'rate my fit', 'what are my gaps', 'how competitive am I for this'. This skill focuses on technical depth and specialized skills (0→1 launches, system design, ML pipelines, etc.) and explicitly filters out generic skills like collaboration, teamwork, and communication. Do NOT use for cover letter writing (use the cover-letter skill), resume formatting, or general career advice unrelated to a specific role."
---

# CV–Job Fit Analyzer

A skill that critically evaluates how well a CV matches a specific job role. It focuses exclusively on **technical depth and specialized skills** — things like 0→1 product launches, system design, ML/AI pipelines, experimentation infrastructure, platform migrations — and deliberately filters out generic/soft skills (collaboration, communication, teamwork, stakeholder management) that every CV claims and no analysis can meaningfully differentiate.

## What This Skill Produces

A structured markdown analysis in chat containing:

1. **Role Snapshot** — company, title, seniority band, domain
2. **Hard Skills Extraction** — specialized requirements from the JD, filtered for technical depth
3. **Skill-by-Skill Rating Matrix** — each hard skill rated against the CV
4. **Gap Analysis** — where the CV falls short, with severity
5. **Seniority Calibration** — does the role match the candidate's experience level?
6. **Company & Domain Fit** — industry alignment, tech stack match, culture signals
7. **Red Flag Detection** — JD warning signs (unrealistic requirements, burnout signals, unclear scope)
8. **Overall Verdict** — fit score, go/no-go recommendation, and strategic advice

## Step 1: Gather Inputs

You need two things: a CV and a job description. Be flexible about how these arrive.

### CV Input (support both paths)

Check if the user has uploaded a file or if there's a file at a known path:

**Option A — Uploaded file:**
If the user uploads a CV (PDF, DOCX, or text), read it using the appropriate method:
- `.pdf`: Use the pdf-reading skill approach (`pdftotext` or `pypdf`)
- `.docx`: Use `pandoc` to convert to markdown
- `.txt` / `.md`: Read directly

```bash
# For PDF
pdftotext /mnt/user-data/uploads/cv.pdf - | head -500

# For DOCX
pandoc /mnt/user-data/uploads/cv.docx -t markdown
```

**Option B — Fixed path:**
If the user has previously told you where their CV lives (or it's in memory), check that path:
```bash
ls -la /mnt/user-data/uploads/
```

**Option C — Pasted in chat:**
If the user pastes their CV text directly, use that.

If no CV is available, ask: *"I'll need your CV to analyze — you can upload it as a PDF/DOCX, paste the text, or point me to where it's stored."*

### Job Description Input

The user can:
- Paste the full JD text in chat
- Upload a JD file (PDF, DOCX, screenshot)
- Provide a URL (use web_fetch to retrieve it)

If the JD is missing, ask: *"Please share the job description — paste it, upload the file, or give me the URL."*

### Optional Context

If the user provides additional context (e.g., "I'm particularly interested in the ML aspects" or "I'm worried about the industry switch"), factor that into the analysis.

## Step 2: Extract and Classify Skills from the JD

Parse the job description and extract requirements into two buckets:

### Bucket 1: Hard / Specialized Skills (ANALYZE THESE)

Extract only the **top 5 most critical** hard skills from the JD — the ones that would most differentiate a strong candidate from a weak one. If the JD lists 15 requirements, distill them down to the 5 that matter most for this specific role. Prioritize skills that are: (a) mentioned earliest or most prominently in the JD, (b) role-specific rather than team-generic, and (c) hardest to find in the candidate market. Look for:

- **Technical systems**: specific platforms, architectures, tech stacks, programming languages, cloud services
- **Domain expertise**: adtech, martech, fintech, healthtech, specific industry knowledge
- **Specialized methodologies**: 0→1 product launches, platform migrations, A/B testing infrastructure, ML model deployment, experimentation frameworks
- **Quantifiable scope signals**: P&L ownership, revenue targets, team sizes, user scale
- **Specialized tools/frameworks**: specific ML frameworks, data pipelines, orchestration tools, CI/CD systems
- **Regulatory/compliance knowledge**: GDPR, SOX, HIPAA, specific industry regulations
- **Business model expertise**: marketplace dynamics, SaaS metrics, advertising models, subscription economics

### Bucket 2: Generic / Soft Skills (IGNORE THESE)

Explicitly skip these — they're table stakes that every candidate claims and add no analytical value:

- Communication skills (written, verbal, presentation)
- Collaboration and teamwork
- Stakeholder management (unless paired with specific context like "C-suite" or "cross-functional with engineering")
- "Strong analytical skills" (without specifying what kind of analysis)
- Leadership (unless specifying scope: "led 50+ person org" is useful; "leadership skills" is not)
- Problem-solving (generic)
- Adaptability / flexibility
- Time management
- Attention to detail

**The filter rule**: If a skill could appear on literally any PM/tech job description unchanged, it's generic. Skip it. If it requires specific experience or domain knowledge, it's a hard skill. Analyze it.

## Step 3: Rate CV Against Each Hard Skill

For each of the **5 extracted hard skills**, rate the CV match using this scale:

| Rating | Symbol | Meaning |
|--------|--------|---------|
| **Strong Match** | 🟢 | CV demonstrates clear, relevant experience with concrete examples or metrics |
| **Partial Match** | 🟡 | CV shows adjacent or transferable experience but not a direct hit |
| **Gap** | 🔴 | CV has no meaningful evidence of this skill |
| **Overqualified** | 🔵 | CV significantly exceeds what the role asks for |

For each rating, provide a **one-line evidence note** citing the specific CV content (or lack thereof) that justifies the rating. Be brutally honest — the goal is to give the user a clear-eyed view, not to flatter.

**Example output format:**

```
### Skill Rating Matrix

| # | Requirement | Rating | Evidence |
|---|-------------|--------|----------|
| 1 | ML model deployment at scale | 🟢 Strong | CV: "Built ML pipeline serving 10M+ predictions/day at Microsoft" |
| 2 | Healthcare domain expertise | 🔴 Gap | No healthcare experience in CV; all experience is in adtech/martech |
| 3 | 0→1 product launch | 🟢 Strong | CV: "Led launch of 1P search ads platform at Amazon from concept to GA" |
| 4 | React/TypeScript frontend | 🟡 Partial | CV shows full-stack awareness but no explicit frontend framework experience |
| 5 | Series A startup experience | 🔴 Gap | All experience at large enterprises (Microsoft, Amazon) |
```

## Step 4: Seniority Calibration

Evaluate whether the role's seniority level matches the candidate's experience:

- **Role level signals**: title, years of experience asked, scope of ownership, reporting structure, team size
- **Candidate level signals**: years of experience, scope of past roles, team sizes managed, budget/revenue owned
- **Verdict**: One of:
  - ✅ **Well-calibrated** — role matches candidate's experience band
  - ⬆️ **Stretch role** — role is a level above; candidate would need to demonstrate growth potential
  - ⬇️ **Underleveled** — candidate's experience significantly exceeds role requirements; risk of boredom or rejection for overqualification
  - ↔️ **Lateral move** — similar level, different domain or company type

Include a brief explanation of why.

## Step 5: Company & Domain Fit Assessment

Analyze alignment across three dimensions:

### Domain Fit
- How closely does the company's industry match the candidate's experience?
- Is there a credible bridge between the candidate's domain and this company's?
- Would the candidate need significant ramp-up time on domain knowledge?

### Tech Stack / Platform Fit
- Does the technical environment match what the candidate has worked with?
- Are there transferable platform skills even if specific tools differ?

### Culture & Operating Model Signals
- Startup vs. enterprise pace
- Build vs. buy vs. optimize orientation
- IC-heavy vs. management-heavy role
- Any JD language that signals culture (move fast, data-driven, customer-obsessed, etc.)

## Step 6: Red Flag Detection

Scan the JD for warning signs that might indicate problems regardless of fit:

| Red Flag | Signal | What It Might Mean |
|----------|--------|--------------------|
| 🚩 **Kitchen sink JD** | 15+ hard requirements spanning multiple specializations | Unrealistic expectations; they don't know what they want |
| 🚩 **Wearing many hats** | "You'll do everything from strategy to execution to support" | Understaffed team; no clear role boundaries |
| 🚩 **Vague impact metrics** | No mention of what success looks like | Poorly defined role; hard to succeed or get promoted |
| 🚩 **Excessive urgency** | "Fast-paced", "thrive under pressure", "comfortable with ambiguity" x3 | Potential burnout culture |
| 🚩 **Title/scope mismatch** | Senior title but IC-level scope, or vice versa | Underleveled comp or overleveled expectations |
| 🚩 **No growth path** | No mention of team building, career development, or advancement | Dead-end role |
| 🚩 **Buzzword overload** | Heavy on trendy terms (AI-first, disruptive, revolutionary) without substance | Marketing-driven JD, unclear actual work |

Only flag red flags that are actually present. Don't manufacture concerns.

## Step 7: Cultural Fit Assessment

Analyze how the candidate's work history signals cultural alignment — or misalignment — with the hiring company. This goes beyond soft skills; it's about operating model, pace, decision-making style, and the kind of environment where the candidate has demonstrably thrived.

### What to evaluate:

**Operating pace & style**: Compare the candidate's employer history against the hiring company's signals. A candidate who has worked at Amazon (bias for action, ownership, disagree-and-commit) will pattern-match differently to a scrappy startup than a candidate whose entire career has been at slow-moving enterprises. Look for:
- Startup vs. enterprise background and how it maps to the hiring company
- Evidence of scrappiness: 0→1 launches, working with ambiguity, shipping fast
- Evidence of process orientation: governance, compliance, structured planning
- Does the candidate's style match what the JD signals?

**Company culture language mapping**: Many JDs embed culture signals in their values, language, and tone. Map these against the candidate's employer cultures:
- High-urgency language ("move fast", "drive urgency", "stay hungry") → look for Amazon/startup background
- Innovation language ("pioneer", "redefine", "first principles") → look for 0→1 or R&D experience
- Process language ("governance", "compliance", "stakeholder alignment") → look for enterprise/regulated industry background
- Scrappy/irreverent language ("normal f*cking sucks", "break the status quo") → look for non-corporate or high-growth experience

**Cultural bridge assessment**: When the candidate is moving between different company types (e.g., big tech → startup, B2C → B2B), assess:
- Which of the candidate's past employers most closely resembles the hiring company's culture?
- How recent is that culturally relevant experience? (more recent = stronger signal)
- Are there specific CV examples that demonstrate cultural adaptability?

**Output**: Rate cultural fit as one of:
- 🟢 **Strong cultural match** — candidate's recent employer culture closely mirrors the hiring company
- 🟡 **Partial match with bridge** — candidate has relevant cultural experience but not in their most recent role, OR has transferable cultural signals
- 🔴 **Cultural mismatch risk** — candidate's entire career is in a fundamentally different operating culture with no bridge

Include a brief explanation identifying which employer experience creates the cultural bridge and why.

## Step 8: Recency-Weighted Experience Assessment

The skill rating matrix (Step 3) treats all CV experience equally, but hiring managers don't. A strong match from 8 years ago at an irrelevant company counts for less than a partial match from the candidate's most recent role. This step re-evaluates the overall picture with recency weighting.

### How to weight experience:

Apply a recency multiplier to the skill ratings from Step 3:

| Experience tier | Weight | Rationale |
|----------------|--------|-----------|
| **Last 2-3 years** (most recent role) | **High** | This is what interviewers focus on. Recent experience at a credible company carries outsized signal. |
| **3-7 years ago** (prior role) | **Medium** | Still relevant, especially if it fills a gap the recent role doesn't cover. |
| **7+ years ago** (early career) | **Low** | Useful for narrative arc but rarely moves the needle on fit assessment. |

### What to re-evaluate:

1. **Review each skill rating from Step 3** and note which CV evidence is recent vs. old. A "Strong Match" backed entirely by a 10-year-old role is weaker than it appears. Conversely, a "Partial Match" from the most recent role is stronger than it appears.

2. **Assess the narrative arc**: Does the candidate's career trajectory point *toward* or *away from* what this role needs? A candidate whose most recent 5 years are in AI after 8 years in telecom is trending in the right direction — the recency of the AI work amplifies the fit. A candidate whose AI experience is from 6 years ago and who has since moved into operations is trending away.

3. **Identify the "most recent role premium"**: If the candidate's most recent employer is a high-signal company for this role (e.g., FAANG for a tech role, top SaaS company for a SaaS role), note this explicitly. Brand recognition of the most recent employer carries real weight in hiring decisions — it shouldn't, but it does, and a realistic analysis should acknowledge it.

4. **Recency-adjusted summary**: After re-evaluating, state whether recency weighting moves the overall assessment up, down, or keeps it neutral compared to the raw skill matrix. Be specific about why.

**Output**: A brief paragraph explaining how recency weighting affects the overall assessment, followed by an adjusted modifier:
- **⬆️ Recency boost**: Most relevant experience is recent; overall fit is stronger than the raw matrix suggests
- **➡️ Recency neutral**: Experience is evenly distributed across timeline; raw matrix is accurate
- **⬇️ Recency discount**: Most relevant experience is old; overall fit is weaker than the raw matrix suggests

## Step 9: ATS Auto-Filter Simulation

Modern ATS platforms (Workday, Greenhouse, Eightfold, HiredScore) run a deterministic three-layer pipeline — Parser → Knockouts → Scoring — before any human sees the application. The earlier steps in this skill assess *human-judgment* fit. This step simulates the *machine* gauntlet the CV must clear first. A CV can be a perfect human-judgment fit and still never reach a recruiter because it failed an ATS knockout or scored too low to surface in the ranked list.

Run all three layers explicitly. Show the work — the user needs to see exactly where the ATS will help, hurt, or auto-reject them, and which CV edits would move the needle.

### Layer 0: Parser sanity check

Before scoring anything, assess whether the CV will parse cleanly. Modern parsers (Sovren, Textkernel, Affinda) are good but not magic; layout issues silently downgrade extraction confidence, and low-confidence fields silently downgrade score or trigger auto-fail in cheaper systems.

Flag any of the following:

- Multi-column layouts, text inside images, or content in headers/footers
- Non-standard date formats ("Summer 2019", "Q3 '22") instead of "MM/YYYY"
- Skills buried only in prose with no dedicated Skills section
- Custom fonts or text rendered as graphics
- Tables used for layout rather than structured data

Output one of:
- ✅ **Parser-friendly** — clean structure, parseable dates, dedicated headers
- ⚠️ **Parser risk** — list specific concerns. Note that low parser confidence on a knockout field (e.g., dates) routes the application to a "needs review" queue in well-built ATS but can silently auto-fail it in cheap ones

### Layer 1: Knockout filter check (pass/fail, deterministic)

Extract every binary requirement the JD names and run a pure rules check against the CV. These rules auto-reject without any human judgment — they are the single biggest source of "I never heard back" outcomes.

| Knockout rule | Source from JD | CV evidence | Result |
|---|---|---|---|
| Work authorization | "Must be authorized to work in [country]" | [check CV / location / stated status] | ✅ / ❌ / ❓ |
| Minimum years experience | "X+ years of experience" | [sum of dates from CV] | ✅ / ❌ / ❓ |
| Education level | "Bachelor's / Master's / PhD required" | [highest degree on CV] | ✅ / ❌ / ❓ |
| Location / relocation | "Based in [city]" or "willing to relocate" | [CV location vs. role location] | ✅ / ❌ / ❓ |
| Required certifications | "PMP / CPA / AWS / [specific cert] required" | [certs section on CV] | ✅ / ❌ / ❓ |
| Industry experience floor | "Must have [N] years in [industry]" | [tagged role tenure] | ✅ / ❌ / ❓ |
| Language requirements | "Fluent in [language]" | [languages section] | ✅ / ❌ / ❓ |

If a rule isn't named in the JD, omit the row. If the CV is ambiguous on a stated rule, mark ❓ and explain — per the spec, low-confidence parser output on a knockout field should NOT auto-fail in well-designed ATS but DOES auto-fail in cheap ones, so flag it.

**Knockout verdict** (one of):
- 🟢 **Passes all knockouts** — application moves to scoring
- 🟡 **At-risk knockouts** — one or more rules are ambiguous; parser may auto-fail. Recommend explicit clarification on the CV or in the application form's free-text fields
- 🔴 **Hard fail on [rule]** — application will be auto-rejected regardless of fit. Call this out loudly and prominently. If the gap is curable (add a missing cert, clarify work auth in the application form, list the right city), say so explicitly. If it's a real years-of-experience or degree-level gap, the user should know they're applying into a void

### Layer 2: ATS score simulation (0–100)

If knockouts pass (or even if they don't — show the score anyway, but flag that knockouts gate access to the ranked list), compute a weighted score using the canonical ATS rubric from the spec. Show the math — the user needs to see exactly where points are won or lost so they can fix the CV.

```
ats_score = (
    0.40 * skills_score          +
    0.25 * title_seniority_score +
    0.20 * experience_score      +
    0.10 * education_score       +
    0.05 * content_quality_score
)
```

Compute each sub-score 0–100 and justify it in one or two sentences. Be explicit about where the multipliers come from.

**1. Skills score (0–100)** — for each of the top 5 hard skills extracted in Step 2:

```
skill_value = base_match × recency_multiplier × context_multiplier
```

| Component | Values |
|---|---|
| `base_match` | 1.0 exact match · 0.7 synonym/embedding match · 0.0 absent |
| `recency_multiplier` | 1.0 (used in last 2 yrs) · 0.7 (2–5 yrs) · 0.4 (5+ yrs) |
| `context_multiplier` | 1.0 in bullet with quantified outcome · 0.8 in bullet without metric · 0.4 only in skills section · 0.2 only in trainings/certs |

Sum across the 5 skills and normalize against total possible (5 × 1.0 × 1.0 × 1.0 = 5.0 → 100). Show a small worked table, e.g.:

```
| Skill                | Base | Recency | Context | Value |
|----------------------|------|---------|---------|-------|
| ML model deployment  | 1.0  | 1.0     | 1.0     | 1.00  |
| 0→1 product launch   | 1.0  | 0.7     | 1.0     | 0.70  |
| React/TypeScript     | 0.7  | 0.7     | 0.4     | 0.20  |
| Healthcare domain    | 0.0  | —       | —       | 0.00  |
| Series A startup     | 0.0  | —       | —       | 0.00  |
|                      |      |         | Total   | 1.90  |
| Skills score = 1.90 / 5.00 × 100 = 38                       |
```

**2. Title & seniority score (0–100)**
- Embedding-style similarity between candidate's most recent title and the JD title (high if both say "Senior PM"; lower for "PM Lead" vs. "Director of Product")
- Trajectory adjustment: +10 stepping up · 0 lateral · –15 stepping down
- Most recent title weighted 2–3× earlier titles

**3. Experience score (0–100)**
- Years of *relevant* experience only (roles tagged with overlapping skills/domain to the JD), not total years
- Industry/domain overlap bonus (FAANG → FAANG, B2B SaaS → B2B SaaS, adtech → adtech)
- Tenure pattern penalty if average tenure < 18 months at senior levels

**4. Education score (0–100)**
- Pass/fail boost if degree level meets the requirement
- Field-of-study relevance via embedding similarity (CS degree for an SWE role scores higher than English Lit)
- **Do not** factor institution tier — the spec explicitly disables this (compliance landmine, low predictive value)

**5. Content quality score (0–100)**
- Quantified-achievement density: % of bullets with concrete metrics
- Action-verb diversity (avoid "Led X" repeated 12 times)
- Length appropriate to seniority — too short under-signals, too long signals padding

**Final ATS score** — present the full breakdown:

```
ATS Score: 79/100
- Skills:          80 × 0.40 = 32.0
- Title/Seniority: 85 × 0.25 = 21.3
- Experience:      75 × 0.20 = 15.0
- Education:       80 × 0.10 =  8.0
- Content Quality: 60 × 0.05 =  3.0
                              ─────
                   Total:      79.3 → 79
```

### ATS verdict

Combine all three layers into a single ATS verdict:

- 🟢 **ATS-clear** — passes all knockouts, score ≥ 75. CV will surface to recruiters near the top of the ranked list
- 🟡 **ATS-borderline** — passes knockouts but score 50–74. CV reaches a human but won't be near the top. Recommend specific edits to lift the score (most common: surface a missing must-have skill with a quantified bullet in the most recent role, ensure JD keywords appear verbatim rather than as paraphrases, fix recency context by moving a relevant skill into the latest role's bullets)
- 🟠 **ATS-low** — passes knockouts but score < 50. CV likely buried in the ranked list. Significant rework needed before this is worth applying to
- 🔴 **ATS-rejected** — fails one or more knockouts. CV will not reach a human regardless of score. Either cure the knockout (add the cert, clarify work auth in the form, list the right city) or skip the role

**Critical reminder on what the ATS does and doesn't do**: per the spec, modern ATS systems *rank*, they don't auto-reject below a score threshold (doing so creates legal exposure under EEOC and EU AI Act). But knockout failures ARE deterministic auto-rejects. So the practical priority order is: (1) clear all knockouts at all costs, (2) optimize score high enough to land in the top N surfaced to recruiters.

### Concrete CV fixes

After producing the verdict, list 2–4 specific, actionable edits to the CV that would lift the ATS score or clear at-risk knockouts. These should be CV edits, not application strategy or cover-letter framing. Examples:
- "Move 'A/B testing' from the Skills section into your most recent Microsoft bullet — context multiplier goes from 0.4 to 1.0, lifting skills score by ~12 points"
- "JD lists 'experimentation platforms' verbatim; CV says 'controlled testing'. Add 'experimentation platform' as a parenthetical so the parser exact-matches"
- "Years-of-experience knockout is at-risk because the earliest date is ambiguous ('2013–present in tech'). Replace with explicit MM/YYYY ranges per role"
- "Add 'PMP (in progress)' to the certifications block to clear the at-risk PMP knockout — most ATS treat this as a soft pass when paired with target completion date"

These fix recommendations are this skill's deliverable, not a handoff to the cv-revamp skill — but the user may choose to feed them into cv-revamp-targeted afterwards.

## Step 10: Overall Verdict

Synthesize everything into a clear recommendation. The fit score should be a holistic judgment that incorporates all prior steps — not just the raw skill matrix count. Critically, the ATS auto-filter result (Step 9) is now a **gating factor**, not just a contextual modifier: a CV that fails ATS knockouts cannot earn a STRONG APPLY no matter how strong the human-judgment fit is, because the application will not reach a human.

### Fit Score
Rate overall fit on a 1–10 scale. The score must account for:
- The **skill rating matrix** (Step 3) as the baseline
- **Cultural fit** (Step 7) as a modifier — strong cultural alignment can elevate a candidate with some skill gaps; cultural mismatch can undermine an otherwise strong skill match
- **Recency weighting** (Step 8) as a modifier — recent, relevant experience at credible companies should boost the score; stale experience should temper it
- **ATS auto-filter** (Step 9) as a **gate and a modifier** — see ATS adjustment rules below
- **Seniority calibration** (Step 4) and **domain fit** (Step 5) as contextual factors

**ATS adjustment rules** (apply these mechanically, not subjectively):
- 🔴 **ATS-rejected** (knockout fail): cap fit score at **4/10** and cap recommendation at **🟠 SELECTIVE APPLY** *only if* the knockout is curable (add a cert, clarify location/auth in the form). If the knockout is not curable, force **🔴 SKIP**
- 🟠 **ATS-low** (passes knockouts, score < 50): subtract **1.0** from the fit score
- 🟡 **ATS-borderline** (passes knockouts, score 50–74): subtract **0.5** from the fit score
- 🟢 **ATS-clear** (passes knockouts, score ≥ 75): no penalty; if score ≥ 90, add **+0.5** as a recruiter-surfacing bonus

When presenting the score, briefly show the math: state the baseline from the skill matrix, then explain how cultural fit, recency weighting, and the ATS check moved it up or down. For example: "Baseline from skill matrix: 6/10 (3 strong, 1 partial, 1 gap). Cultural fit boost: +0.5 (Amazon culture maps well to this company's pace). Recency boost: +0.5 (all relevant AI experience is from the last 3 years). ATS check: passes all knockouts, score 78 (🟢 clear) → no penalty. **Adjusted score: 7/10.**"

A knockout-fail example: "Baseline from skill matrix: 8/10. Cultural fit: +0.5. Recency: +0.5. ATS check: ❌ hard fail on PMP cert requirement (curable) → fit score capped at 4/10, recommendation capped at SELECTIVE APPLY pending cert addition. **Adjusted score: 4/10.**"

Rubric:
- **9–10**: Exceptional fit. CV checks nearly every box. Strong candidate.
- **7–8**: Good fit. Most key skills match, gaps are bridgeable. Worth applying.
- **5–6**: Moderate fit. Some strong matches but notable gaps. Apply if the role is compelling for other reasons (company, growth, domain interest).
- **3–4**: Weak fit. Significant gaps in core requirements. Apply only as a stretch.
- **1–2**: Poor fit. Fundamental misalignment. Probably not worth the time.

### Go / No-Go Recommendation
One of:
- **🟢 STRONG APPLY** — great fit, prioritize this application (requires ATS-clear)
- **🟡 APPLY WITH STRATEGY** — good fit but needs specific positioning; note what to emphasize
- **🟠 SELECTIVE APPLY** — moderate fit, OR strong fit blocked by a curable ATS knockout; only if the opportunity is particularly attractive
- **🔴 SKIP** — poor fit OR uncurable ATS knockout; time better spent elsewhere

### Strategic Notes
- What to emphasize in the application to maximize perceived fit
- Which gaps to proactively address in the cover letter
- Any narrative framing that strengthens the candidacy (e.g., "position the Amazon→Microsoft arc as scaling from launch to optimization")
- **ATS-specific actions**: any knockouts to cure before submitting, any high-leverage CV edits from Step 9's fix list to make first

## Output Format

Present the full analysis as structured markdown in chat. Use this template:

```markdown
---

## 🔍 CV–Job Fit Analysis

**Role:** [Title] at [Company]
**Analysis Date:** [Date]
**Fit Score:** X/10 | **Recommendation:** [Go/No-Go with emoji]
**ATS Auto-Filter:** [🟢 Clear / 🟡 Borderline / 🟠 Low / 🔴 Rejected] · Knockouts: [PASS/FAIL] · Score: XX/100

**Summary:** [3 sentences max. First sentence: overall fit verdict in plain language, with explicit mention of the ATS result (e.g., "Strong human fit but blocked at the ATS knockout layer by..."). Second sentence: the candidate's strongest advantage for this role. Third sentence: the single biggest risk or gap — call out an ATS knockout failure here if there is one. Keep it direct and actionable — this is the TL;DR a busy person reads before deciding whether to scroll further.]

---

### 1. Role Snapshot
[Brief description of role, level, domain]

### 2. Top 5 Requirements & Skill Ratings
[Combined: list the 5 key requirements as a rating table — no separate "requirements extracted" section. Note that generic skills were filtered out.]

| # | Requirement | Rating | Evidence |
|---|-------------|--------|----------|
| 1 | ... | 🟢/🟡/🔴/🔵 | ... |
| 2 | ... | ... | ... |
| 3 | ... | ... | ... |
| 4 | ... | ... | ... |
| 5 | ... | ... | ... |

**CV Technical Skills Check:** Review the candidate's listed technical skills section (tools, certifications, frameworks, languages) and assess how well they align with this specific role. This is a separate lens from the experience-based ratings above — it checks whether the candidate's stated toolkit matches what the role needs. Call out: (a) which listed skills are directly relevant and strengthen the application, (b) which important skills for the role are missing from the skills section, and (c) any listed skills that are irrelevant or could dilute the narrative for this particular role. Keep this to 2-3 sentences max.

### 3. Seniority Calibration
[From Step 4]

### 4. Company & Domain Fit
[From Step 5]

### 5. Red Flags
[From Step 6 — or "No significant red flags detected" if clean]

### 6. Cultural Fit
[From Step 7 — cultural alignment assessment with specific employer-to-company mapping]

### 7. Recency-Weighted Assessment
[From Step 8 — how recency weighting adjusts the raw skill matrix picture]

### 8. ATS Auto-Filter Check
[From Step 9 — show all three layers explicitly]

**Layer 0 — Parser:** [✅ Parser-friendly / ⚠️ Parser risk + concerns]

**Layer 1 — Knockouts:**

| Rule | JD source | CV evidence | Result |
|------|-----------|-------------|--------|
| ... | ... | ... | ✅/❌/❓ |

Knockout verdict: [🟢 Passes / 🟡 At-risk / 🔴 Hard fail on X]

**Layer 2 — ATS Score:**

[Skills sub-score worked table — base × recency × context per skill]

```
ATS Score: XX/100
- Skills:          XX × 0.40 = XX.X
- Title/Seniority: XX × 0.25 = XX.X
- Experience:      XX × 0.20 = XX.X
- Education:       XX × 0.10 = XX.X
- Content Quality: XX × 0.05 = XX.X
                              ─────
                   Total:      XX.X → XX
```

**ATS Verdict:** [🟢 Clear / 🟡 Borderline / 🟠 Low / 🔴 Rejected] — [one-sentence justification]

**Concrete CV Fixes** (highest leverage first):
1. ...
2. ...
3. ...

### 9. Score Breakdown & Strategic Notes

**Score Breakdown:** Baseline X from skill matrix, +/- X cultural fit, +/- X recency, +/- X ATS adjustment ([🟢/🟡/🟠/🔴 + reason]) = X/10
**Strategic Notes:**
[What to emphasize, which gaps to address, narrative framing suggestions, ATS-specific actions to take before submitting]

---
```

## Edge Cases

- **Very short JD**: Ask the user if they have more context about the role. Analyze what's available but note that the assessment is limited by the JD's brevity.
- **Multiple JDs at once**: Process one at a time unless the user explicitly asks for a comparison. If comparing, create a summary table at the end.
- **Career changer**: Assess transferable skills generously in the partial-match category but be honest about gaps. Note domain ramp-up time.
- **Overqualified candidate**: Flag this clearly. Being overqualified is a real risk — some companies filter these candidates out. Suggest how to frame the application if they still want to apply.
- **CV is thin on metrics**: Note this as a meta-observation. Suggest the user add quantifiable outcomes where possible, independent of this specific role.
- **JD is clearly a bad JD**: If red flags are severe (5+ flags), say so. Sometimes the best advice is "this JD is a mess — proceed with caution or ask for clarification before applying."
