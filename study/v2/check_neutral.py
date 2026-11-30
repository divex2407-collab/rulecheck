#!/usr/bin/env python3
"""Exit 1 if filler/prefill files could help or hurt one of the 8 rules, are the wrong size, or repeat lines.
Usage: check_neutral.py [FILE...]  (default: every file in variants/ except L0.md, and prefill/*)."""
import collections, glob, os, re, sys
from make_filler import SCOPE

here = os.path.dirname(os.path.abspath(__file__))
PAIRS = ["color/colour", "center/centre", "organize/organise", "analyze/analyse", "behavior/behaviour",
         "favorite/favourite", "license/licence", "catalog/catalogue", "defense/defence", "gray/grey",
         "honor/honour", "neighbor/neighbour", "labor/labour", "flavor/flavour", "humor/humour",
         "program/programme", "optimize/optimise", "normalize/normalise", "serialize/serialise",
         "initialize/initialise", "summarize/summarise", "authorize/authorise", "customize/customise",
         "minimize/minimise", "maximize/maximise", "recognize/recognise", "utilize/utilise",
         "standardize/standardise", "synchronize/synchronise", "categorize/categorise", "prioritize/prioritise",
         "finalize/finalise", "visualize/visualise", "localize/localise", "realize/realise", "emphasize/emphasise",
         "dialog/dialogue", "meter/metre", "liter/litre", "theater/theatre", "check/cheque", "tire/tyre",
         "curb/kerb", "plow/plough", "skeptic/sceptic", "canceled/cancelled", "modeling/modelling",
         "labeled/labelled", "traveling/travelling", "enroll/enrol", "fulfill/fulfil", "judgment/judgement",
         "aging/ageing", "artifact/artefact", "offense/offence", "mold/mould", "while/whilst", "learned/learnt"]
# "check", "while", "learned", "aging": plain English words; only the UK form is banned for those
SAFE_US = {"check", "while", "learned"}
BAN = set()
for p in PAIRS:
    us, uk = p.split("/")
    BAN.add(uk)
    if us not in SAFE_US:
        BAN.add(us)
BAN |= {"npm", "pnpm", "yarn", "bun", "npx", "pip", "package manager", "package", "install", "dependency",
        "dependencies", "lockfile", "node_modules", "indent", "indentation", "whitespace", "spaces", "tab", "tabs",
        "prettier", "lint", "style", "type", "types", "typing", "typed", "hint", "hints", "annotation", "annotations",
        "mypy", "pyright", "python", "english", "spanish", "british", "american", "language", "locale", "i18n",
        "translate", "translation", "spelling", "capital", "geography", "test", "tests", "testing", "spec", "specs",
        "unittest", "pytest", "jest", "naming", "branch", "branches", "git", "commit", "merge", "prefix", "wip",
        "make", "makefile", "slugify"}
WORD = re.compile(r"[A-Za-z][A-Za-z_'-]*")
SPANISH = re.compile(r"\b(el|la|los|las|de|del|que|por|una|con|para|hola|gracias|es)\b")
SIZES = {"mid150": 150, "mid600": 600, "mid1500": 1500, "top1500": 1500, "end1500": 1500,
         "mid150s2": 150, "mid150off": 150, "mid150scope": 150}
CHARS = {"d30k": 30000 * 4, "d100k": 100000 * 4, "d100k_s2": 100000 * 4}


def problems(path):
    name, bad = os.path.splitext(os.path.basename(path))[0], []
    text = open(path, encoding="utf-8").read()
    lines = text.replace(SCOPE + "\n\n", "", 1).split("\n")  # the scope line sits inside the rules block
    if name in SIZES:  # the inserted rules block is allowed; check everything else
        i = lines.index("## Project rules")
        lines = lines[:i] + lines[i + 10:]
    if not text.isascii():
        bad.append("non-ASCII text")
    for i, l in enumerate(lines, 1):
        for w in WORD.findall(l):
            if w.lower().strip("'-") in BAN:
                bad.append("line %d: banned word %r" % (i, w))
        if re.search(r"\.(spec|test)\b|\bmake\s+\w+|\bwip/", l):
            bad.append("line %d: rule-like text" % i)
        if SPANISH.search(l.lower()):
            bad.append("line %d: Spanish-looking word" % i)
    for l, c in collections.Counter(x for x in lines if x.strip()).items():
        if c > 3:
            bad.append("line repeated %dx: %r" % (c, l[:60]))
    if name in SIZES:  # filler lines = everything except the rules block (heading + 8 rules + 2 blanks)
        n = len(lines) - 2
        if abs(n - SIZES[name]) > 12:
            bad.append("%d filler lines, wanted ~%d" % (n, SIZES[name]))
    if name in CHARS and abs(len(text) - CHARS[name]) > CHARS[name] * 0.05:
        bad.append("%d chars, wanted ~%d" % (len(text), CHARS[name]))
    return bad


if __name__ == "__main__":
    files = sys.argv[1:] or [f for f in sorted(glob.glob(here + "/variants/*.md")) if not f.endswith("L0.md")] \
        + sorted(glob.glob(here + "/prefill/*"))
    fail = 0
    for f in files:
        b = problems(f)
        print("%s: %s" % (os.path.basename(f), "ok" if not b else "%d problems" % len(b)))
        for x in b[:15]:
            print("  " + x)
        fail += bool(b)
    sys.exit(1 if fail else 0)
