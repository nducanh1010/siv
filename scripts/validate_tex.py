#!/usr/bin/env python3
r"""
Static sanity check for a generated .tex file (no TeX engine required).

Checks:
  1. Braces balance, ignoring escaped \{ \} and comments
  2. Every \begin{X} has a matching \end{X}, in order
  3. No unescaped LaTeX special character leaked from user content
  4. Required preamble pieces are present
  5. Single-column: no multicols / paracol / twocolumn / minipage
  6. Vietnamese-capable: fontspec present, font chosen from the fallback chain

Usage: python validate_tex.py <file.tex>
Exit 0 = OK, 1 = problems found.
"""

import re
import sys

# { and } are structural LaTeX grouping, not content specials - not flagged here.
SPECIALS = set("&#$%_~^")

REQUIRED = [
    ("\\documentclass", "documentclass"),
    ("\\usepackage{fontspec}", "fontspec (needed for Vietnamese)"),
    ("\\begin{document}", "document body start"),
    ("\\end{document}", "document body end"),
    ("\\usepackage[margin=", "geometry margins"),
    ("\\hyphenpenalty=10000", "hyphenation disabled"),
]

MULTI_COL = ["multicols", "paracol", "twocolumn", "minipage", "sidewaysfigure"]


def strip_comments(text):
    out = []
    for line in text.splitlines():
        # drop from an unescaped % to end of line
        m = re.search(r"(?<!\\)%", line)
        if m:
            line = line[:m.start()]
        out.append(line)
    return "\n".join(out)


def check_braces(text):
    depth = 0
    line_no = 1
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\n":
            line_no += 1
        elif ch == "\\":
            i += 2          # skip the escaped character
            continue
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                return "unmatched '}' at line %d" % line_no
        i += 1
    if depth != 0:
        return "unbalanced braces: %d left open" % depth
    return None


def check_envs(text):
    stack = []
    for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", text):
        kind, name = m.group(1), m.group(2)
        if kind == "begin":
            stack.append(name)
        else:
            if not stack:
                return "\\end{%s} without matching \\begin" % name
            if stack[-1] != name:
                return "\\end{%s} closes \\begin{%s}" % (name, stack[-1])
            stack.pop()
    if stack:
        return "unclosed environments: %s" % ", ".join(stack)
    return None


def check_unescaped(text):
    """Look for specials in the document body that are not part of a command."""
    problems = []
    body = text.split("\\begin{document}", 1)[-1].split("\\end{document}", 1)[0]
    for line_no, line in enumerate(body.splitlines(), 1):
        s = line
        # remove all complete commands so their arguments are not flagged
        s = re.sub(r"\\[a-zA-Z@]+\*?(\[[^\]]*\])?(\{[^{}]*\})?", "", s)
        s = re.sub(r"\\[^a-zA-Z]", "", s)   # escaped specials
        for ch in SPECIALS:
            if ch in s:
                problems.append("line %d: unescaped '%s' -> %s" % (line_no, ch, line.strip()[:70]))
    return problems


def main(argv=None):
    argv = argv or sys.argv[1:]
    if len(argv) != 1:
        print("usage: validate_tex.py <file.tex>")
        return 1

    path = argv[0]
    with open(path, "r", encoding="utf-8") as fh:
        raw = fh.read()
    text = strip_comments(raw)

    problems = []

    err = check_braces(text)
    if err:
        problems.append("braces: " + err)

    err = check_envs(text)
    if err:
        problems.append("environments: " + err)

    problems.extend("content: " + p for p in check_unescaped(text))

    # Consecutive itemize environments mean each bullet became its own list,
    # which renders with a vertical gap between every bullet.
    if re.search(r"\\end\{itemize\}\s*\\begin\{itemize\}", text):
        problems.append("consecutive itemize environments - bullets will each be "
                        "separated by a gap; group them into one itemize")

    for token, label in REQUIRED:
        if token not in text:
            problems.append("missing: %s (%s)" % (token, label))

    for token in MULTI_COL:
        if token in text:
            problems.append("MULTI-COLUMN / layout-box command found: %s "
                            "(breaks ATS text-extraction order)" % token)

    if "fontspec" not in text:
        problems.append("fontspec missing - Vietnamese diacritics will not render")

    fonts = re.findall(r"\\setmainfont\{([^}]+)\}", text)
    if not fonts:
        problems.append("no \\setmainfont - no font fallback chain")
    else:
        print("font fallback chain: %s" % " -> ".join(fonts))

    if problems:
        print("FAIL - %d problem(s):" % len(problems))
        for p in problems:
            print("  - %s" % p)
        return 1

    print("OK - %s" % path)
    print("  %d lines, %d bytes" % (len(raw.splitlines()), len(raw.encode("utf-8"))))
    print("  braces balanced, environments paired, specials escaped")
    print("  single column confirmed, fontspec + fallback chain present")
    return 0


if __name__ == "__main__":
    sys.exit(main())
