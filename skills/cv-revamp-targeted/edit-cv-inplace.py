#!/usr/bin/env python3
"""
edit-cv-inplace.py: Apply text replacements to the user's CV .docx in place.

Preserves template (fonts, sizes, colors, runs, indentation, bullets, spacing).
Section detection is structural (no hardcoded content anchors).

Sections recognized: summary, skills, microsoft, jazz, ai_projects.
Jazz and ai_projects are last-step keyword-overflow zones (see SKILL.md).

Usage:
    python3 edit-cv-inplace.py --input CV.docx --changes changes.json

changes.json:
    {"replacements": [
        {"find": "<exact text>", "replace": "<new>", "section": "summary"},
        ...
    ]}

Exit codes: 0 success, 1 replacement failure (no save), 2 bad args.
"""

import argparse
import json
import re
import sys
from pathlib import Path

try:
    from docx import Document
except ImportError:
    print("ERROR: pip install python-docx --break-system-packages", file=sys.stderr)
    sys.exit(2)

# Stable header patterns intrinsic to the CV template.
SKILLS_RE      = re.compile(r"^TECHNICAL SKILLS", re.IGNORECASE)
MICROSOFT_RE   = re.compile(r"^MICROSOFT\s*[-–—]\s*UNITED STATES", re.IGNORECASE)
AMAZON_RE      = re.compile(r"^AMAZON\s*[-–—]\s*UNITED STATES", re.IGNORECASE)
JAZZ_RE        = re.compile(r"^JAZZ\s+TELECOM", re.IGNORECASE)
AI_PROJECTS_RE = re.compile(r"^AI PROJECTS", re.IGNORECASE)
EDUCATION_RE   = re.compile(r"^EDUCATION", re.IGNORECASE)
WORK_RE        = re.compile(r"^WORK EXPERIENCE", re.IGNORECASE)

ALLOWED = ("summary", "skills", "microsoft", "jazz", "ai_projects")


def is_contact(text):
    if "@" in text:
        return True
    if "github.com" in text.lower() or "linkedin.com" in text.lower():
        return True
    if "|" in text and len(text) < 120:
        return True
    return False


def tag_sections(paragraphs):
    """Tag each paragraph: summary | skills | microsoft | jazz | ai_projects | other.
    Summary = first long non-contact paragraph before WORK EXPERIENCE."""
    tags = []
    current = "header"
    summary_found = False
    work_seen = False

    for p in paragraphs:
        text = p.text.strip()

        if SKILLS_RE.match(text):
            current = "skills"; tags.append("skills"); continue
        if MICROSOFT_RE.match(text):
            current = "microsoft"; tags.append("microsoft"); continue
        if JAZZ_RE.match(text):
            current = "jazz"; tags.append("jazz"); continue
        if AI_PROJECTS_RE.match(text):
            current = "ai_projects"; tags.append("ai_projects"); continue
        if AMAZON_RE.match(text):
            current = "other"; tags.append("other"); continue
        if EDUCATION_RE.match(text):
            current = "other"; tags.append("other"); continue
        if WORK_RE.match(text):
            work_seen = True; current = "other"; tags.append("other"); continue

        if not summary_found and not work_seen and current in ("header", "other"):
            if text and len(text) > 80 and not is_contact(text):
                current = "summary"; summary_found = True
                tags.append("summary"); continue

        tags.append(current if current in ALLOWED else "other")

    return tags


def normalize(s):
    return re.sub(r"\s+", " ", s.strip())


def find_paragraph(paragraphs, tags, find_text, expected_section):
    target = normalize(find_text)
    candidates = []
    for i, p in enumerate(paragraphs):
        if tags[i] != expected_section:
            continue
        if normalize(p.text) == target:
            return i
        if target[:40] and target[:40] in normalize(p.text):
            candidates.append((i, p.text))
    if candidates:
        sys.stderr.write(f"  Closest matches in '{expected_section}':\n")
        for i, t in candidates[:3]:
            sys.stderr.write(f"    [p{i}] {t[:120]}...\n")
    return -1


def replace_paragraph_text(paragraph, new_text):
    if not paragraph.runs:
        paragraph.add_run(new_text)
        return
    tr = paragraph.runs[0]
    fn, fs = tr.font.name, tr.font.size
    bold, ital, ul = tr.bold, tr.italic, tr.underline
    color = tr.font.color.rgb if tr.font.color and tr.font.color.rgb else None

    pe = paragraph._element
    for r in list(pe.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r")):
        pe.remove(r)

    nr = paragraph.add_run(new_text)
    if fn: nr.font.name = fn
    if fs: nr.font.size = fs
    if bold is not None: nr.bold = bold
    if ital is not None: nr.italic = ital
    if ul is not None: nr.underline = ul
    if color is not None: nr.font.color.rgb = color


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", required=True)
    ap.add_argument("--changes", required=True)
    ap.add_argument("--allow-out-of-scope", action="store_true",
                    help="Disable section scope lock (NOT recommended).")
    args = ap.parse_args()

    in_path = Path(args.input)
    chg_path = Path(args.changes)

    if not in_path.is_file():
        print(f"ERROR: input not found: {in_path}", file=sys.stderr); sys.exit(2)
    if not chg_path.is_file():
        print(f"ERROR: changes not found: {chg_path}", file=sys.stderr); sys.exit(2)

    changes = json.loads(chg_path.read_text(encoding="utf-8"))
    replacements = changes.get("replacements", [])
    if not replacements:
        print("Nothing to do."); sys.exit(0)

    doc = Document(str(in_path))
    paragraphs = list(doc.paragraphs)
    tags = tag_sections(paragraphs)

    plan = []
    failed = False

    for n, change in enumerate(replacements, start=1):
        find = change["find"]
        replace = change["replace"]
        section = change.get("section", "").lower()

        if section not in ALLOWED and not args.allow_out_of_scope:
            print(f"[{n}] REFUSED: section '{section}' out of scope (allowed: {', '.join(ALLOWED)}).",
                  file=sys.stderr)
            failed = True; continue

        idx = find_paragraph(paragraphs, tags, find, section)
        if idx < 0:
            print(f"[{n}] FAIL: paragraph not found in '{section}': {find[:120]}...",
                  file=sys.stderr)
            failed = True; continue

        plan.append((idx, replace))
        print(f"[{n}] OK: paragraph {idx} (section={section}) will be replaced.")

    if failed:
        print("\nABORT: replacement(s) failed; nothing saved.", file=sys.stderr); sys.exit(1)

    for idx, new_text in plan:
        replace_paragraph_text(paragraphs[idx], new_text)

    doc.save(str(in_path))
    print(f"\nSaved {len(plan)} replacements to {in_path}")


if __name__ == "__main__":
    main()
