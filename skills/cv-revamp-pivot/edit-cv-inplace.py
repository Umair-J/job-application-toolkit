#!/usr/bin/env python3
"""
edit-cv-inplace.py — Apply text replacements to the user's CV .docx in place.

Preserves the existing template: fonts, sizes, colors, bold runs, indentation,
bullet styling, paragraph spacing, section order. Only the text content of
matched paragraphs changes.

Scope lock: by default, only paragraphs inside the Summary block, the
TECHNICAL SKILLS section, or under MICROSOFT role headers are eligible for
replacement. Any change targeting a paragraph outside these zones is refused.

Usage:
    python3 edit-cv-inplace.py \
        --input  "/path/to/<your-cv> (company).docx" \
        --changes /path/to/changes.json \
        [--allow-out-of-scope]   # disables the scope lock (NOT recommended)

changes.json format:
    {
        "replacements": [
            {
                "find":    "<exact text of paragraph to replace>",
                "replace": "<new text>",
                "section": "summary" | "skills" | "microsoft"
            },
            ...
        ]
    }

The script:
    1. Loads the docx.
    2. Walks paragraphs once, building a section-tag for every paragraph.
    3. For each replacement, finds the paragraph whose text exactly matches
       `find`. If multiple match, the first is used. If none match, the script
       aborts (it prints the closest matches it found, for diagnosis).
    4. Verifies the matched paragraph's section tag matches `section`.
    5. Replaces the paragraph's text by clearing all runs and writing one new
       run that copies the font name, size, bold/italic state, and color from
       the FIRST run of the original paragraph.
    6. Saves over the input file.

Exit codes:
    0  success
    1  one or more replacements failed (no save performed)
    2  bad arguments or file not found
"""

import argparse
import copy
import json
import re
import sys
from pathlib import Path

try:
    from docx import Document
except ImportError:
    print("ERROR: python-docx not installed. Run: pip install python-docx --break-system-packages", file=sys.stderr)
    sys.exit(2)


SECTION_PATTERNS = {
    "summary":   re.compile(r"^Product leader with", re.IGNORECASE),
    "skills":    re.compile(r"^TECHNICAL SKILLS", re.IGNORECASE),
    "microsoft": re.compile(r"^MICROSOFT\s*[-–]\s*UNITED STATES", re.IGNORECASE),
}

SECTION_TERMINATORS = re.compile(
    r"^(WORK EXPERIENCE|AMAZON|JAZZ|AI PROJECTS|EDUCATION|TECHNICAL SKILLS)",
    re.IGNORECASE,
)


def tag_sections(paragraphs):
    """Return a list of section-tags, one per paragraph.

    Tags: 'summary', 'skills', 'microsoft', or 'other'.
    """
    tags = []
    current = "header"
    for p in paragraphs:
        text = p.text.strip()

        # Detect Summary opening (first line that starts with "Product leader")
        if SECTION_PATTERNS["summary"].match(text):
            current = "summary"
            tags.append("summary")
            continue

        # Detect Skills section opener
        if SECTION_PATTERNS["skills"].match(text):
            current = "skills"
            tags.append("skills")
            continue

        # Detect Microsoft section opener
        if SECTION_PATTERNS["microsoft"].match(text):
            current = "microsoft"
            tags.append("microsoft")
            continue

        # Section terminators move us to 'other' (or to the matched section)
        if current == "summary" and text and not SECTION_PATTERNS["summary"].match(text):
            # Summary ends as soon as we hit a header line like WORK EXPERIENCE
            if SECTION_TERMINATORS.match(text):
                current = "other"
                tags.append("other")
                continue
        if current == "microsoft":
            # Microsoft section ends when we hit the next top-level company header
            if re.match(r"^(AMAZON|JAZZ|AI PROJECTS|EDUCATION|TECHNICAL SKILLS)", text, re.IGNORECASE):
                current = "other"
                tags.append("other")
                continue
        if current == "skills":
            # Skills runs to end of document; nothing terminates it in this template.
            pass

        tags.append(current if current in ("summary", "skills", "microsoft") else "other")

    return tags


def normalize(s):
    """Collapse whitespace for fuzzy matching."""
    return re.sub(r"\s+", " ", s.strip())


def find_paragraph(paragraphs, tags, find_text, expected_section):
    """Return the index of the paragraph matching find_text in expected_section.

    Returns -1 if no match.
    """
    target = normalize(find_text)
    candidates = []
    for i, p in enumerate(paragraphs):
        if tags[i] != expected_section:
            continue
        if normalize(p.text) == target:
            return i
        # Track partial matches for diagnostics
        if target[:40] and target[:40] in normalize(p.text):
            candidates.append((i, p.text))

    if candidates:
        sys.stderr.write(f"  Closest matches found in section '{expected_section}':\n")
        for i, t in candidates[:3]:
            sys.stderr.write(f"    [paragraph {i}] {t[:120]}...\n")
    return -1


def replace_paragraph_text(paragraph, new_text):
    """Clear runs in `paragraph` and write `new_text` with the original first run's formatting."""
    if not paragraph.runs:
        # No runs (rare for a non-empty paragraph) — just add one.
        paragraph.add_run(new_text)
        return

    template_run = paragraph.runs[0]
    # Capture formatting we want to preserve.
    font_name  = template_run.font.name
    font_size  = template_run.font.size
    bold       = template_run.bold
    italic     = template_run.italic
    underline  = template_run.underline
    color_rgb  = template_run.font.color.rgb if template_run.font.color and template_run.font.color.rgb else None

    # Remove all runs from the paragraph.
    p_element = paragraph._element
    for r in list(p_element.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r")):
        p_element.remove(r)

    # Add a single new run with the captured formatting.
    new_run = paragraph.add_run(new_text)
    if font_name:
        new_run.font.name = font_name
    if font_size:
        new_run.font.size = font_size
    if bold is not None:
        new_run.bold = bold
    if italic is not None:
        new_run.italic = italic
    if underline is not None:
        new_run.underline = underline
    if color_rgb is not None:
        new_run.font.color.rgb = color_rgb


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input",   required=True, help="Path to the .docx to edit (in place).")
    ap.add_argument("--changes", required=True, help="Path to the changes.json file.")
    ap.add_argument("--allow-out-of-scope", action="store_true",
                    help="Disable the section scope lock (NOT recommended).")
    args = ap.parse_args()

    in_path  = Path(args.input)
    chg_path = Path(args.changes)

    if not in_path.is_file():
        print(f"ERROR: input file not found: {in_path}", file=sys.stderr)
        sys.exit(2)
    if not chg_path.is_file():
        print(f"ERROR: changes file not found: {chg_path}", file=sys.stderr)
        sys.exit(2)

    changes = json.loads(chg_path.read_text(encoding="utf-8"))
    replacements = changes.get("replacements", [])
    if not replacements:
        print("Nothing to do — changes.json has no replacements.")
        sys.exit(0)

    doc = Document(str(in_path))
    paragraphs = list(doc.paragraphs)
    tags = tag_sections(paragraphs)

    # Stage all edits first; only save if every one resolves.
    plan = []  # list of (paragraph_index, new_text) tuples
    failed = False

    for n, change in enumerate(replacements, start=1):
        find    = change["find"]
        replace = change["replace"]
        section = change.get("section", "").lower()

        if section not in ("summary", "skills", "microsoft") and not args.allow_out_of_scope:
            print(f"[{n}] REFUSED: section '{section}' is out of scope (allowed: summary, skills, microsoft).",
                  file=sys.stderr)
            failed = True
            continue

        idx = find_paragraph(paragraphs, tags, find, section)
        if idx < 0:
            print(f"[{n}] FAIL: could not find paragraph in section '{section}':\n    {find[:120]}...",
                  file=sys.stderr)
            failed = True
            continue

        plan.append((idx, replace))
        print(f"[{n}] OK: paragraph {idx} (section={section}) will be replaced.")

    if failed:
        print("\nABORT: one or more replacements failed; no changes saved.", file=sys.stderr)
        sys.exit(1)

    # Apply the staged edits.
    for idx, new_text in plan:
        replace_paragraph_text(paragraphs[idx], new_text)

    doc.save(str(in_path))
    print(f"\nSaved {len(plan)} replacements to {in_path}")
    sys.exit(0)


if __name__ == "__main__":
    main()
