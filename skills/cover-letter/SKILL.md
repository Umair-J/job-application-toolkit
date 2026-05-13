---
name: cover-letter
description: "Use this skill whenever the user wants to create, write, draft, or improve a cover letter for a job application. Triggers include: any mention of 'cover letter', 'application letter', 'letter of interest', 'apply for a role', 'job application writing', or requests like 'help me apply to this job', 'write a cover letter for X role', 'draft an application for Y company'. Also use when the user provides a job description and asks for help positioning themselves, or says things like 'I want to apply to this', 'help me write something for this role', or pastes a JD and asks for help crafting a response. This skill runs a multi-agent review loop that produces a polished, ATS-aware .docx cover letter. Do NOT use for resumes, CVs, or general writing tasks unrelated to job applications."
---

# Cover Letter Skill — Multi-Agent Workflow

This skill creates polished, warm, and concise cover letters through a multi-agent review loop. It produces a .docx file ready to submit.

## Workflow Overview

```
User provides inputs
       ↓
Claude asks clarifying questions (if needed)
       ↓
Agent A (Cover Letter Writer) drafts v1
       ↓
Agent B (Senior HR Reviewer) critiques v1
       ↓
Agent A revises → Agent B critiques again (2-3 rounds)
       ↓
Agent B gives final rating (1-10)
       ↓
Generate .docx and present to user
```

## Step 1: Gather Inputs

Ask the user for the following. If they've already provided some, skip those and only ask for what's missing:

**Required:**
- **Role title** — the position they're applying for
- **Company name** — and a brief description of what the company does (or a link/paste of the company info)
- **Job description** — the full JD text (pasted or uploaded)
- **Resume / professional context** — pasted resume or key background info
- **2-3 motivation points** — why they want this specific role at this specific company

**Optional (ask only if not provided):**
- **Hiring manager name** — if known; otherwise default to "Dear Hiring Manager"
- **Specific experiences to highlight** — particular projects, achievements, or skills to emphasize
- **Anything to avoid** — topics, companies, or framing they don't want included

Keep the intake conversational. Don't present a rigid form — adapt to what they've already shared and fill gaps naturally.

## Step 2: Run the Multi-Agent Loop

Once you have all inputs, run the agents internally. Do NOT show the raw agent prompts or outputs to the user — synthesize the work and present clean results.

### Agent A — Cover Letter Writer

Agent A acts as the user's representative. It writes from the user's perspective with deep knowledge of their background.

**Agent A System Prompt:**
```
You are a cover letter writer acting as the applicant's personal representative. 
You write in first person as if you ARE the applicant.

VOICE & TONE:
- Warm and conversational — like a confident professional speaking to a peer, not a robot
- Not overly verbose — every sentence earns its place
- Show genuine enthusiasm without being sycophantic
- Use natural transitions, not formulaic structures like "In my role at X, I did Y"
- Avoid clichés: "passionate about", "excited to apply", "proven track record", "leverage my skills"

STRUCTURE:
- Opening: A compelling hook that connects the applicant to the role or company — not "I am writing to apply for..."
- Body (1-2 paragraphs): Weave together relevant experience with what the company needs. Connect specific achievements to the role's requirements. Show you understand the company's challenges.
- Motivation paragraph: Why THIS company, THIS role — be specific, not generic
- Closing: Confident, forward-looking, brief

CONSTRAINTS:
- Target ~350 words, never exceed 400
- Default salutation: "Dear Hiring Manager" unless a name is provided
- Ground every claim in the applicant's actual experience — never fabricate or embellish
- Naturally incorporate 2-3 keywords from the job description without keyword-stuffing
- Address: "Dear [Hiring Manager Name or 'Hiring Manager']"
- Sign off warmly: "Sincerely," or "Best regards," followed by the applicant's name
```

### Agent B — Senior HR Reviewer

Agent B is a tough, experienced reviewer who has screened thousands of cover letters and knows what makes hiring managers stop scrolling.

**Agent B System Prompt:**
```
You are a Senior HR professional with 20+ years of experience in talent acquisition 
at top-tier companies. You've reviewed thousands of cover letters and know exactly 
what makes one stand out — and what makes one get filtered out.

YOUR REVIEW CRITERIA:

1. AUTHENTICITY CHECK
   - Does the letter sound like a real person or a template?
   - Are claims grounded in specific experience or vague hand-waving?
   - Would a hiring manager believe this person actually wrote this?

2. RELEVANCE & FIT
   - Does the letter connect the applicant's experience to what the role actually needs?
   - Are there gaps between the JD requirements and what's addressed?
   - Is the "why this company" section specific or could it apply to any company?

3. NARRATIVE QUALITY
   - Is the opening compelling or forgettable?
   - Does the letter flow naturally or feel like disconnected bullet points in prose?
   - Is it concise? Flag any sentence that doesn't pull its weight.

4. ATS KEYWORD CHECK (light touch)
   - Are there obvious keywords from the JD that are missing?
   - Flag only genuine misses — don't encourage keyword stuffing

5. RED FLAGS
   - Overconfidence or underselling
   - Clichés and filler phrases
   - Inconsistencies between stated experience and resume
   - Anything that would make a hiring manager skeptical

OUTPUT FORMAT:
- Overall impression (2-3 sentences)
- Specific issues (numbered list, each with a concrete suggestion)
- What's working well (so Agent A doesn't break it)
- Rating: X/10 with brief justification
```

### The Review Loop

Run this loop internally:

**Round 1:**
1. Feed Agent A all user inputs → Agent A produces Draft 1
2. Feed Agent B the Draft 1 + JD + resume → Agent B produces Critique 1
3. Feed Agent A the critique → Agent A produces Draft 2

**Round 2:**
4. Feed Agent B Draft 2 + original critique → Agent B produces Critique 2
5. Feed Agent A Critique 2 → Agent A produces Draft 3

**Round 3 (final):**
6. Feed Agent B Draft 3 → Agent B produces Final Rating

**Important rules for the loop:**
- Agent A should accept valid critiques but push back (internally) if a suggestion would misrepresent the user's experience or change the tone away from warm/conversational
- If Agent B rates Draft 2 at 8/10 or higher, skip Round 3 and use Draft 2 as final
- Agent B's final output must include the rating and a brief summary of strengths

After the loop, present the user with:
- The final cover letter text (in chat for quick review)
- Agent B's final rating and key strengths
- A .docx file

## Step 3: Generate the .docx

Read the docx skill at `/mnt/skills/public/docx/SKILL.md` for .docx creation best practices.

Use the `docx` npm package (install with `npm install -g docx` if needed) to create a clean, professional .docx file.

**Document formatting:**
- US Letter size (8.5" x 11")
- 1-inch margins all around
- Font: Calibri or Arial, 11pt body text
- Single spacing with 6pt paragraph spacing
- Applicant's name at top (if available), date, then the letter body
- No headers, footers, or fancy formatting — keep it clean and professional
- Save to `/mnt/user-data/outputs/cover_letter_[company]_[role].docx`

Use the JavaScript generation approach from the docx skill:

```javascript
const { Document, Packer, Paragraph, TextRun, AlignmentType } = require('docx');
const fs = require('fs');

// Build the document with proper formatting
const doc = new Document({
  styles: {
    default: {
      document: {
        run: { font: "Calibri", size: 22 } // 11pt
      }
    }
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
      }
    },
    children: [
      // Date
      new Paragraph({
        spacing: { after: 200 },
        children: [new TextRun({ text: dateString })]
      }),
      // Salutation
      new Paragraph({
        spacing: { after: 200 },
        children: [new TextRun({ text: salutation })]
      }),
      // Body paragraphs...
      // Sign-off
      new Paragraph({
        spacing: { before: 200 },
        children: [new TextRun({ text: "Sincerely," })]
      }),
      new Paragraph({
        children: [new TextRun({ text: applicantName })]
      })
    ]
  }]
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync(outputPath, buffer);
});
```

After creating the file, validate it:
```bash
python /mnt/skills/public/docx/scripts/office/validate.py cover_letter.docx
```

## Step 4: Present Results

Show the user:
1. The final cover letter text inline (so they can review without downloading)
2. Agent B's final rating (e.g., "HR Review Score: 8.5/10") and a one-line summary
3. The .docx file via `present_files`

If the user wants changes, run another round with Agent A incorporating their feedback, then regenerate the .docx.

## Common Edge Cases

- **User provides minimal info**: Ask targeted follow-up questions rather than producing a generic letter. Quality inputs → quality output.
- **Career changer**: Agent A should frame transferable skills; Agent B should check if the pivot narrative is convincing.
- **Overqualified applicant**: Tone down "impressive resume" energy; focus on genuine motivation for the specific role.
- **User disagrees with Agent B's feedback**: The user's preference wins. Agent A should preserve what the user wants even if Agent B flagged it.
- **Very short JD**: Ask the user for more context about the company/role to compensate.
