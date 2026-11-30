"""Full structural analysis of a .docx resume: paragraphs, styles, tables, fonts."""
import re
import sys
import zipfile

path = sys.argv[1]
z = zipfile.ZipFile(path)
names = z.namelist()
print("=== PARTS ===")
for n in names:
    print("   %-40s %8d" % (n, z.getinfo(n).file_size))

doc = z.read("word/document.xml").decode("utf-8")


def unesc(s):
    return (s.replace("&lt;", "<").replace("&gt;", ">")
             .replace("&quot;", '"').replace("&apos;", "'")
             .replace("&amp;", "&"))


print("\n=== BODY STRUCTURE ===")
body = doc.split("<w:body>", 1)[-1]
# walk top-level children in order
idx = 0
para_no = 0
table_no = 0
while True:
    m = re.search(r"<w:(p|tbl|sectPr)[ >]", body[idx:])
    if not m:
        break
    kind = m.group(1)
    start = idx + m.start()
    if kind == "p":
        end = body.find("</w:p>", start)
        end = len(body) if end < 0 else end + 6
        chunk = body[start:end]
        idx = end
        para_no += 1
        style = re.search(r'<w:pStyle w:val="([^"]+)"', chunk)
        style = style.group(1) if style else ""
        bold = "<w:b/>" in chunk
        texts = re.findall(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>", chunk, re.S)
        txt = unesc("".join(texts))
        numpr = "<w:numPr>" in chunk
        sz = re.findall(r'<w:sz w:val="(\d+)"/>', chunk)
        szs = ",".join(str(x) for x in sorted(set(int(s) / 2 for s in sz))) if sz else ""
        flag = ("B" if bold else " ") + ("N" if numpr else " ")
        print("  p%-3d [%s]%s %-38s %s" % (para_no, flag, szs, style, txt[:95]))
    elif kind == "tbl":
        end = body.find("</w:tbl>", start)
        end = len(body) if end < 0 else end + 8
        chunk = body[start:end]
        idx = end
        table_no += 1
        rows = len(re.findall(r"<w:tr[ >]", chunk))
        cols = len(re.findall(r"<w:tc>", chunk.split("</w:tr>")[0])) if rows else 0
        texts = re.findall(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>", chunk, re.S)
        first = unesc(" ".join(texts))[:150]
        print("  >> TABLE %d : %d rows, first row cells=%d | %s"
              % (table_no, rows, cols, first))
    else:
        print("  >> sectPr")
        idx = start + 200
        break

print("\n=== STYLES / TYPOGRAPHY ===")
if "word/styles.xml" in names:
    st = z.read("word/styles.xml").decode("utf-8")
    fonts = sorted(set(re.findall(r'w:ascii="([^"]+)"', st)))
    sizes = sorted(set(int(s) / 2 for s in re.findall(r'<w:sz w:val="(\d+)"/>', st)))
    print("  default fonts:", fonts)
    print("  default sizes:", sizes)
    named = re.findall(r'<w:style [^>]*w:styleId="([^"]+)"', st)
    print("  named styles  :", ", ".join(named[:40]))
doc_fonts = sorted(set(re.findall(r'w:ascii="([^"]+)"', doc)))
print("  fonts used in body:", doc_fonts)
print("  body sizes:", sorted(set(int(s) / 2 for s in re.findall(r'<w:sz w:val="(\d+)"/>', doc))))

print("\n=== RISK FLAGS ===")
flags = [
    ("Tables", doc.count("<w:tbl>")),
    ("Images/drawings", doc.count("<w:drawing>") + doc.count("<w:pict>")),
    ("Text boxes", doc.count("txbxContent")),
    ("Columns (w:cols num>1)", sum(1 for m in re.finditer(r'<w:cols[^>]*w:num="(\d+)"', doc) if int(m.group(1)) > 1)),
    ("Header/footer parts", sum(1 for n in names if "header" in n or "footer" in n)),
    ("Page breaks", doc.count('w:type="page"')),
    ("Numbering (numPr)", doc.count("<w:numPr>")),
    ("Manual bullet chars", doc.count("•")),
    ("Content controls", doc.count("<w:sdt>")),
    ("Hyperlinks", doc.count("<w:hyperlink")),
    ("Columns/section breaks", doc.count("<w:sectPr")),
]
for label, c in flags:
    print("  %-28s %d" % (label, c))

txt_all = unesc("".join(re.findall(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>", doc, re.S)))
print("\n  total extracted chars:", len(txt_all))
print("\n=== FULL TEXT (paragraph-joined) ===")
print(txt_all)
