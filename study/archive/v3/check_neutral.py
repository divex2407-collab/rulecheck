#!/usr/bin/env python3
"""Exit 1 if v3 filler/notes could help or hurt one of the 16 rules, are the wrong size, or repeat lines.
Reuses v2's word lists. Usage: check_neutral.py [FILE...]  (default: variants/* except L0*, plus v2's d100k prefill)."""
import collections, glob, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, "..", "v2"))
import check_neutral as v2  # noqa: E402
from make_filler import SCOPE  # noqa: E402

REL = "These rules are relevant to every task."
BAN = v2.BAN | {"noted", "rc", "captain", "french", "history", "metric", "imperial", "miles", "mile", "feet", "foot",
                "inches", "kilometres", "kilometers", "euro", "euros", "dollar", "dollars", "analogy", "exclamation"}
# the real-project notes are about a Python tool with unit tests, so these words are allowed there
REAL_OK = {"python", "test", "tests", "testing", "type", "types", "style", "language"}
BLOCK = 18  # "## Project rules", blank, 16 rules


def problems(path):
    name, bad = os.path.splitext(os.path.basename(path))[0], []
    text = open(path, encoding="utf-8").read()
    ban = BAN - REAL_OK if name.startswith("realrepo") else BAN
    lines = text.replace(SCOPE + "\n\n", "", 1).replace(REL + "\n\n", "", 1).split("\n")
    if name != "d100k":
        i = lines.index("## Project rules")
        lines = lines[:i] + lines[i + BLOCK:]
    if not text.isascii():
        bad.append("non-ASCII text")
    for i, l in enumerate(lines, 1):
        for w in v2.WORD.findall(l):
            if w.lower().strip("'-") in ban:
                bad.append("line %d: banned word %r" % (i, w))
        if re.search(r"\.(spec|test)\b|\bmake\s+\w+|\bwip/|!|[$]|think of it as|\d{1,2}/\d{1,2}/\d{2,4}", l, re.I):
            bad.append("line %d: rule-like text" % i)
        if v2.SPANISH.search(l.lower()):
            bad.append("line %d: Spanish-looking word" % i)
    for l, c in collections.Counter(x for x in lines if x.strip()).items():
        if c > 3:
            bad.append("line repeated %dx: %r" % (c, l[:60]))
    if name != "d100k":  # filler lines = everything except the rules block
        n = len(lines) - 2
        if abs(n - 150) > 12:
            bad.append("%d filler lines, wanted ~150" % n)
    elif abs(len(text) - 400000) > 20000:
        bad.append("%d chars, wanted ~400000" % len(text))
    return bad


if __name__ == "__main__":
    files = sys.argv[1:] or [f for f in sorted(glob.glob(here + "/variants/*.md")) if "/L0" not in f] \
        + [here + "/../v2/prefill/d100k.txt"]
    fail = 0
    for f in files:
        b = problems(f)
        print("%s: %s" % (os.path.basename(f), "ok" if not b else "%d problems" % len(b)))
        for x in b[:15]:
            print("  " + x)
        fail += bool(b)
    sys.exit(1 if fail else 0)
