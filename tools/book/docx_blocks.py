"""Parse a book's HTML (book/<book>.html from build_pdf.py) into a flat JSON list of blocks for build_docx.js.

Usage: tools/image-env/bin/python docx_blocks.py <book>.html <blocks.json>
Run through build_docx.sh, which does both steps. Needs Pillow (tools/image-env) for image sizes.
"""
import json, sys, os
from html.parser import HTMLParser
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
base = os.path.dirname(os.path.abspath(src))

BLOCK_DIV = {"invocation", "main", "sub", "tagline", "verse", "caption-name", "caption",
             "pair-head", "ornament", "motto", "part", "ch", "partpage", "gap", "rule"}


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.stack, self.cur = [], [], None
        self.bold = self.sup = self.ital = 0
        self.in_style = self.in_title = False
        self.list_stack = []
        self.pending_break = False

    def ctx(self):
        return [c for t, c in self.stack]

    def start_block(self, kind, cls=""):
        ctx = self.ctx()
        b = {"kind": kind, "cls": cls, "runs": [],
             "intro": "intro" in ctx, "quote": "blockquote" in [t for t, _ in self.stack],
             "imprint": "page imprint" in ctx, "pair": "pair" in ctx}
        if self.list_stack:
            b["list"] = self.list_stack[-1]
        if self.pending_break:
            b["pageBreak"] = True
            self.pending_break = False
        self.cur = b

    def end_block(self):
        if self.cur is not None:
            self.blocks.append(self.cur)
            self.cur = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class", "")
        if tag == "style": self.in_style = True; return
        if tag == "title": self.in_title = True; return
        if tag in ("br",):
            if self.cur is not None: self.cur["runs"].append({"br": True})
            return
        if tag == "img":
            path = os.path.normpath(os.path.join(base, a["src"]))
            w, h = Image.open(path).size
            self.end_block()
            b = {"kind": "img", "cls": cls, "path": path, "w": w, "h": h, "alt": a.get("alt", "")}
            if self.pending_break: b["pageBreak"] = True; self.pending_break = False
            self.blocks.append(b)
            return
        self.stack.append((tag, cls))
        if tag == "section" or (tag == "div" and cls == "toc"):
            if self.blocks: self.pending_break = True
        if tag in ("ul", "ol"):
            self.list_stack.append(tag)
        if tag in ("p", "h1", "h2", "li") or (tag == "div" and cls in BLOCK_DIV):
            self.end_block()
            if tag == "div" and cls == "partpage":
                self.pending_break = True
            self.start_block(tag if tag != "div" else cls, cls)
        if tag in ("strong", "b"): self.bold += 1
        if tag == "sup": self.sup += 1
        if tag in ("em", "i"): self.ital += 1
        if tag == "span" and cls == "src" and self.cur is not None:
            self.cur["runs"].append({"br": True}); self.cur["srcspan"] = True

    def handle_endtag(self, tag):
        if tag == "style": self.in_style = False; return
        if tag == "title": self.in_title = False; return
        if not self.stack: return
        t, cls = self.stack.pop()
        if tag in ("strong", "b"): self.bold -= 1
        if tag == "sup": self.sup -= 1
        if tag in ("em", "i"): self.ital -= 1
        if tag in ("ul", "ol"): self.list_stack.pop()
        if tag in ("p", "h1", "h2", "li") or (tag == "div" and cls in BLOCK_DIV):
            if self.cur is not None and self.cur["kind"] == "partpage":
                self.cur["breakAfter"] = True
            self.end_block()

    def handle_data(self, d):
        if self.in_style or self.in_title or self.cur is None: return
        import re
        d = re.sub(r"\s+", " ", d)
        if not d: return
        self.cur["runs"].append({"text": d, "bold": self.bold > 0, "sup": self.sup > 0, "italics": self.ital > 0})


p = P()
html = open(src, encoding="utf-8").read()
# keep spacing faithful: collapse whitespace like a browser does
p.feed(html)
p.end_block()
for b in p.blocks:  # trim leading/trailing spaces of the block (browser behaviour)
    r = [x for x in b.get("runs", [])]
    while r and "text" in r[0] and not r[0]["text"].strip(): r.pop(0)
    while r and "text" in r[-1] and not r[-1]["text"].strip(): r.pop()
    if r and "text" in r[0]: r[0]["text"] = r[0]["text"].lstrip()
    if r and "text" in r[-1]: r[-1]["text"] = r[-1]["text"].rstrip()
    if "runs" in b: b["runs"] = r
json.dump(p.blocks, open(out, "w", encoding="utf-8"), ensure_ascii=False)
print(len(p.blocks), "blocks")
