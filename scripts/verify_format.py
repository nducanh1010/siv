"""Verify the generated CV matches the reference resume's formatting."""
import re
import sys
import zipfile

path = sys.argv[1]
z = zipfile.ZipFile(path)
names = z.namelist()

import xml.dom.minidom as md
for n in names:
    if n.endswith(".xml") or n.endswith(".rels"):
        md.parseString(z.read(n))
print("parts: %d, all XML parts well-formed" % len(names))

doc = z.read("word/document.xml").decode("utf-8")
st = z.read("word/styles.xml").decode("utf-8")
has_num = "word/numbering.xml" in names

checks = [
    ("numbering.xml present", has_num),
    ("numPr in ListBullet style", "<w:numPr>" in st),
    ("numbering.xml has numId 1", "word/numbering.xml" in names and
     'w:numId="1"' in z.read("word/numbering.xml").decode("utf-8")),
    ("ListBullet style used", 'w:val="ListBullet"' in doc),
    ("ListBullet style defined", 'w:styleId="ListBullet"' in st),
    ("no literal bullet char", "•" not in doc),
    ("no grey text (black only)", "595959" not in doc),
    ("rule colour black", 'w:color="000000"' in doc),
    ("right tab at 9360", 'w:val="right" w:pos="9360"' in doc),
    ("rules present", doc.count("<w:pBdr>") > 0),
    ("single font (Calibri only)", set(re.findall(r'w:ascii="([^"]+)"', doc)) <= {"Calibri"}),
]

print()
ok = True
for label, passed in checks:
    print("  [%s] %s" % ("ok " if passed else "FAIL", label))
    ok = ok and passed

sizes = sorted(set(int(s) / 2 for s in re.findall(r'<w:sz w:val="(\d+)"/>', doc)))
print("\n  body font sizes (pt):", sizes)
print("  tab stops:", sorted(set(re.findall(r'w:pos="(\d+)"', doc))))
print("  bullets:", doc.count("<w:numPr>"), "| rules:", doc.count("<w:pBdr>"))
print("\n  RESULT:", "ALL CHECKS PASS" if ok else "SOME CHECKS FAILED")
sys.exit(0 if ok else 1)
