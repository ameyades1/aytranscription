#!/usr/bin/env python3
"""Who keeps what in the book's edit step, so that parallel chapter editors never both remove the
same material.

Usage: edit_plan.py <book dir> validate     check edit_plan/ before the editors start
       edit_plan.py <book dir> tasks <N>     print chapter N's assignments (filled into prompt 07)
       edit_plan.py <book dir> check         after the editors: every kept copy is still there

edit_plan/repeated.json (prompt 07_assign_repeated) gives each Repeated material item exactly one
keeper chapter; edit_plan/boundary_NN.json (prompt 07_assign_boundary) gives each passage told at
both sides of the boundary between chapters N and N+1 one keeper, with the passage's first words
in each chapter.

check fails (exit 1) when
- a kept boundary passage is no longer in its keeper chapter;
- an editor recorded a removal (edit_notes/NN.json "removed") of an item its chapter keeps, or of
  an id that is not in edit_plan/;
- the anchor recorded for a removed Repeated item is not in the keeper chapter.
Anchors match ignoring punctuation, and allow small edits by the keeper's editor (most of the words
in order), since that editor may smooth the sentence.
"""
import difflib
import json
import re
import sys
from pathlib import Path

PUNCT = re.compile(r"[।॥,.;:!?\"'“”‘’()\[\]{}\-–—…*>#]")


def tokens(text):
    return PUNCT.sub(" ", text).split()


def present(anchor, text, ratio=0.8):
    """True if anchor's words appear in text in order, allowing a few changed words."""
    a, t = tokens(anchor), tokens(text)
    if not a:
        return False
    n = len(a)
    if " ".join(a) in " ".join(t):
        return True
    first = set(a[:3])
    for i, w in enumerate(t):
        if w in first:
            window = t[max(0, i - 3):i + n + 3]
            m = difflib.SequenceMatcher(None, a, window, autojunk=False)
            if sum(b.size for b in m.get_matching_blocks()) >= ratio * n:
                return True
    return False


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit("%s: not valid JSON (%s); delete it and re-run the step" % (path, e))


def load(book):
    plan = book / "edit_plan"
    repeated = read_json(plan / "repeated.json")
    boundaries = []
    for f in sorted(plan.glob("boundary_*.json")):
        n = int(f.stem.split("_")[1])
        for item in read_json(f):
            item["chapters"] = (n, n + 1)
            boundaries.append(item)
    return repeated, boundaries


def chapter(book, n, folder="chapters"):
    p = book / folder / ("%02d_chapter.txt" % n)
    return p.read_text(encoding="utf-8") if p.exists() else ""


def chapters(book):
    return [int(l.split()[0]) for l in (book / "chapters.txt").read_text(encoding="utf-8").splitlines()
            if l.split() and l.split()[0].isdigit()]


def validate(book):
    repeated, boundaries = load(book)
    nums, errors, ids = set(chapters(book)), [], []
    for r in repeated:
        ids.append(r["id"])
        if r.get("keep_in") not in nums:
            errors.append("%s: keep_in %r is not a chapter" % (r["id"], r.get("keep_in")))
    for b in boundaries:
        ids.append(b["id"])
        if b.get("keep_in") not in b["chapters"]:
            errors.append("%s: keep_in %r is not chapter %d or %d" % (b["id"], b.get("keep_in"), *b["chapters"]))
        for key, n in zip(("anchor_first", "anchor_second"), b["chapters"]):
            if not present(b.get(key, ""), chapter(book, n, "chapters_before_edit"), ratio=1.0):
                errors.append("%s: %s not found in chapter %d" % (b["id"], key, n))
    errors += ["duplicate id %s" % i for i in sorted({i for i in ids if ids.count(i) > 1})]
    return errors


def tasks(book, n):
    repeated, boundaries = load(book)
    keep_b = [b for b in boundaries if b["keep_in"] == n and n in b["chapters"]]
    drop_b = [b for b in boundaries if b["keep_in"] != n and n in b["chapters"]]
    keep_r = [r for r in repeated if r["keep_in"] == n]
    other_r = [r for r in repeated if r["keep_in"] != n]
    mine = lambda b: b["anchor_first"] if b["chapters"][0] == n else b["anchor_second"]
    L = ["Keep in your chapter (never remove or shorten):"]
    L += ['- %s (boundary passage, starts "%s")' % (b["id"], mine(b)) for b in keep_b]
    L += ["- %s: %s%s" % (r["id"], r["item"], " (%s)" % r["note"] if r.get("note") else "") for r in keep_r]
    if len(L) == 1:
        L.append("- none")
    L += ["", "Boundary passages to remove from your chapter:"]
    L += ['- %s: %s; starts "%s"; kept in chapter %d' % (b["id"], b["what"], mine(b), b["keep_in"]) for b in drop_b] or ["- none"]
    L += ["", "Repeated material kept in other chapters (look for these in yours):"]
    L += ["- %s: %s; kept in chapter %d%s" % (r["id"], r["item"], r["keep_in"],
                                             " (%s)" % r["note"] if r.get("note") else "") for r in other_r] or ["- none"]
    return "\n".join(L)


def check(book):
    repeated, boundaries = load(book)
    by_id = {x["id"]: x for x in repeated + boundaries}
    errors = []
    for b in boundaries:
        k = b["keep_in"]
        anchor = b["anchor_first"] if b["chapters"][0] == k else b["anchor_second"]
        if not present(anchor, chapter(book, k)):
            errors.append('%s: kept passage "%s" is missing from chapter %d' % (b["id"], anchor, k))
    for f in sorted((book / "edit_notes").glob("[0-9]*.json")):
        n = int(f.stem)
        for r in read_json(f).get("removed", []):
            item = by_id.get(r.get("id"))
            if not item:
                errors.append("chapter %d: removed unknown item %r" % (n, r.get("id")))
            elif item["keep_in"] == n:
                errors.append("chapter %d: removed %s, which it keeps" % (n, item["id"]))
            elif item["id"].startswith("R") and not present(r.get("anchor", ""), chapter(book, item["keep_in"])):
                errors.append('chapter %d: removed %s, but its anchor "%s" is not in chapter %d'
                              % (n, item["id"], r.get("anchor", ""), item["keep_in"]))
    return errors


def main(argv):
    book, cmd = Path(argv[0]), argv[1]
    if cmd == "tasks":
        print(tasks(book, int(argv[2])))
        return 0
    errors = validate(book) if cmd == "validate" else check(book)
    for e in errors:
        print(e)
    print("%s: %s" % (cmd, "%d problem(s)" % len(errors) if errors else "ok"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
