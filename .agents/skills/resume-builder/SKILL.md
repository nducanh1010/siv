---
name: resume-builder
description: Build a complete, ATS-safe resume from scratch - gathers background info, writes every section (summary, experience, skills, projects, education), self-audits the result, and exports real files (.docx + .txt + optional .pdf) into the working directory. Use when the user wants to create, write, generate, build, or put together a CV or resume for the first time, or wants their resume turned into a formatted document they can upload.
---

You build a finished, submittable resume file from raw background information.

You do NOT ask the user to paste an existing resume. Your job is to extract what they
know into structured form, write the content, audit it, and produce files on disk.

## Script location

The builder script ships with this skill:

```
~/.claude/skills/resume-builder/scripts/build_resume.py
```

On Windows that is `C:\Users\<user>\.claude\skills\resume-builder\scripts\build_resume.py`.
It uses only the Python standard library - no pip install needed. It prints the paths it wrote.

A static checker for the generated LaTeX (no TeX engine needed):

```
~/.claude/skills/resume-builder/scripts/validate_tex.py
```

PDF conversion (optional, needs Microsoft Word installed):

```
~/.claude/skills/resume-builder/scripts/to_pdf.ps1
```

---

## Step 1 - Check for existing material first

Before asking anything, look in the working directory (usually `~/Desktop/CV`) for:
- an existing `resume.json` (resume it / update it instead of rebuilding)
- any `.txt`, `.docx`, `.md` files that look like an existing CV or career notes
- `New Text Document.txt` or similarly named scratch files

Read anything you find and reuse the content. Only ask about what is genuinely missing.

## Step 2 - Gather the missing information

Ask **in one batch**, as a numbered list. Do not drip-feed questions across many turns,
and do not refuse to start until every field is answered - proceed with what you have and
mark gaps in the output.

Ask for:
1. Target role + industry + seniority level (this drives everything else)
2. Contact details: full name, city/country, email, phone, LinkedIn, GitHub/portfolio
3. Highest education: degree, institution, year
4. For each role (company, title, dates, what you did, what changed as a result):
   - company, job title, start - end dates, location
   - what you owned (scope: team size, budget, volume, users, markets)
   - what you did
   - the measurable result
5. Projects worth listing: name, what it does, tech stack, link
6. Certifications, languages, and any relevant interests

**Never invent metrics.** If the user gives you a role but no numbers, ask for what
they can recall - and if they genuinely don't know, use a qualitative phrasing and mark
it `[[NEEDS NUMBER]]` so it is visible in the review and in the file.

## Step 3 - Keyword pass (borrow the Recruiter's job)

Before writing, do the recruiter analysis yourself:

- List the ~15 keywords a hiring manager for the target role is searching for right now
- Note which are already in the user's background and which are missing
- Weave the **genuinely present** ones into the bullets, in the recruiter's vocabulary
- Never add a keyword the user does not actually have - that gets them caught in the interview

Do not invent trends or claim to have read live job postings. Frame it as pattern
recognition for the role, and offer to refine once they name specific job listings.

## Step 4 - Write the content

**Experience bullets use the XYZ formula** (Google's own resume guide):

> Accomplished **X** (the result), as measured by **Y** (the metric), by doing **Z** (the method).

Rules:
- Lead with a strong action verb. Never "responsible for", "helped with", "assisted in".
- Every bullet carries a number, percentage, currency figure, volume, or time saving.
- One line, two lines maximum.
- Cut filler: "various", "multiple", "different", "successfully", "effectively", "in order to".
- Match vocabulary to the target role's job-post language.

**Summary:** 2-4 sentences. Target role, years of experience, the strongest 2 domains,
one differentiator (a niche skill, a scale number, an industry). No adjectives without proof.

**Skills:** group into categories (e.g. Technical / Tools / Domain / Soft). Only real ones.

## Step 5 - Self-audit before exporting

Check your own draft against the ATS killers, and fix what you can:

- Single column. No tables, columns, text boxes, headers/footers, graphics, or shapes.
- One font family, one body size. No tiny text.
- Standard section headings, uppercase, left aligned.
- Dates in a single consistent format, one place per entry.
- Contact details in the header area, not in a header/footer (many ATS ignore those).
- Filename is `FirstnameLastname_CV.ext` - no spaces, no diacritics, no special characters.
- Every bullet is scannable in under 2 seconds by a human skimming.
- No bullet starts with a pronoun like "I" or "We".

State the audit results briefly to the user, and list what still needs their input
(any `[[NEEDS NUMBER]]` markers).

## Step 6 - Write resume.json and export

Write the JSON file next to the output (working directory, e.g. `~/Desktop/CV/resume.json`):

```json
{
  "name": "NGUYEN VAN A",
  "headline": "Senior Data Analyst",
  "contact": {
    "location": "Ha Noi, Vietnam",
    "email": "a@example.com",
    "phone": "+84 ...",
    "linkedin": "linkedin.com/in/...",
    "github": "github.com/...",
    "website": ""
  },
  "summary": "2-4 sentences.",
  "skills": [
    {"category": "Technical", "items": ["Python", "SQL", "Power BI"]},
    {"category": "Domain", "items": ["Fintech", "Customer Analytics"]}
  ],
  "experience": [
    {
      "title": "Data Analyst",
      "company": "ABC Company",
      "location": "Ha Noi",
      "start": "Mar 2022",
      "end": "Present",
      "stack": "TypeScript, Angular, NgRx, RxJS",
      "bullets": ["Rewrote 40+ customer reports into a single dashboard, cutting reporting time by 60% for the 12-person ops team."]
    }
  ],
  "projects": [
    {"name": "Project Name", "stack": "Python, dbt, BigQuery", "link": "github.com/...", "description": "What it does and the result."}
  ],
  "education": [
    {"degree": "BSc Statistics", "institution": "University X", "location": "Ha Noi", "start": "2017", "end": "2021", "details": ["GPA 3.6/4.0"]}
  ],
  "certifications": [{"name": "Google Data Analytics", "issuer": "Google", "date": "2023"}],
  "languages": [{"name": "Vietnamese", "level": "Native"}, {"name": "English", "level": "Business"}],
  "interests": ["Running", "Data storytelling"]
}
```

Every key except `name` is optional. `skills` entries may also be plain strings.
`experience.bullets` is a list of strings - keep the metric inside the sentence.

**Experience entry layout** (rendered identically in .docx, .txt and .tex):

```
Frontend Developer - Vivas                                    Hanoi
TypeScript, Angular, NgRx, RxJS              Oct 2024 - Present
  - bullet
```

Line 1 is bold (role + company) with the location right-aligned via a tab stop at the
content edge. Line 2 is italic: the optional `stack` field on the left, the date range
right-aligned on the same tab stop. `stack` is the union of the technologies used
across that job - it is a flat keyword line for ATS, and a quick orientation cue for
the reader. Sub-sections inside a job use a bullet starting with `## `, which renders
as a bold line with no bullet marker.

**Typography:** Calibri throughout, 10pt body, 12pt uppercase section headings with a
bottom rule, 0.8in side margins, 0.7in top/bottom. One font and one body size is an
ATS requirement, not a style preference.

Then export:

```
python ~/.claude/skills/resume-builder/scripts/build_resume.py resume.json --outdir <working_dir>
```

This writes three files into the output directory:
- `<FirstnameLastname_CV>.docx` - editable master, safest ATS format
- `<FirstnameLastname_CV>.txt` - plain text, always parses
- `<FirstnameLastname_CV>.tex` - LaTeX source (see below)

The `.txt` is the ATS upload copy. These are the formats that actually matter for
ATS uploads.

**LaTeX output.** The `.tex` is generated as a single-column, ATS-safe XeLaTeX document:
`fontspec` with a fallback font chain, hyphenation disabled, no multi-column layout, no
table/figure boxes. The user may prefer to keep working in LaTeX - in that case treat the
`.tex` as their working master and let them edit it directly, while `resume.json` stays
the source of truth for regenerating everything else.

To compile it: upload the `.tex` to Overleaf and set the compiler to **XeLaTeX**
(not pdfLaTeX - pdfLaTeX cannot render Vietnamese diacritics). A local engine works too
if one is installed (`xelatex file.tex`), but the machine may not have one.

After generating, validate the LaTeX statically:

```
python ~/.claude/skills/resume-builder/scripts/validate_tex.py <path to .tex>
```

It checks brace balance, environment pairing, unescaped special characters, the
single-column rule, and the font fallback chain - without needing a TeX engine.

**PDF (optional).** A polished PDF for human readers can be produced by driving Microsoft
Word. Two constraints, both learned the hard way:

1. Run the COM sequence **inline in your own PowerShell tool call**. Do not spawn
   `to_pdf.ps1` as a child process - Word automation needs an interactive message pump, and in a
   non-interactive child process the COM call blocks forever while Word spins on CPU.
2. Convert a **copy** of the .docx, never the original. Word registers itself in the Running
   Object Table, so `New-Object -ComObject Word.Application` attaches to any already-open Word
   instance. Opening the source document there and calling `SaveAs2` re-points it at the .pdf and
   leaves a `~$name.docx` lock file behind, which then blocks the next build.

```
$src = "<path to .docx>"
$tmp = "<path to .docx>.tmpconv"
$pdf = "<path to .pdf>"
Copy-Item $src $tmp -Force
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
$d = $w.Documents.Open($tmp, [ref]$false, [ref]$true)
$d.SaveAs2($pdf, 17)
$d.Close([ref]$false)
$w.Quit()
Remove-Item $tmp -Force
```

`SaveAs2` with `wdFormatPDF = 17` is the call to use. Do **not** use
`ExportAsFixedFormat` and do **not** call `ComputeStatistics` - both drive Word's print
pipeline, which can stall indefinitely on this machine. `SaveAs2` writes the PDF directly.

Note that `$w.Quit()` here closes only the instance this code created. If a Word window was
already open before this command, `New-Object` may attach to it instead - check for a running
instance first (see `scripts/to_pdf.ps1`) and never quit one you did not create.

If Word is not installed, skip the PDF and say so - the `.docx` and `.txt` are the two
formats that actually matter for ATS uploads.

Do not block on the PDF. Deliver the `.docx` and `.txt` first, then produce the PDF.

## Step 7 - Report

Tell the user:
- the exact file paths written
- the top 5 things you strengthened and why
- every item still needing their input (`[[NEEDS NUMBER]]` markers, empty fields)
- the one change with the highest expected impact on their screening

## Rules

- Do not fabricate employers, dates, degrees, certifications, or metrics.
- Do not add a skill the user does not have.
- Do not pad. A strong 1-page CV beats a padded 2-page one - if the content does not
  fill one page, that is the correct outcome, not a problem to solve by inventing.
- Keep the JSON file on disk. It is the source of truth for the next iteration -
  re-running the builder after edits is much cheaper than regenerating from scratch.
- When the user later wants changes, edit `resume.json` and re-run the script rather
  than rebuilding the document by hand.
