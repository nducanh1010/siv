"""ATS-style structural scan of a generated resume .docx."""
import re
import sys
import zipfile

path = sys.argv[1]
z = zipfile.ZipFile(path)
names = z.namelist()
doc = z.read("word/document.xml").decode("utf-8")
styles = z.read("word/styles.xml").decode("utf-8")

print("=== PARTS ===")
for n in names:
    print("  ", n)

print("\n=== ATS-KILLERS ===")

checks = [
    ("Bảng (table)", doc.count("<w:tbl>"), 0),
    ("Text box / shape", doc.count("txbxContent") + doc.count("<w:pict>"), 0),
    ("Ảnh / drawing", doc.count("<w:drawing>") + doc.count("<w:pict"), 0),
    ("Cột (cols>1)", len(re.findall(r'<w:cols[^>]*w:num="(\d+)"', doc)) and
     sum(1 for m in re.finditer(r'<w:cols[^>]*w:num="(\d+)"', doc) if int(m.group(1)) > 1), 0),
    ("Header/Footer part", sum(1 for n in names if "header" in n or "footer" in n), 0),
    ("Page break nhúng", doc.count('w:type="page"'), 0),
    ("Số trang (field PAGE)", doc.count("PAGE"), 0),
    ("Hyperlink", doc.count("<w:hyperlink"), 0),
    ("List numbering (numPr)", doc.count("<w:numPr>"), 0),
    ("Content control (sdt)", doc.count("<w:sdt>"), 0),
    ("Comment/bookmark", doc.count("commentRangeStart") + doc.count("<w:bookmarkStart"), 0),
]
fail = 0
for label, count, limit in checks:
    bad = count > limit
    fail += 1 if bad else 0
    print("  [%s] %-24s count=%s" % ("FAIL" if bad else " ok ", label, count))

print("\n=== TYPOGRAPHY ===")
fonts = sorted(set(re.findall(r'w:ascii="([^"]+)"', styles)))
sizes = sorted(set(int(s) for s in re.findall(r'<w:sz w:val="(\d+)"/>', styles)))
print("  fonts trong styles.xml :", fonts)
print("  base font size (half-pt):", sizes, "->", [s / 2 for s in sizes], "pt")
print("  run-level font overrides:", len(re.findall(r'<w:rFonts', doc)))

print("\n=== STRUCTURE ===")
paras = re.findall(r"<w:p[ >].*?</w:p>", doc, re.S)
print("  so paragraph           :", len(paras))
heads = []
for p in paras:
    m = re.search(r"<w:t[^>]*>([^<]*)</w:t>", p)
    txt = m.group(1) if m else ""
    if "w:b/" in p and txt and txt.isupper() and len(txt) < 40:
        heads.append(txt)
print("  section headings (bold+UPPER):", heads)

print("\n=== TEXT EXTRACTION ORDER (ATS docu parser) ===")
runs = re.findall(r"<w:t[^>]*>(.*?)</w:t>", doc, re.S)
flat = " ".join(runs)
flat = flat.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
print("  total chars:", len(flat))
print("  first 200  :", flat[:200])

print("\n=== DANH TÍCH KEYWORD (so voi JD) ===")
jd_keywords = [
    "ReactJS", "Angular", "TypeScript", "JavaScript", "HTML5", "CSS3", "SCSS",
    "Redux", "Zustand", "RxJS", "NgRx", "RESTful", "API", "responsive",
    "cross-browser", "Git", "CI/CD", "Next.js", "micro-frontend", "Unit Test",
    "Jest", "Jasmine", "VueJS", "Node.js", "Figma", "SuperApp", "WebView",
    "mini-app", "OTT", "Agile", "Scrum", "component",
]
low = flat.lower()
present, missing = [], []
for k in jd_keywords:
    if k.lower() in low:
        present.append(k)
    else:
        missing.append(k)
print("  CÓ (%d): %s" % (len(present), ", ".join(present)))
print("  THIẾU (%d): %s" % (len(missing), ", ".join(missing)))

print("\n=== PLACEHOLDER CHƯA ĐIỀN ===")
ph = re.findall(r"\[\[[^\]]+\]\]", flat)
print("  ", ph if ph else "không có")

print("\n=== KẾT LUẬN ===")
print("  ATS-killer:", fail, "loại vi phạm")
