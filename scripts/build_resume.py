#!/usr/bin/env python3
"""
Build an ATS-safe resume (.docx) and a plain-text copy (.txt) from a JSON file.

Pure standard library - no third-party dependencies.
A .docx is just a ZIP of XML parts, so this writes them directly.

Usage:
    python build_resume.py resume.json [--outdir DIR] [--no-txt] [--basename NAME]

ATS rules baked in:
  - single column, no tables, no text boxes, no graphics
  - one shared font (Calibri), one shared body size
  - standard section headings, uppercase, left aligned
  - bullets are literal "• " text with a hanging indent (no numbering XML)
  - dates always in one place, on the entry line, as "Mon YYYY - Mon YYYY"
  - margins 0.75in / 0.6in, all within the classic 1-page-friendly printable area
"""

import argparse
import json
import os
import re
import sys
import unicodedata
import zipfile
from xml.sax.saxutils import escape

# ----------------------------------------------------------------------------
# Geometry / typography constants (half-points and twips)
# ----------------------------------------------------------------------------
SZ_NAME = 28      # 14pt
SZ_BODY = 20      # 10pt
SZ_SMALL = 19     # 9.5pt
SZ_HEAD = 24      # 12pt

FONT = "Calibri"
GREY = "595959"
RULE = "000000"

PAGE_W, PAGE_H = 12240, 15840        # US Letter, twips
MAR_X, MAR_Y = 1152, 1008            # 0.8in sides, 0.7in top/bottom
TAB_RIGHT = 9360                     # right tab stop (6.5in), leaves a 0.4in gutter

XML_DECL = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


# ----------------------------------------------------------------------------
# XML helpers
# ----------------------------------------------------------------------------
def rpr(bold=False, italic=False, size=SZ_BODY, color=None, caps=False):
    parts = ['<w:rPr>', '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s"/>' % (FONT, FONT, FONT)]
    if bold:
        parts.append("<w:b/>")
    if italic:
        parts.append("<w:i/>")
    if caps:
        parts.append("<w:caps/>")
    if color:
        parts.append('<w:color w:val="%s"/>' % color)
    parts.append('<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (size, size))
    parts.append("</w:rPr>")
    return "".join(parts)


def run(text, **kw):
    if text is None:
        text = ""
    text = str(text)
    if text == "":
        return ""
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (rpr(**kw), escape(text))


def tab_run():
    """A tab character inside a paragraph (used with a right tab stop)."""
    return "<w:r><w:tab/></w:r>"


def para(runs, align=None, before=0, after=0, indent_left=None,
         hanging=None, border=False, line=240, right_tab=None, style=None):
    """Build a <w:p>. `runs` is a list of already-rendered run XML strings.

    Element order inside <w:pPr> follows the CT_PPr schema:
    pStyle -> pBdr -> tabs -> spacing -> ind -> jc
    """
    runs = [r for r in runs if r]
    # An empty paragraph still needs its pPr when it carries a rule, a tab stop
    # or a style - that is how the standalone horizontal rule is drawn.
    if not runs and not (border or right_tab or style):
        return "<w:p/>"
    ppr = ["<w:pPr>"]
    if style:
        ppr.append('<w:pStyle w:val="%s"/>' % style)
    if border:
        ppr.append('<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="2" '
                   'w:color="%s"/></w:pBdr>' % RULE)
    if right_tab:
        ppr.append('<w:tabs><w:tab w:val="right" w:pos="%d"/></w:tabs>' % right_tab)
    ppr.append('<w:spacing w:before="%d" w:after="%d" w:line="%d" w:lineRule="auto"/>'
               % (before, after, line))
    if indent_left is not None or hanging is not None:
        attrs = ""
        if indent_left is not None:
            attrs += ' w:left="%d"' % indent_left
        if hanging is not None:
            attrs += ' w:hanging="%d"' % hanging
        ppr.append("<w:ind%s/>" % attrs)
    if align:
        ppr.append('<w:jc w:val="%s"/>' % align)
    ppr.append("</w:pPr>")
    return "<w:p>%s%s</w:p>" % ("".join(ppr), "".join(runs))


def p_text(text, **kw):
    """A single-run paragraph (kwargs split into run props vs para props)."""
    run_keys = ("bold", "italic", "size", "color", "caps")
    rk = {k: kw.pop(k) for k in list(kw) if k in run_keys}
    return para([run(text, **rk)], **kw)


def bullet(text):
    """A bullet using Word's real ListBullet list style (not a literal glyph).

    The style references numId 1 in word/numbering.xml, so the bullet is a
    genuine list item - the same structure the reference resume uses.
    """
    return para([run(text, size=SZ_SMALL)],
                style="ListBullet", indent_left=360, hanging=360, after=20)


def section_heading(title, first=False):
    """Uppercase heading followed by a separate full-width rule paragraph."""
    blocks = [para([run(title.upper(), bold=True, size=SZ_HEAD)],
                   before=0 if first else 160, after=40)]
    blocks.append(rule())
    return "".join(blocks)


def rule():
    """A standalone horizontal rule (empty paragraph with a bottom border)."""
    return para([run("", size=2)], before=0, after=40, border=True)


def slugify(name):
    """Filename-safe slug: ASCII only, no diacritics, no spaces.

    Vietnamese needs care. Most accents decompose into base letter + combining
    mark (U+1EC5 'ễ' -> 'e' + marks), so NFD + dropping combining marks handles
    them. But 'đ' (U+0111) has no decomposition, so it is mapped explicitly -
    otherwise "Đặng" would become "D_ng".
    """
    text = unicodedata.normalize("NFD", str(name or ""))
    text = text.replace("đ", "d").replace("Đ", "D")
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^0-9A-Za-z]+", " ", text)
    text = re.sub(r"\s+", "_", text.strip())
    return text.strip("_") or "resume"


# ----------------------------------------------------------------------------
# Rendering
# ----------------------------------------------------------------------------
def join_date(start, end):
    if not start and not end:
        return ""
    label = ("%s - %s" % (start or "", end or "")).strip(" -")
    return label


def build_body(data):
    blocks = []

    name = data.get("name", "").strip()
    headline = data.get("headline", "").strip()
    contact = data.get("contact") or {}

    if name:
        blocks.append(p_text(name, bold=True, size=SZ_NAME, align="center", after=0))
    if headline:
        blocks.append(p_text(headline, size=SZ_BODY, align="center", after=20))

    bits = []
    for key in ("location", "email", "phone", "linkedin", "github", "website"):
        val = contact.get(key)
        if val:
            bits.append(str(val).strip())
    if bits:
        blocks.append(p_text(" | ".join(bits), size=SZ_SMALL, align="center",
                             after=60))

    # --- Summary ---
    summary = data.get("summary", "").strip()
    if summary:
        blocks.append(section_heading("Professional Summary"))
        blocks.append(p_text(summary, size=SZ_BODY, after=40))

    # --- Skills (collected here, emitted last, after Languages) ---
    skills = data.get("skills") or []
    skills_blocks = []
    if skills:
        skills_blocks.append(section_heading("Technical Skills"))
        for entry in skills:
            if isinstance(entry, str):
                skills_blocks.append(bullet(entry))
                continue
            cat = (entry.get("category") or "").strip()
            items = entry.get("items") or []
            if not items:
                continue
            joined = ", ".join(str(i).strip() for i in items if str(i).strip())
            if cat:
                skills_blocks.append(para(
                    [run(cat + ": ", bold=True, size=SZ_SMALL), run(joined, size=SZ_SMALL)],
                    indent_left=360, hanging=360, after=20))
            else:
                skills_blocks.append(bullet(joined))

    # --- Experience ---
    experience = data.get("experience") or []
    if experience:
        blocks.append(section_heading("Professional Experience"))
        for i, job in enumerate(experience):
            title = (job.get("title") or "").strip()
            company = (job.get("company") or "").strip()
            location = (job.get("location") or "").strip()
            dates = join_date(job.get("start"), job.get("end"))
            stack = (job.get("stack") or "").strip()
            before = 60 if i else 40

            # Line 1: bold role + company  ...tab...  italic location
            head = []
            if title:
                head.append(run(title, bold=True, size=SZ_BODY))
            if company:
                head.append(run(" — " + company, bold=True, size=SZ_BODY))
            right = run(location, size=SZ_BODY, italic=True) if location else ""
            blocks.append(para(head + [tab_run(), right],
                               before=before, after=0, right_tab=TAB_RIGHT))

            # Line 2: italic stack  ...tab...  italic dates
            left2 = run(stack, size=SZ_SMALL, italic=True) if stack else ""
            right2 = run(dates, size=SZ_SMALL, italic=True) if dates else ""
            blocks.append(para([left2, tab_run(), right2],
                               before=0, after=40, right_tab=TAB_RIGHT))

            # Sub-projects inside the job: each gets its own block header
            # (bold title, date right-aligned) plus a tech line - the same
            # anatomy the reference resume uses for every project it lists.
            sub_blocks = job.get("blocks") or []
            for blk in sub_blocks:
                bt = (blk.get("title") or "").strip()
                bstack = (blk.get("stack") or "").strip()
                bdates = join_date(blk.get("start"), blk.get("end"))
                bhead = [run(bt, bold=True, size=SZ_BODY)] if bt else []
                bright = run(bdates, size=SZ_BODY, italic=True) if bdates else ""
                blocks.append(para(bhead + [tab_run(), bright],
                                   before=140, after=0, right_tab=TAB_RIGHT))
                if bstack:
                    blocks.append(para([run(bstack, size=SZ_SMALL, italic=True)],
                                       before=0, after=40))
                for b in blk.get("bullets") or []:
                    b = str(b).strip()
                    if b:
                        blocks.append(bullet(b))

            for b in job.get("bullets") or []:
                b = str(b).strip()
                if not b:
                    continue
                if b.startswith("## "):
                    # Sub-heading inside an entry: bold line, no bullet marker.
                    blocks.append(p_text(b[3:], bold=True, size=SZ_BODY,
                                         before=160, after=30))
                else:
                    blocks.append(bullet(b))

    # --- Projects ---
    projects = data.get("projects") or []
    if projects:
        blocks.append(section_heading("Projects"))
        for i, proj in enumerate(projects):
            pname = (proj.get("name") or "").strip()
            head = []
            if pname:
                head.append(run(pname, bold=True, size=SZ_BODY))
            stack = (proj.get("stack") or "").strip()
            if stack:
                head.append(run("  |  " + stack, size=SZ_BODY))
            link = (proj.get("link") or "").strip()
            if link:
                head.append(run("  |  " + link, size=SZ_BODY))
            blocks.append(para(head, before=60 if i else 40, after=20))
            desc = (proj.get("description") or "").strip()
            if desc:
                blocks.append(bullet(desc))
            for b in proj.get("bullets") or []:
                b = str(b).strip()
                if b:
                    blocks.append(bullet(b))

    # --- Education ---
    education = data.get("education") or []
    if education:
        blocks.append(section_heading("Education"))
        for i, edu in enumerate(education):
            degree = (edu.get("degree") or "").strip()
            inst = (edu.get("institution") or "").strip()
            location = (edu.get("location") or "").strip()
            dates = join_date(edu.get("start"), edu.get("end"))
            # Same two-line anatomy as a job entry: bold left, italic right.
            head = []
            if degree:
                head.append(run(degree, bold=True, size=SZ_BODY))
            if inst:
                head.append(run(" — " + inst, bold=True, size=SZ_BODY))
            right = run(dates or location, size=SZ_BODY, italic=True) if (dates or location) else ""
            blocks.append(para(head + [tab_run(), right],
                               before=60 if i else 40, after=20, right_tab=TAB_RIGHT))
            for d in edu.get("details") or []:
                d = str(d).strip()
                if d:
                    blocks.append(bullet(d))

    # --- Certifications ---
    certs = data.get("certifications") or []
    if certs:
        blocks.append(section_heading("Certifications"))
        for cert in certs:
            if isinstance(cert, str):
                blocks.append(bullet(cert))
                continue
            cname = (cert.get("name") or "").strip()
            issuer = (cert.get("issuer") or "").strip()
            date = (cert.get("date") or "").strip()
            txt = cname
            if issuer:
                txt += " - " + issuer
            if date:
                txt += " (" + date + ")"
            blocks.append(bullet(txt))

    # --- Languages ---
    langs = data.get("languages") or []
    if langs:
        blocks.append(section_heading("Languages"))
        for lang in langs:
            if isinstance(lang, str):
                blocks.append(bullet(lang))
            else:
                nm = (lang.get("name") or "").strip()
                lv = (lang.get("level") or "").strip()
                blocks.append(bullet(nm + ((" - " + lv) if lv else "")))

    # --- Interests ---
    interests = data.get("interests") or []
    if interests:
        blocks.append(section_heading("Interests"))
        blocks.append(p_text(" | ".join(str(i).strip() for i in interests if str(i).strip()),
                             size=SZ_BODY, after=40))

    # --- Skills last ---
    blocks.extend(skills_blocks)

    return "".join(blocks)


def build_txt(data):
    out = []
    contact = data.get("contact") or {}
    out.append(data.get("name", ""))
    if data.get("headline"):
        out.append(data.get("headline"))
    bits = []
    for key in ("location", "email", "phone", "linkedin", "github", "website"):
        if contact.get(key):
            bits.append(str(contact[key]).strip())
    if bits:
        out.append(" | ".join(bits))
    out.append("")

    if data.get("summary"):
        out.append("PROFESSIONAL SUMMARY")
        out.append(data["summary"])
        out.append("")

    skills = data.get("skills") or []
    skill_out = []
    if skills:
        skill_out.append("TECHNICAL SKILLS")
        for entry in skills:
            if isinstance(entry, str):
                skill_out.append("  - " + entry)
            else:
                cat = (entry.get("category") or "").strip()
                items = ", ".join(str(i).strip() for i in (entry.get("items") or []))
                skill_out.append("  - %s: %s" % (cat, items) if cat else "  - " + items)
        skill_out.append("")

    experience = data.get("experience") or []
    if experience:
        out.append("PROFESSIONAL EXPERIENCE")
        for job in experience:
            title = job.get("title", "")
            company = job.get("company", "")
            location = job.get("location", "")
            dates = join_date(job.get("start"), job.get("end"))
            stack = job.get("stack", "")
            line = "  %s — %s" % (title, company) if company else "  " + title
            if location:
                line += "  ->  " + location
            out.append(line)
            sub = [x for x in (stack, dates) if x]
            if sub:
                out.append("     " + "  |  ".join(sub))
            for blk in job.get("blocks") or []:
                btitle = blk.get("title", "")
                bdates = join_date(blk.get("start"), blk.get("end"))
                line = "  " + btitle
                if bdates:
                    line += "  ->  " + bdates
                out.append(line)
                if blk.get("stack"):
                    out.append("     " + blk["stack"])
                for b in blk.get("bullets") or []:
                    b = str(b).strip()
                    if b:
                        out.append("    - " + b)
            for b in job.get("bullets") or []:
                b = str(b).strip()
                if not b:
                    continue
                if b.startswith("## "):
                    out.append("  " + b[3:])
                else:
                    out.append("    - " + b)
        out.append("")

    projects = data.get("projects") or []
    if projects:
        out.append("PROJECTS")
        for proj in projects:
            out.append("  %s%s" % (proj.get("name", ""),
                                    (" | " + proj["stack"]) if proj.get("stack") else ""))
            if proj.get("description"):
                out.append("    - " + proj["description"])
            for b in proj.get("bullets") or []:
                out.append("    - " + str(b).strip())
        out.append("")

    education = data.get("education") or []
    if education:
        out.append("EDUCATION")
        for edu in education:
            line = "  %s | %s" % (edu.get("degree", ""), edu.get("institution", ""))
            tail = " | ".join(x for x in (edu.get("location", ""),
                                          join_date(edu.get("start"), edu.get("end"))) if x)
            if tail:
                line += " | " + tail
            out.append(line)
            for d in edu.get("details") or []:
                out.append("    - " + str(d).strip())
        out.append("")

    certs = data.get("certifications") or []
    if certs:
        out.append("CERTIFICATIONS")
        for cert in certs:
            if isinstance(cert, str):
                out.append("  - " + cert)
            else:
                txt = cert.get("name", "")
                if cert.get("issuer"):
                    txt += " - " + cert["issuer"]
                if cert.get("date"):
                    txt += " (" + cert["date"] + ")"
                out.append("  - " + txt)
        out.append("")

    langs = data.get("languages") or []
    if langs:
        out.append("LANGUAGES")
        for lang in langs:
            if isinstance(lang, str):
                out.append("  - " + lang)
            else:
                nm, lv = lang.get("name", ""), lang.get("level", "")
                out.append("  - %s%s" % (nm, (" - " + lv) if lv else ""))
        out.append("")

    if data.get("interests"):
        out.append("INTERESTS")
        out.append("  " + " | ".join(str(i).strip() for i in data["interests"]))

    # --- Skills last ---
    out.extend(skill_out)

    return "\n".join(out).rstrip() + "\n"


# ----------------------------------------------------------------------------
# LaTeX output
# ----------------------------------------------------------------------------
_LATEX_SPECIALS = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def tex_run(text, bold=False, italic=False, size=None):
    """LaTeX-formatted text.

    NOT the docx `run()` helper - that one emits WordprocessingML, which would
    leak raw XML into the .tex file. `size` is in half-points, matching the
    docx side (SZ_BODY = 20 -> 10pt).
    """
    body = tex_escape(text)
    if bold:
        body = "\\textbf{%s}" % body
    if italic:
        body = "\\textit{%s}" % body
    if size:
        pt = size / 2.0
        body = "{\\fontsize{%g}{%g}\\selectfont %s}" % (pt, pt * 1.2, body)
    return body


def tex_escape(text):
    """Escape LaTeX special characters so user content cannot break the build."""
    if text is None:
        return ""
    out = []
    for ch in str(text):
        out.append(_LATEX_SPECIALS.get(ch, ch))
    return "".join(out)


def tex_line(*parts):
    """Join already-rendered pieces on one line."""
    return "".join(p for p in parts if p)


def build_tex(data):
    """Render the resume as a single-column, ATS-safe XeLaTeX document.

    Design constraints:
      - ONE column only. Multi-column LaTeX CVs break ATS text extraction order.
      - XeLaTeX + fontspec, so Vietnamese diacritics render and extract cleanly.
      - Hyphenation off - splitting Vietnamese words corrupts extracted text.
      - Only widely available packages: geometry, fontspec, xcolor, hyperref.
    """
    L = []
    add = L.append

    contact = data.get("contact") or {}

    add("% Auto-generated by the resume-builder skill.")
    add("% Source of truth: resume.json - edit that and re-run the builder.")
    add("% Compile with XeLaTeX (NOT pdflatex) so Vietnamese diacritics work.")
    add("")
    add("\\documentclass[10pt,a4paper]{article}")
    add("")
    add("\\usepackage[margin=1.6cm,top=1.3cm,bottom=1.3cm]{geometry}")
    add("\\usepackage{fontspec}")
    add("\\usepackage{xcolor}")
    add("\\usepackage[hidelinks]{hyperref}")
    add("")
    add("% --- Font: first available wins. All four cover Vietnamese diacritics. ---")
    for font in ("Times New Roman", "Liberation Serif", "DejaVu Serif", "TeX Gyre Termes"):
        add("\\IfFontExistsTF{%s}{\\setmainfont{%s}}{}" % (font, font))
    add("")
    add("\\pagestyle{empty}")
    add("\\setlength{\\parindent}{0pt}")
    add("\\setlength{\\parskip}{0pt}")
    add("\\hyphenpenalty=10000")
    add("\\exhyphenpenalty=10000")
    add("\\emergencystretch=3em")
    add("\\raggedright")
    add("\\definecolor{rulegray}{gray}{0.5}")
    add("\\setlength{\\itemsep}{0pt}\\setlength{\\parsep}{0pt}")
    add("\\setlength{\\topsep}{2pt}\\setlength{\\partopsep}{0pt}")
    add("")
    add("\\newcommand{\\cvsection}[1]{%")
    add("  \\par\\vspace{8pt}%")
    add("  {\\bfseries\\fontsize{10.5}{12.6}\\selectfont #1\\par}%")
    add("  \\vspace{1.5pt}%")
    add("  {\\color{rulegray}\\rule{\\linewidth}{0.4pt}\\par}%")
    add("  \\vspace{4pt}%")
    add("}")
    add("")
    add("\\begin{document}")
    add("")

    # --- Header ---
    name = (data.get("name") or "").strip()
    headline = (data.get("headline") or "").strip()
    if name:
        add("{\\centering\\fontsize{15}{17}\\selectfont\\bfseries %s\\par}" % tex_escape(name))
        add("\\vspace{1pt}")
    if headline:
        add("{\\centering\\fontsize{10.5}{12.6}\\selectfont %s\\par}" % tex_escape(headline))
        add("\\vspace{1pt}")
    bits = []
    for key in ("location", "email", "phone"):
        val = contact.get(key)
        if val:
            bits.append(tex_escape(str(val).strip()))
    for key in ("linkedin", "github", "website"):
        val = contact.get(key)
        if val:
            bits.append("\\url{%s}" % str(val).strip().replace("%", "\\%"))
    if bits:
        add("{\\centering\\fontsize{9.5}{11.4}\\selectfont\\color{rulegray} %s\\par}"
            % " \\textbar{} ".join(bits))
    add("")

    def section(title):
        add("\\cvsection{%s}" % title.upper())
        add("")

    def itemize_block(rows):
        """Render one itemize for a group of bullets.

        Each row must already be escaped LaTeX. One environment per group
        matters: consecutive itemize environments would put a vertical gap
        between every individual bullet.
        """
        rows = [r for r in rows if r and str(r).strip()]
        if not rows:
            return
        add("\\begin{itemize}")
        for row in rows:
            add("  \\item %s" % row)
        add("\\end{itemize}")

    def entries_block(entries):
        """Render a mixed sequence of (is_heading, text) entries.

        Consecutive bullets share one itemize environment; a heading breaks
        the group. Headings are bold lines with no bullet marker.
        """
        buf = []

        def flush():
            if buf:
                add("\\begin{itemize}")
                for r in buf:
                    add("  \\item %s" % r)
                add("\\end{itemize}")
                del buf[:]

        for is_head, text in entries:
            if is_head:
                flush()
                add("\\vspace{4pt}")
                add("\\noindent\\textbf{%s}\\par" % text)
            else:
                buf.append(text)
        flush()

    def entry(title, company, location, dates, extra=None):
        head = []
        if title:
            head.append("\\textbf{%s}" % tex_escape(title))
        if company:
            head.append(" \\textbar{} ")
            head.append("\\textbf{%s}" % tex_escape(company))
        tail = []
        if location:
            tail.append(tex_escape(location))
        if dates:
            tail.append(tex_escape(dates))
        if tail:
            head.append(" \\textbar{} ")
            head.append("{\\footnotesize\\color{rulegray}%s}" % " \\textbar{} ".join(tail))
        add("\\noindent %s\\par" % tex_line(*head))
        if extra:
            # `extra` is assembled from already-escaped pieces - do not escape it again.
            add("\\noindent {\\footnotesize\\color{rulegray}%s}\\par" % extra)

    # --- Summary ---
    summary = (data.get("summary") or "").strip()
    if summary:
        section("Professional Summary")
        add("%s\\par" % tex_escape(summary))
        add("")

    # --- Skills (collected here, emitted last, after Interests) ---
    skills = data.get("skills") or []
    skill_tex = []
    if skills:
        skill_tex.append("\\cvsection{TECHNICAL SKILLS}")
        skill_tex.append("")
        rows = []
        for entry_skill in skills:
            if isinstance(entry_skill, str):
                if str(entry_skill).strip():
                    rows.append(tex_escape(str(entry_skill).strip()))
                continue
            cat = (entry_skill.get("category") or "").strip()
            items = [str(i).strip() for i in (entry_skill.get("items") or []) if str(i).strip()]
            if not items:
                continue
            joined = ", ".join(tex_escape(i) for i in items)
            if cat:
                rows.append("\\textbf{%s:} %s" % (tex_escape(cat), joined))
            else:
                rows.append(joined)
        skill_tex.append("\\begin{itemize}")
        for row in rows:
            skill_tex.append("  \\item %s" % row)
        skill_tex.append("\\end{itemize}")
        skill_tex.append("")

    # --- Experience ---
    experience = data.get("experience") or []
    if experience:
        section("Professional Experience")
        for job in experience:
            # Line 1: bold role + company  ......  italic location
            l1 = tex_run(job.get("title"), bold=True, size=SZ_BODY)
            if job.get("company"):
                l1 += tex_run(" — " + job["company"], bold=True, size=SZ_BODY)
            r1 = tex_run(job.get("location"), size=SZ_BODY, italic=True) \
                if job.get("location") else ""
            add("\\noindent %s\\hfill %s\\par" % (l1, r1))
            # Line 2: italic stack  ......  italic dates
            l2 = tex_run(job.get("stack"), size=SZ_SMALL, italic=True) \
                if job.get("stack") else ""
            r2 = tex_run(join_date(job.get("start"), job.get("end")),
                         size=SZ_SMALL, italic=True) \
                if (job.get("start") or job.get("end")) else ""
            add("\\noindent %s\\hfill %s\\par" % (l2, r2))
            add("\\vspace{2pt}")
            for blk in job.get("blocks") or []:
                bt = tex_run(blk.get("title"), bold=True, size=SZ_BODY)
                bd = tex_run(join_date(blk.get("start"), blk.get("end")),
                             size=SZ_BODY, italic=True) \
                    if (blk.get("start") or blk.get("end")) else ""
                add("\\noindent %s\\hfill %s\\par" % (bt, bd))
                if blk.get("stack"):
                    add("\\noindent\\textit{%s}\\par" % tex_escape(blk["stack"]))
                rows = [tex_escape(str(b).strip()) for b in blk.get("bullets") or []
                        if str(b).strip()]
                itemize_block(rows)
                add("")
            entries = []
            for b in job.get("bullets") or []:
                b = str(b).strip()
                if not b:
                    continue
                if b.startswith("## "):
                    entries.append((True, tex_escape(b[3:])))
                else:
                    entries.append((False, tex_escape(b)))
            entries_block(entries)
            add("")

    # --- Projects ---
    projects = data.get("projects") or []
    if projects:
        section("Projects")
        for proj in projects:
            extra = " \\textbar{} ".join(
                tex_escape(x) for x in (proj.get("stack"), proj.get("link")) if x)
            entry(proj.get("name"), None, None, None, extra or None)
            rows = []
            if proj.get("description"):
                rows.append(tex_escape(str(proj["description"]).strip()))
            rows.extend(tex_escape(str(b).strip())
                        for b in proj.get("bullets") or [] if str(b).strip())
            itemize_block(rows)
            add("")

    # --- Education ---
    education = data.get("education") or []
    if education:
        section("Education")
        for edu in education:
            entry(edu.get("degree"), edu.get("institution"), edu.get("location"),
                  join_date(edu.get("start"), edu.get("end")))
            itemize_block([tex_escape(str(d).strip())
                           for d in edu.get("details") or [] if str(d).strip()])
            add("")

    # --- Certifications ---
    certs = data.get("certifications") or []
    if certs:
        section("Certifications")
        rows = []
        for cert in certs:
            if isinstance(cert, str):
                if str(cert).strip():
                    rows.append(tex_escape(str(cert).strip()))
                continue
            txt = (cert.get("name") or "").strip()
            if cert.get("issuer"):
                txt += " - " + str(cert["issuer"]).strip()
            if cert.get("date"):
                txt += " (%s)" % str(cert["date"]).strip()
            if txt:
                rows.append(tex_escape(txt))
        itemize_block(rows)
        add("")

    # --- Languages ---
    langs = data.get("languages") or []
    if langs:
        section("Languages")
        rows = []
        for lang in langs:
            if isinstance(lang, str):
                if str(lang).strip():
                    rows.append(tex_escape(str(lang).strip()))
                continue
            nm = (lang.get("name") or "").strip()
            lv = (lang.get("level") or "").strip()
            rows.append(tex_escape(nm + ((" - " + lv) if lv else "")))
        itemize_block(rows)
        add("")

    # --- Interests ---
    interests = data.get("interests") or []
    if interests:
        section("Interests")
        add("%s\\par" % " \\textbar{} ".join(
            tex_escape(str(i).strip()) for i in interests if str(i).strip()))
        add("")

    # --- Skills last ---
    L.extend(skill_tex)

    add("\\end{document}")
    return "\n".join(L) + "\n"


# ----------------------------------------------------------------------------
# Package parts
# ----------------------------------------------------------------------------
def document_xml(body):
    sect = ('<w:sectPr><w:pgSz w:w="%d" w:h="%d"/>'
            '<w:pgMar w:top="%d" w:right="%d" w:bottom="%d" w:left="%d" '
            'w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>'
            % (PAGE_W, PAGE_H, MAR_Y, MAR_X, MAR_Y, MAR_X))
    return (XML_DECL + '<w:document xmlns:w="%s"><w:body>%s%s</w:body></w:document>'
            % (W_NS, body, sect))


CONTENT_TYPES = XML_DECL + (
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
    '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
    '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
    '<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>'
    '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
    '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
    '</Types>')

ROOT_RELS = XML_DECL + (
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
    '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
    '</Relationships>')

DOC_RELS = XML_DECL + (
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
    '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>'
    '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>'
    '</Relationships>')

SETTINGS = XML_DECL + (
    '<w:settings xmlns:w="%s">'
    '<w:zoom w:percent="100"/>'
    '<w:defaultTabStop w:val="720"/>'
    '<w:compat>'
    '<w:compatSetting w:name="compatibilityMode" '
    'w:uri="http://schemas.microsoft.com/office/word" w:val="15"/>'
    '</w:compat>'
    '</w:settings>' % W_NS)

STYLES = XML_DECL + (
    '<w:styles xmlns:w="%s">'
    '<w:docDefaults><w:rPrDefault><w:rPr>'
    '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:cs="%s" w:eastAsia="%s"/>'
    '<w:sz w:val="%d"/><w:szCs w:val="%d"/>'
    '</w:rPr></w:rPrDefault>'
    '<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault>'
    '</w:docDefaults>'
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
    '<w:name w:val="Normal"/><w:qFormat/></w:style>'
    '<w:style w:type="paragraph" w:styleId="ListBullet">'
    '<w:name w:val="List Bullet"/><w:basedOn w:val="Normal"/>'
    '<w:uiPriority w:val="99"/><w:unhideWhenUsed/>'
    '<w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>'
    '<w:spacing w:after="20" w:line="240" w:lineRule="auto"/>'
    '<w:ind w:left="360" w:hanging="360"/><w:contextualSpacing/></w:pPr>'
    '</w:style>'
    '</w:styles>' % (W_NS, FONT, FONT, FONT, FONT, SZ_BODY, SZ_BODY))

NUMBERING = XML_DECL + (
    '<w:numbering xmlns:w="%s">'
    '<w:abstractNum w:abstractNumId="0">'
    '<w:multiLevelType w:val="hybridMultilevel"/>'
    '<w:lvl w:ilvl="0">'
    '<w:start w:val="1"/><w:numFmt w:val="bullet"/>'
    '<w:lvlText w:val="&#xF0B7;"/><w:lvlJc w:val="left"/>'
    '<w:pPr><w:ind w:left="360" w:hanging="360"/></w:pPr>'
    '<w:rPr><w:rFonts w:ascii="Symbol" w:hAnsi="Symbol" w:hint="default"/></w:rPr>'
    '</w:lvl>'
    '</w:abstractNum>'
    '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
    '</w:numbering>' % W_NS)


def core_xml(title):
    return XML_DECL + (
        '<cp:coreProperties '
        'xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">'
        '<dc:title>%s</dc:title></cp:coreProperties>' % escape(title or "Resume"))


APP_XML = XML_DECL + (
    '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
    '<Application>resume-builder</Application></Properties>')


def write_docx(path, body, title):
    parts = {
        "[Content_Types].xml": CONTENT_TYPES,
        "_rels/.rels": ROOT_RELS,
        "word/document.xml": document_xml(body),
        "word/_rels/document.xml.rels": DOC_RELS,
        "word/styles.xml": STYLES,
        "word/numbering.xml": NUMBERING,
        "word/settings.xml": SETTINGS,
        "docProps/core.xml": core_xml(title),
        "docProps/app.xml": APP_XML,
    }
    tmp = path + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in parts.items():
            z.writestr(name, content)
    os.replace(tmp, path)


# ----------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description="Build an ATS-safe resume from JSON.")
    ap.add_argument("json_path", help="path to the resume JSON file")
    ap.add_argument("--outdir", default=".", help="output directory (default: cwd)")
    ap.add_argument("--no-txt", action="store_true", help="skip the .txt copy")
    ap.add_argument("--no-tex", action="store_true", help="skip the .tex source")
    ap.add_argument("--basename", default=None, help="output file base name")
    args = ap.parse_args(argv)

    if not os.path.isfile(args.json_path):
        print("ERROR: no such file: %s" % args.json_path, file=sys.stderr)
        return 2

    with open(args.json_path, "r", encoding="utf-8") as fh:
        try:
            data = json.load(fh)
        except json.JSONDecodeError as exc:
            print("ERROR: invalid JSON: %s" % exc, file=sys.stderr)
            return 2

    for key in ("name",):
        if not data.get(key):
            print("ERROR: missing required field '%s'" % key, file=sys.stderr)
            return 2

    os.makedirs(args.outdir, exist_ok=True)
    base = args.basename or (slugify(data["name"]) + "_CV")

    docx_path = os.path.join(args.outdir, base + ".docx")
    write_docx(docx_path, build_body(data), data.get("name", "Resume"))
    print("wrote: %s" % docx_path)

    if not args.no_txt:
        txt_path = os.path.join(args.outdir, base + ".txt")
        with open(txt_path, "w", encoding="utf-8") as fh:
            fh.write(build_txt(data))
        print("wrote: %s" % txt_path)

    if not args.no_tex:
        tex_path = os.path.join(args.outdir, base + ".tex")
        with open(tex_path, "w", encoding="utf-8") as fh:
            fh.write(build_tex(data))
        print("wrote: %s" % tex_path)

    return 0


if __name__ == "__main__":
    sys.exit(main())
