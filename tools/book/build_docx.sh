#!/usr/bin/env bash
# Make a Word copy (.docx) of a built book version from its HTML, then check it word for word.
# Usage: tools/book/build_docx.sh books/<book>/book/<book>_NN.html [--pdf]
#   writes books/<book>/book/<book>_NN.docx; --pdf also checks against the PDF (slow, ~10 min).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
HTML="$(realpath "$1")"; shift || true
STEM="${HTML%.html}"
[ -d "$HERE/node_modules/docx" ] || (cd "$HERE" && npm install --no-audit --no-fund >/dev/null)
TMP="$(mktemp -d)"; trap 'rm -r "$TMP"' EXIT
"$ROOT/tools/image-env/bin/python" "$HERE/docx_blocks.py" "$HTML" "$TMP/blocks.json"
TITLE="$(python3 -c 'import re,sys;print(re.search(r"<title>(.*?)</title>",open(sys.argv[1],encoding="utf-8").read()).group(1))' "$HTML")"
node "$HERE/build_docx.js" "$TMP/blocks.json" "$STEM.docx" "$TITLE"
# Hide Word's spelling and grammar underlines (it flags almost every Hindi word).
python3 - "$STEM.docx" <<'PY'
import shutil, sys, zipfile
path = sys.argv[1]; tmp = path + ".tmp"
with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == "word/settings.xml":
            s = data.decode()
            if "hideSpellingErrors" not in s:
                s = s.replace("<w:defaultTabStop", "<w:hideSpellingErrors/><w:hideGrammaticalErrors/><w:defaultTabStop", 1)
            data = s.encode()
        zout.writestr(item, data)
shutil.move(tmp, path)
PY
python3 "$HERE/check_docx.py" "$STEM" "$@"
