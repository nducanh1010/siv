"""Rebuild the CV from resume.json -> output/ (docx, tex, txt, optional pdf).

Source of truth: resume.json        (per cv_requirements.md)
Format rules:    cv_requirements.md section 1

Usage
-----
    python build_resume.py                 # docx + tex + txt
    python build_resume.py --pdf           # also export PDF via Word
    python build_resume.py --pdf --pdf-cmd powershell   # PDF without pywin32

Dependencies
------------
* NONE for docx / tex / txt.  If `python-docx` is installed it is used
  (preferred).  If it is not, a built-in OOXML writer produces the same
  layout, so the build never depends on pip or on network access.
* `--pdf` needs pywin32 (Word COM) or falls back to build_pdf.ps1.

Notes
-----
* Close the CV in Word before rebuilding, otherwise the save fails with
  PermissionError.
* The house rule is ONE page. Run with --pdf to get the page count printed.
"""

import argparse
import json
import os
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
RESUME_JSON = os.path.join(HERE, "resume.json")
OUTDIR = os.path.join(HERE, "output")
BASENAME = "Nguyen_Duc_Anh_CV"

# --- Format constants (cv_requirements.md section 1) -------------------------
PAGE_W = 12240          # twips (8.5")
PAGE_H = 15840          # twips (11")
PAGE_W_A4 = 11906
PAGE_H_A4 = 16838
MARGIN_LR = 1152        # 0.8"
MARGIN_TB = 1008        # 0.7"
FONT = "Calibri"
SZ_NAME = 28            # 14pt  (half-points)
SZ_HEADING = 24         # 12pt
SZ_BODY = 20            # 10pt
SZ_SUB = 19             # 9.5pt
TAB_RIGHT = 9360        # right tab stop, 0.4" from the right margin
BULLET_IND = 360        # 0.25" left + hanging
BLACK = "000000"

W_NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


# ---------------------------------------------------------------------------
# Data -> document model (one model, three renderers)
# ---------------------------------------------------------------------------
def load_resume(path=RESUME_JSON):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def contact_line(contact):
    parts = [contact.get(k, "") for k in ("location", "email", "phone", "linkedin", "github", "website")]
    return " | ".join(p for p in parts if p)


def date_range(item):
    start, end = item.get("start", ""), item.get("end", "")
    if start and end:
        return "%s – %s" % (start, end)
    return start or end


def build_model(resume):
    """Flat list of paragraph specs consumed by every renderer."""
    m = []
    m.append({"kind": "name", "text": resume["name"]})
    m.append({"kind": "center", "text": resume.get("headline", "")})
    m.append({"kind": "contact", "text": contact_line(resume["contact"])})
    if resume.get("summary"):
        m.append({"kind": "summary", "text": resume["summary"]})

    m.append({"kind": "heading", "text": "PROFESSIONAL EXPERIENCE"})
    for job in resume.get("experience", []):
        m.append({"kind": "entry", "left": "%s — %s" % (job["title"], job["company"]),
                  "right": job.get("location", ""), "bold": True})
        dates = date_range(job)
        if job.get("stack"):
            m.append({"kind": "sub", "left": job["stack"], "right": dates})
        else:
            m.append({"kind": "sub", "left": "", "right": dates})
        for block in job.get("blocks", []):
            m.append({"kind": "entry", "left": block["title"], "right": date_range(block), "bold": True})
            if block.get("stack"):
                m.append({"kind": "sub", "left": block["stack"], "right": ""})
            for b in block.get("bullets", []):
                m.append({"kind": "bullet", "text": b})

    if resume.get("education"):
        m.append({"kind": "heading", "text": "EDUCATION"})
        for edu in resume["education"]:
            left = " | ".join(x for x in (edu.get("degree", ""), edu.get("institution", "")) if x)
            m.append({"kind": "entry", "left": left, "right": edu.get("end", ""), "bold": False})

    if resume.get("languages"):
        m.append({"kind": "heading", "text": "LANGUAGES"})
        for lang in resume["languages"]:
            m.append({"kind": "bullet", "text": "%s - %s" % (lang["name"], lang["level"])})

    if resume.get("skills"):
        m.append({"kind": "heading", "text": "TECHNICAL SKILLS"})
        for cat in resume["skills"]:
            m.append({"kind": "bullet", "text": "%s: %s" % (cat["category"], ", ".join(cat["items"]))})
    return m


# ---------------------------------------------------------------------------
# DOCX renderer A: python-docx (preferred)
# ---------------------------------------------------------------------------
def build_docx_python_docx(model, path, a4=False):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor, Twips

    doc = Document()
    section = doc.sections[0]
    section.page_width = Twips(PAGE_W_A4 if a4 else PAGE_W)
    section.page_height = Twips(PAGE_H_A4 if a4 else PAGE_H)
    section.left_margin = Inches(MARGIN_LR / 1440)
    section.right_margin = Inches(MARGIN_LR / 1440)
    section.top_margin = Inches(MARGIN_TB / 1440)
    section.bottom_margin = Inches(MARGIN_TB / 1440)

    def set_font(run, size=SZ_BODY, bold=False, italic=False):
        run.font.name = FONT
        run.font.size = Pt(size / 2)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = RGBColor(0, 0, 0)
        rpr = run._element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(attr), FONT)

    def para(space_before=0, space_after=1, align=None):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.space_before = Pt(space_before)
        pf.space_after = Pt(space_after)
        if align is not None:
            p.alignment = align
        return p

    def add_right_tab(p):
        tabs = OxmlElement("w:tabs")
        tab = OxmlElement("w:tab")
        tab.set(qn("w:val"), "right")
        tab.set(qn("w:pos"), str(TAB_RIGHT))
        tabs.append(tab)
        p._p.get_or_add_pPr().append(tabs)

    for item in model:
        kind = item["kind"]
        if kind == "name":
            p = para(space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
            set_font(p.add_run(item["text"]), size=SZ_NAME, bold=True)
        elif kind == "center":
            p = para(space_after=0, align=WD_ALIGN_PARAGRAPH.CENTER)
            set_font(p.add_run(item["text"]), size=SZ_BODY)
        elif kind == "contact":
            p = para(space_after=4, align=WD_ALIGN_PARAGRAPH.CENTER)
            set_font(p.add_run(item["text"]), size=SZ_SUB)
        elif kind == "summary":
            p = para(space_after=4)
            set_font(p.add_run(item["text"]), size=SZ_BODY)
        elif kind == "heading":
            p = para(space_before=8, space_after=2)
            set_font(p.add_run(item["text"]), size=SZ_HEADING, bold=True)
            ppr = p._p.get_or_add_pPr()
            pbdr = OxmlElement("w:pBdr")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "6")
            bottom.set(qn("w:space"), "1")
            bottom.set(qn("w:color"), BLACK)
            pbdr.append(bottom)
            ppr.append(pbdr)
        elif kind == "entry":
            p = para()
            add_right_tab(p)
            set_font(p.add_run(item["left"]), size=SZ_BODY, bold=item.get("bold", False))
            p.add_run("\t")
            set_font(p.add_run(item["right"]), size=SZ_BODY, italic=True)
        elif kind == "sub":
            p = para()
            add_right_tab(p)
            if item["left"]:
                set_font(p.add_run(item["left"]), size=SZ_SUB, italic=True)
            if item["right"]:
                p.add_run("\t")
                set_font(p.add_run(item["right"]), size=SZ_SUB, italic=True)
        elif kind == "bullet":
            p = doc.add_paragraph(style="List Bullet")
            pf = p.paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(1)
            pf.left_indent = Inches(BULLET_IND / 1440)
            pf.first_line_indent = Inches(-BULLET_IND / 1440)
            set_font(p.add_run(item["text"]), size=SZ_BODY)

    doc.save(path)
    return "python-docx"


# ---------------------------------------------------------------------------
# DOCX renderer B: built-in OOXML writer (no third-party dependency)
# ---------------------------------------------------------------------------
def _esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))


def _rpr(size=SZ_BODY, bold=False, italic=False):
    x = ["<w:rPr>",
         '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:eastAsia="%s" w:cs="%s"/>' % ((FONT,) * 4)]
    if bold:
        x.append("<w:b/>")
    if italic:
        x.append("<w:i/>")
    x.append('<w:color w:val="%s"/>' % BLACK)
    x.append('<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (size, size))
    x.append("</w:rPr>")
    return "".join(x)


def _run(text, size=SZ_BODY, bold=False, italic=False):
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (_rpr(size, bold, italic), _esc(text))


def _tab_run():
    return "<w:r><w:tab/></w:r>"


def _para(content, ppr=""):
    return "<w:p>%s%s</w:p>" % (ppr, content)


def _ppr(align=None, tabs=False, border=False, before=None, after=20, style=None,
         num=False, ind=None):
    x = []
    if style:
        x.append('<w:pStyle w:val="%s"/>' % style)
    # NOTE: child order inside <w:pPr> is fixed by the OOXML schema:
    #   pStyle -> numPr -> pBdr -> tabs -> spacing -> ind -> jc
    # Word refuses to open a file whose pPr children are out of order.
    if num:
        x.append('<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr>')
    if border:
        x.append('<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="%s"/></w:pBdr>' % BLACK)
    if tabs:
        x.append('<w:tabs><w:tab w:val="right" w:pos="%d"/></w:tabs>' % TAB_RIGHT)
    sp = '<w:spacing w:before="%d" w:after="%d" w:line="240" w:lineRule="auto"/>' % (
        before if before is not None else 0, after)
    x.append(sp)
    if ind:
        x.append('<w:ind w:left="%d" w:hanging="%d"/>' % (ind, ind))
    if align:
        x.append('<w:jc w:val="%s"/>' % align)
    return "<w:pPr>%s</w:pPr>" % "".join(x)


def _document_xml(model, a4=False):
    body = []
    for item in model:
        kind = item["kind"]
        if kind == "name":
            body.append(_para(_run(item["text"], SZ_NAME, True), _ppr(align="center", after=0)))
        elif kind == "center":
            body.append(_para(_run(item["text"], SZ_BODY), _ppr(align="center", after=0)))
        elif kind == "contact":
            body.append(_para(_run(item["text"], SZ_SUB), _ppr(align="center", after=80)))
        elif kind == "summary":
            body.append(_para(_run(item["text"], SZ_BODY), _ppr(after=80)))
        elif kind == "heading":
            body.append(_para(_run(item["text"], SZ_HEADING, True),
                              _ppr(border=True, before=160, after=40)))
        elif kind == "entry":
            content = _run(item["left"], SZ_BODY, item.get("bold", False))
            content += _tab_run()
            content += _run(item["right"], SZ_BODY, italic=True)
            body.append(_para(content, _ppr(tabs=True)))
        elif kind == "sub":
            content = ""
            if item["left"]:
                content += _run(item["left"], SZ_SUB, italic=True)
            if item["right"]:
                content += _tab_run()
                content += _run(item["right"], SZ_SUB, italic=True)
            body.append(_para(content, _ppr(tabs=True)))
        elif kind == "bullet":
            body.append(_para(_run(item["text"], SZ_BODY),
                              _ppr(style="ListBullet", num=True, ind=BULLET_IND, after=20)))

    pw = PAGE_W_A4 if a4 else PAGE_W
    ph = PAGE_H_A4 if a4 else PAGE_H
    sect = ('<w:sectPr><w:pgSz w:w="%d" w:h="%d"/>'
            '<w:pgMar w:top="%d" w:right="%d" w:bottom="%d" w:left="%d" '
            'w:header="708" w:footer="708" w:gutter="0"/>'
            '<w:cols w:space="708"/><w:docGrid w:linePitch="360"/></w:sectPr>'
            % (pw, ph, MARGIN_TB, MARGIN_LR, MARGIN_TB, MARGIN_LR))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<w:document %s><w:body>%s%s</w:body></w:document>' % (W_NS, "".join(body), sect))


CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>
<Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/>
<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>"""

ROOT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>"""

DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/>
</Relationships>"""

STYLES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {ns}>
<w:docDefaults>
<w:rPrDefault><w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:eastAsia="{font}" w:cs="{font}"/><w:color w:val="{black}"/><w:sz w:val="{body}"/><w:szCs w:val="{body}"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="20" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault>
</w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="ListBullet"><w:name w:val="List Bullet"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="99"/><w:unhideWhenUsed/><w:pPr><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr><w:spacing w:after="20"/><w:ind w:left="{ind}" w:hanging="{ind}"/><w:contextualSpacing/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/><w:basedOn w:val="Normal"/><w:uiPriority w:val="34"/><w:qFormat/></w:style>
</w:styles>""".replace("{ns}", W_NS).replace("{font}", FONT).replace("{black}", BLACK) \
   .replace("{body}", str(SZ_BODY)).replace("{ind}", str(BULLET_IND))

NUMBERING_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:numbering {ns}>
<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/>
<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="&#8226;"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="{ind}" w:hanging="{ind}"/></w:pPr><w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:hint="default"/></w:rPr></w:lvl>
</w:abstractNum>
<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>
</w:numbering>""".replace("{ns}", W_NS).replace("{ind}", str(BULLET_IND)).replace("{font}", FONT)

SETTINGS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:settings {ns}><w:zoom w:percent="100"/><w:defaultTabStop w:val="720"/><w:characterSpacingControl w:val="doNotCompress"/><w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>""".replace("{ns}", W_NS)

CORE_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<dc:title>CV</dc:title><dc:creator>Nguyen Duc Anh</dc:creator><cp:lastModifiedBy>Nguyen Duc Anh</cp:lastModifiedBy>
</cp:coreProperties>"""

APP_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
<Application>build_resume.py</Application></Properties>"""


def build_docx_minimal(model, path, a4=False):
    parts = {
        "[Content_Types].xml": CONTENT_TYPES,
        "_rels/.rels": ROOT_RELS,
        "docProps/core.xml": CORE_XML,
        "docProps/app.xml": APP_XML,
        "word/document.xml": _document_xml(model, a4),
        "word/_rels/document.xml.rels": DOC_RELS,
        "word/styles.xml": STYLES_XML,
        "word/numbering.xml": NUMBERING_XML,
        "word/settings.xml": SETTINGS_XML,
    }
    order = ["[Content_Types].xml", "_rels/.rels", "word/document.xml",
             "word/_rels/document.xml.rels", "word/styles.xml", "word/numbering.xml",
             "word/settings.xml", "docProps/core.xml", "docProps/app.xml"]

    # Fail loudly here rather than producing a docx Word refuses to open.
    import xml.etree.ElementTree as ET
    for name, xml in parts.items():
        try:
            ET.fromstring(xml.encode("utf-8"))
        except ET.ParseError as exc:
            raise ValueError("malformed XML in %s: %s" % (name, exc))

    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in order:
            z.writestr(name, parts[name].encode("utf-8"))
    return "builtin-ooxml"


def build_docx(model, path, a4=False):
    try:
        return build_docx_python_docx(model, path, a4)
    except ImportError:
        return build_docx_minimal(model, path, a4)


# ---------------------------------------------------------------------------
# LaTeX
# ---------------------------------------------------------------------------
def tex_escape(text):
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"),
                 ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"),
                 ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")):
        text = text.replace(a, b)
    return text


def build_tex(resume, path):
    L = []
    A = L.append
    A("% Auto-generated by build_resume.py.")
    A("% Source of truth: resume.json - edit that and re-run the builder.")
    A("% Compile with XeLaTeX (NOT pdflatex) so Vietnamese diacritics work.")
    A("")
    A(r"\documentclass[10pt,a4paper]{article}")
    A("")
    A(r"\usepackage[margin=1.6cm,top=1.3cm,bottom=1.3cm]{geometry}")
    A(r"\usepackage{fontspec}")
    A(r"\usepackage[hidelinks]{hyperref}")
    A("")
    A(r"\IfFontExistsTF{Times New Roman}{\setmainfont{Times New Roman}}{}")
    A(r"\IfFontExistsTF{Liberation Serif}{\setmainfont{Liberation Serif}}{}")
    A(r"\IfFontExistsTF{DejaVu Serif}{\setmainfont{DejaVu Serif}}{}")
    A(r"\IfFontExistsTF{TeX Gyre Termes}{\setmainfont{TeX Gyre Termes}}{}")
    A("")
    A(r"\pagestyle{empty}")
    A(r"\setlength{\parindent}{0pt}")
    A(r"\setlength{\parskip}{0pt}")
    A(r"\hyphenpenalty=10000")
    A(r"\exhyphenpenalty=10000")
    A(r"\emergencystretch=3em")
    A(r"\raggedright")
    A(r"\setlength{\itemsep}{0pt}\setlength{\parsep}{0pt}")
    A(r"\setlength{\topsep}{2pt}\setlength{\partopsep}{0pt}")
    A("")
    A(r"\newcommand{\cvsection}[1]{%")
    A(r"  \par\vspace{8pt}%")
    A(r"  {\bfseries\fontsize{10.5}{12.6}\selectfont #1\par}%")
    A(r"  \vspace{1.5pt}%")
    A(r"  {\color{black}\rule{\linewidth}{0.4pt}\par}%")
    A(r"  \vspace{4pt}%")
    A(r"}")
    A("")
    A(r"\begin{document}")
    A("")
    A(r"{\centering\fontsize{15}{17}\selectfont\bfseries %s\par}" % tex_escape(resume["name"]))
    A(r"\vspace{1pt}")
    A(r"{\centering\fontsize{10.5}{12.6}\selectfont %s\par}" % tex_escape(resume.get("headline", "")))
    A(r"\vspace{1pt}")
    contact = resume["contact"]
    bits = []
    for key in ("location", "email", "phone"):
        if contact.get(key):
            bits.append(tex_escape(contact[key]))
    for key in ("linkedin", "github", "website"):
        if contact.get(key):
            bits.append(r"\url{%s}" % contact[key])
    A(r"{\centering\fontsize{9.5}{11.4}\selectfont %s\par}" % r" \textbar{} ".join(bits))
    A("")
    if resume.get("summary"):
        A(r"\vspace{2pt}")
        A(r"{\fontsize{9.5}{11.4}\selectfont %s\par}" % tex_escape(resume["summary"]))
        A(r"\vspace{2pt}")
        A("")
    A(r"\cvsection{PROFESSIONAL EXPERIENCE}")
    A("")
    for job in resume.get("experience", []):
        A(r"\noindent {\fontsize{10}{12}\selectfont \textbf{%s}}{\fontsize{10}{12}\selectfont \textbf{ — %s}}\hfill {\fontsize{10}{12}\selectfont \textit{%s}}\par"
          % (tex_escape(job["title"]), tex_escape(job["company"]), tex_escape(job.get("location", ""))))
        dates = date_range(job)
        if job.get("stack"):
            A(r"\noindent\textit{%s}\hfill {\fontsize{9.5}{11.4}\selectfont \textit{%s}}\par"
              % (tex_escape(job["stack"]), tex_escape(dates)))
        else:
            A(r"\noindent \hfill {\fontsize{9.5}{11.4}\selectfont \textit{%s}}\par" % tex_escape(dates))
        A(r"\vspace{2pt}")
        for block in job.get("blocks", []):
            A(r"\noindent {\fontsize{10}{12}\selectfont \textbf{%s}}\hfill {\fontsize{10}{12}\selectfont \textit{%s}}\par"
              % (tex_escape(block["title"]), tex_escape(date_range(block))))
            if block.get("stack"):
                A(r"\noindent\textit{%s}\par" % tex_escape(block["stack"]))
            A(r"\begin{itemize}")
            for bullet in block.get("bullets", []):
                A(r"  \item %s" % tex_escape(bullet))
            A(r"\end{itemize}")
        A("")
    A("")
    if resume.get("education"):
        A(r"\cvsection{EDUCATION}")
        A("")
        for edu in resume["education"]:
            left = "%s \\textbar{} %s" % (tex_escape(edu.get("degree", "")), tex_escape(edu.get("institution", "")))
            A(r"\noindent \textbf{%s} \textbar{} {\footnotesize%s}\par" % (left, tex_escape(edu.get("end", ""))))
        A("")
    if resume.get("languages"):
        A(r"\cvsection{LANGUAGES}")
        A("")
        A(r"\begin{itemize}")
        for lang in resume["languages"]:
            A(r"  \item %s - %s" % (tex_escape(lang["name"]), tex_escape(lang["level"])))
        A(r"\end{itemize}")
        A("")
    if resume.get("skills"):
        A(r"\cvsection{TECHNICAL SKILLS}")
        A("")
        A(r"\begin{itemize}")
        for cat in resume["skills"]:
            A(r"  \item \textbf{%s:} %s" % (tex_escape(cat["category"]), tex_escape(", ".join(cat["items"]))))
        A(r"\end{itemize}")
        A("")
    A(r"\end{document}")

    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    return path


# ---------------------------------------------------------------------------
# Plain text
# ---------------------------------------------------------------------------
def build_txt(resume, path):
    L = []
    A = L.append
    A(resume["name"])
    A(resume.get("headline", ""))
    A(contact_line(resume["contact"]))
    A("")
    if resume.get("summary"):
        A(resume["summary"])
        A("")
    A("PROFESSIONAL EXPERIENCE")
    for job in resume.get("experience", []):
        A("  %s — %s  ->  %s" % (job["title"], job["company"], job.get("location", "")))
        dates = date_range(job)
        if job.get("stack"):
            A("     %s  ->  %s" % (job["stack"], dates))
        else:
            A("     %s" % dates)
        for block in job.get("blocks", []):
            A("  %s  ->  %s" % (block["title"], date_range(block)))
            if block.get("stack"):
                A("     %s" % block["stack"])
            for bullet in block.get("bullets", []):
                A("    - %s" % bullet)
    A("")
    if resume.get("education"):
        A("EDUCATION")
        for edu in resume["education"]:
            A("  %s | %s | %s" % (edu.get("degree", ""), edu.get("institution", ""), edu.get("end", "")))
        A("")
    if resume.get("languages"):
        A("LANGUAGES")
        for lang in resume["languages"]:
            A("  - %s - %s" % (lang["name"], lang["level"]))
        A("")
    if resume.get("skills"):
        A("TECHNICAL SKILLS")
        for cat in resume["skills"]:
            A("  - %s: %s" % (cat["category"], ", ".join(cat["items"])))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    return path


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------
def build_pdf_pywin32(docx_path, pdf_path):
    import win32com.client

    word = win32com.client.Dispatch("Word.Application")
    word.Visible = False
    doc = None
    try:
        doc = word.Documents.Open(docx_path, ReadOnly=False)
        pages = doc.ComputeStatistics(2)  # wdStatisticPages
        doc.SaveAs(pdf_path, FileFormat=17)  # wdFormatPDF
        return pages
    finally:
        if doc is not None:
            doc.Close(SaveChanges=0)
        word.Quit()


def build_pdf_powershell(docx_path, pdf_path):
    """Fallback: drive Word COM from PowerShell, no pywin32 needed."""
    script = os.path.join(HERE, "build_pdf.ps1")
    if not os.path.exists(script):
        raise FileNotFoundError("build_pdf.ps1 is missing")
    proc = subprocess.run(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", script,
         "-Docx", docx_path, "-Pdf", pdf_path],
        capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or proc.stdout or "powershell failed").strip())
    out = (proc.stdout or "").strip()
    for line in out.splitlines():
        if line.startswith("PAGES="):
            return int(line.split("=", 1)[1])
    return None


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", action="store_true", help="also export PDF")
    ap.add_argument("--pdf-cmd", choices=["auto", "powershell"], default="auto",
                    help="how to export the PDF")
    ap.add_argument("--a4", action="store_true", help="A4 page size instead of the house Letter twips")
    ap.add_argument("--outdir", default=OUTDIR)
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    resume = load_resume()
    model = build_model(resume)

    docx_path = os.path.join(args.outdir, BASENAME + ".docx")
    tex_path = os.path.join(args.outdir, BASENAME + ".tex")
    txt_path = os.path.join(args.outdir, BASENAME + ".txt")
    pdf_path = os.path.join(args.outdir, BASENAME + ".pdf")

    engine = build_docx(model, docx_path, a4=args.a4)
    print("wrote %s  (docx via %s)" % (docx_path, engine))
    build_tex(resume, tex_path)
    print("wrote %s" % tex_path)
    build_txt(resume, txt_path)
    print("wrote %s" % txt_path)

    if args.pdf:
        pages = None
        errors = []
        if args.pdf_cmd in ("auto", "powershell"):
            try:
                pages = build_pdf_pywin32(docx_path, pdf_path)
            except ImportError:
                errors.append("pywin32 not installed")
            except Exception as exc:  # noqa: BLE001
                errors.append("win32com failed: %s" % exc)
        if pages is None and args.pdf_cmd in ("auto", "powershell"):
            try:
                pages = build_pdf_powershell(docx_path, pdf_path)
            except Exception as exc:  # noqa: BLE001
                errors.append("powershell fallback failed: %s" % exc)
        if pages is None:
            print("PDF export failed: %s" % "; ".join(errors), file=sys.stderr)
            print("Run this manually instead:", file=sys.stderr)
            print('  powershell -NoProfile -ExecutionPolicy Bypass -File "%s" -Docx "%s" -Pdf "%s"'
                  % (os.path.join(HERE, "build_pdf.ps1"), docx_path, pdf_path), file=sys.stderr)
            return 1
        print("wrote %s  (%d page%s)" % (pdf_path, pages, "" if pages == 1 else "s"))
        if pages > 1:
            print("WARNING: %d pages - the house rule is 1 page. Trim bullets or set bullets to 9.5pt." % pages)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
