#!/usr/bin/env python3
"""Remove bold (**...**) from a book's text files, except on verse lines (lines starting with ">"
whose text is bold Sanskrit, the Gita Press verse format).

Usage: strip_bold.py <file> ...   (edits in place, prints how many were removed per file)
"""
import re
import sys
from pathlib import Path

BOLD = re.compile(r"\*\*(.+?)\*\*")

for name in sys.argv[1:]:
    p = Path(name)
    lines, n = [], 0
    for line in p.read_text(encoding="utf-8").splitlines(keepends=True):
        if line.lstrip().startswith(">") and line.lstrip(">").strip().startswith("**"):
            lines.append(line)          # a bold Sanskrit line of a verse block
            continue
        line, k = BOLD.subn(r"\1", line)
        lines.append(line)
        n += k
    if n:
        p.write_text("".join(lines), encoding="utf-8")
    print("%s: %d bold removed" % (name, n))
