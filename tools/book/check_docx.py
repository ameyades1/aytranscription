"""Word-for-word check of a book's .docx against its .html and .epub (and optionally its .pdf).

Usage: python3 check_docx.py books/<book>/book/<book>_NN [--pdf]
The HTML must match exactly. The EPUB normally differs only by its navigation menu entries.
With --pdf, compares consonant skeletons instead of words (slow, ~10 min): Chrome's PDF text layer
drops vowel signs, reph and some conjuncts (श्ल, द्ग, ड्ड, क्ष...), so only unexplained differences matter.
"""
import re, sys, zipfile, difflib, unicodedata
from html.parser import HTMLParser

book = sys.argv[1]  # path stem, e.g. .../ashma_gita_07


class Txt(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0
    def handle_starttag(self, t, a):
        if t in ("style", "title", "head", "script"): self.skip += 1
        if t in ("p", "div", "h1", "h2", "h3", "li", "br", "section", "blockquote", "tr"): self.out.append("\n")
    def handle_endtag(self, t):
        if t in ("style", "title", "head", "script"): self.skip -= 1
    def handle_data(self, d):
        if not self.skip: self.out.append(d)


def html_text(s):
    p = Txt(); p.feed(s); return "".join(p.out)


def words(s):
    s = unicodedata.normalize("NFC", s)
    return s.split()


def docx_words():
    x = zipfile.ZipFile(book + ".docx").read("word/document.xml").decode()
    x = re.sub(r"</w:p>", "\n", x)
    x = re.sub(r"<w:br/>", "\n", x)
    t = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>|(\n)", x) and
                [a or b for a, b in re.findall(r"<w:t[^>]*>([^<]*)</w:t>|(\n)", x)])
    import html
    return words(html.unescape(t))


def epub_words():
    z = zipfile.ZipFile(book + ".epub")
    opf_path = re.search(r'full-path="([^"]+)"', z.read("META-INF/container.xml").decode()).group(1)
    opf = z.read(opf_path).decode()
    root = opf_path.rsplit("/", 1)[0] + "/" if "/" in opf_path else ""
    items = dict(re.findall(r'<item [^>]*?id="([^"]+)"[^>]*?href="([^"]+)"', opf))
    items.update({i: h for h, i in re.findall(r'<item [^>]*?href="([^"]+)"[^>]*?id="([^"]+)"', opf)})
    spine = re.findall(r'<itemref [^>]*idref="([^"]+)"', opf)
    text = ""
    for s in spine:
        text += html_text(z.read(root + items[s]).decode()) + "\n"
    return words(text), spine, [items[s] for s in spine]


def pdf_words():
    import pdfplumber
    out = []
    with pdfplumber.open(book + ".pdf") as pdf:
        for pg in pdf.pages:
            lines = (pg.extract_text() or "").split("\n")
            # drop the page-number footer line
            if lines and re.fullmatch(r"\s*[0-9०-९ivxlc]+\s*", lines[-1]): lines = lines[:-1]
            out.append("\n".join(lines))
    return words("\n".join(out))


def diff(a, b, na, nb, show=40):
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
    print(f"\n=== {na} ({len(a)} words) vs {nb} ({len(b)} words): {len(ops)} differences")
    for tag, i1, i2, j1, j2 in ops[:show]:
        ctx = " ".join(a[max(0, i1 - 4):i1])
        print(f"  {tag}: [{' '.join(a[i1:i2])}] -> [{' '.join(b[j1:j2])}]   after: …{ctx}")
    return ops



def skel(ws):
    s = unicodedata.normalize("NFD", " ".join(ws))
    return [c for c in s if ("\u0915" <= c <= "\u0939" and c != "र") or c.isdigit() or "a" <= c.lower() <= "z"]


D = docx_words()
H = words(html_text(open(book + ".html", encoding="utf-8").read()))
bad = len(diff(D, H, "docx", "html"))
E, spine, hrefs = epub_words()
diff(D, E, "docx", "epub")
if "--pdf" in sys.argv:
    # PDF text-layer losses (conjuncts, list numbers typed as text) are expected; list everything else.
    benign = {"शल", "दग", "टठ", "टट", "झ", "लश", "स", "कष", "डड", "डढ", "ध", "दधय", "ख", "ह", "फ", "गद", "षक", "हन"}
    a, b = skel(D), skel(pdf_words())
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
    rest = [o for o in ops if not ((o[0] == "delete" and "".join(a[o[1]:o[2]]) in benign)
                                   or (o[0] == "insert" and "".join(b[o[3]:o[4]]).isdigit()))]
    print(f"\n=== docx vs pdf (consonant skeleton): {len(ops)} differences, {len(rest)} not explained by PDF text-layer losses")
    for t, i1, i2, j1, j2 in rest[:80]:
        print(f"  {t}: [{''.join(a[i1:i2])[:60]}] -> [{''.join(b[j1:j2])[:60]}]   after: …{''.join(a[max(0, i1 - 15):i1])}")
sys.exit(1 if bad else 0)
