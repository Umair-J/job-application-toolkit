# Job Application Toolkit

A Claude Code skill suite that tailors CVs, application forms, and cover letters to specific job postings, optimized for both human recruiter readability and modern ATS / AI screening pipelines.

## What It Does

- **Decide whether to apply.** `cv-job-fit-analyzer` reads your CV against a JD and returns a fit score, skill matrix, ATS knockout check, and a go / no-go.
- **Tailor your CV in place.** `cv-revamp-targeted` and `cv-revamp-pivot` edit your existing `.docx` directly, preserving fonts, section order, and bullet styling. No regeneration, no template drift.
- **Fill the per-role boxes on application forms.** `application-role-drafter` produces one polished section per role for Workday / Greenhouse / Lever / iCIMS forms.
- **Write the cover letter.** `cover-letter` reads the gaps surfaced by the CV revamp and addresses them, producing a `.docx` cover letter through a multi-agent review loop.
- **Anti-AI-tells throughout.** Every agent enforces a no-em-dash, no-buzzword-salad, no-summary-cliche style. Every claim has to trace back to evidence in the source CV; a JD-keyword extrapolation budget caps how much the rewrites can stretch.

## Why I Built It

Each application takes hours: re-reading the JD, re-positioning the CV, drafting the cover letter, filling in form fields, deciding whether the role is even worth applying to. This toolkit unbundles those steps into focused skills that share a common vocabulary (JD profile, positioning angle, UNSUPPORTED gap list) so the output of one skill becomes the input of the next.

## Demo

A typical application flow takes about 15-20 minutes from JD paste to submitted forms:

```
> /cv-job-fit-analyzer  (with JD pasted in)

  ## CV-Job Fit Analysis
  Role: Senior Product Manager at Stripe
  Fit Score: 7/10  |  Recommendation: APPLY WITH STRATEGY
  ATS Auto-Filter: Clear  |  Knockouts: PASS  |  Score: 81/100

  Top 5 Requirements & Skill Ratings
  | # | Requirement                      | Rating       | Evidence            |
  | 1 | Payments / platform API depth    | Strong       | ...                 |
  | 2 | 8+ years PM experience           | Strong       | 13 yrs on CV        |
  | 3 | Fintech domain                   | Partial      | adjacent, not core  |
  | 4 | Developer-platform mindset       | Strong       | ads APIs, AI tools  |
  | 5 | Series-stage startup experience  | Gap          | -                   |

  UNSUPPORTED (route to cover letter): fintech domain, startup-stage experience
```

The UNSUPPORTED list is the canonical handoff between skills: the CV revamp surfaces gaps that the cover letter has to address.

## Tech Stack

- **Runtime:** Claude Code skills (Markdown + agent prompt templates)
- **Document editing:** Python 3 + `python-docx` for in-place `.docx` edits that preserve fonts, runs, and template styling
- **PDF / DOCX ingestion:** `pdftotext`, `pandoc`
- **Cover-letter generation:** Node + `docx` npm package
- **Multi-agent pattern:** every CV/cover-letter skill uses a writer + recruiter + HR-exec sniff-test loop, with a final whole-CV reviewer

## Quick Start

```bash
git clone https://github.com/<your-user>/job-application-toolkit.git
cd job-application-toolkit
# Install as a Claude Code plugin (one of):
#   1) Drop the folder into your Claude plugins directory, OR
#   2) Symlink the skills/ subfolders into your skills directory
pip install python-docx
```

Then in Claude Code, invoke any skill by its trigger:

```
/cv-job-fit-analyzer     # decide whether to apply
/cv-revamp-targeted      # tailor for one JD (same industry/function)
/cv-revamp-pivot         # full overhaul for an industry/function/level change
/application-role-drafter # per-role text for application forms
/cover-letter            # cover letter for one role
```

## Usage

The recommended sequence per application:

1. `cv-job-fit-analyzer` produces a go / no-go and a named gap list.
2. `cv-revamp-targeted` (or `cv-revamp-pivot` for a real pivot) edits the CV `.docx` in place and logs UNSUPPORTED gaps.
3. `application-role-drafter` produces the per-role write-ups for the application form.
4. `cover-letter` reads the UNSUPPORTED list and fills those gaps in the letter.

Each skill prompts for its own inputs (JD text or path, positioning angle, etc.); none assume you have memory of the prior step.

## Project Structure

```
.claude-plugin/
  plugin.json                 Plugin manifest

skills/
  cv-job-fit-analyzer/        Read-only fit analysis; writes nothing
  cv-revamp-targeted/         Same-industry ATS pass on the .docx
    SKILL.md                  Orchestrator
    agent-a-writer.md         Drafting prompt
    agent-b-recruiter.md      Recruiter critique prompt
    agent-c-sniff-test.md     HR-exec sniff-test prompt
    agent-d-final-review.md   Whole-CV reviewer prompt
    cv-style-guide.md         Voice rules + keyword budget
    positioning-library.md    Five angle presets
    edit-cv-inplace.py        In-place .docx editor
  cv-revamp-pivot/            Full overhaul for industry / function / level pivots
    SKILL.md
    agent-b-recruiter.md
    agent-c-sniff-test.md
    agent-d-full-review.md
    agent-e-translator.md     Industry-vocabulary translator (pivot only)
    cv-style-guide.md
    vault-bootstrap.md        Optional career-highlights builder
    edit-cv-inplace.py
  application-role-drafter/   Per-role text for Workday / Greenhouse / Lever
    SKILL.md
    agent-a-writer.md
    agent-b-recruiter.md
  cover-letter/               Multi-agent loop -> .docx cover letter
    SKILL.md
    evals/
      evals.json              Sample evaluation prompts
```

## Design Notes

**Multi-agent loop, by design.** Every drafting skill uses the same A + B + C pattern: A drafts, B critiques as a recruiter, C sniff-tests for fabrication and voice. The point isn't accuracy from a single model pass; it's that two independent reviewers (B and C) reliably catch different categories of failure than a single self-review would.

**Fabrication firewall.** Every claim must trace to the source CV (or, for the pivot skill, a personal knowledge vault). Agents are explicitly forbidden from inventing metrics, scopes, teams, or responsibilities. A keyword extrapolation budget allows JD-vocabulary terms to be added only when the underlying capability is already implied by what the CV describes.

**In-place .docx editing.** The CV revamp skills don't regenerate the document. They open the existing `.docx` with `python-docx`, locate paragraphs by exact text match, and replace text while copying font, size, bold/italic state, and color from the original run. Section detection is structural (regex on headings), so the script doesn't care about the user's specific section names.

**Recency-weighted critique.** Reviewers apply 3x scrutiny to the most-recent role, 1.5x to the prior role, 1x to earlier roles. This mirrors how real hiring managers read CVs; recent experience at a credible company outweighs older experience even at the same scope.

**UNSUPPORTED list as a contract.** The CV revamp surfaces JD priorities that couldn't be landed authentically on the CV. The cover-letter skill reads that list and addresses those gaps explicitly, so nothing falls between the two artifacts.

## Status

Active. The toolkit is in production use for real applications. Skills are stable; the roadmap items below are queued, not in flight.

## Roadmap

- **cv-ats-simulator.** Standalone verification gate that runs after `cv-revamp-targeted`. JSON-only output to avoid the validator-triggering surface area we hit in earlier experiments.
- **portal-blurbs.** Application-question field answers (why-this-role, top accomplishments, behavioral prompts, career goals, salary framing). Strictly complementary to `application-role-drafter`, which handles the per-role work-history fields.

## License

MIT. See `LICENSE`.
