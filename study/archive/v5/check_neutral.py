#!/usr/bin/env python3
"""Exit 1 if a v5 variant's filler could help or hurt a rule, is the wrong size, or repeats lines; if a variant is not its
seed's base plus exactly the one expected line; or if a base's rules block is not mixB's 8 rules.
Usage: check_neutral.py [FILE...] (default: variants/*)."""
import difflib, glob, importlib.util, os, sys

here = os.path.dirname(os.path.abspath(__file__))
load = lambda n, p: (lambda s: (lambda m: (s.loader.exec_module(m), m)[1])(importlib.util.module_from_spec(s)))(importlib.util.spec_from_file_location(n, os.path.join(here, p)))
v3 = load("v3_check_neutral", "../v3/check_neutral.py")
mk = load("v5_make_variants", "make_variants.py")


def diff_problems(path, seed, cond):
    base = os.path.join(here, "variants", "seed%s_base.md" % seed)
    if cond == "base":
        lines = open(base).read().split("\n")
        i = lines.index("## Project rules")
        return [] if lines[i:i + 2 + len(mk.mv.V2)] == ["## Project rules", ""] + mk.mv.V2 else ["rules block is not mixB's"]
    d = [l for l in difflib.unified_diff(open(base).read().split("\n"), open(path).read().split("\n"), lineterm="", n=0)
         if l[:1] in "+-" and l[:3] not in ("+++", "---")]
    return [] if d == ["+" + mk.ADDED[cond]] else ["not base plus exactly one line %r: %r" % (mk.ADDED[cond], d[:4])]


if __name__ == "__main__":
    fail = 0
    for f in sys.argv[1:] or sorted(glob.glob(here + "/variants/*.md")):
        name = os.path.splitext(os.path.basename(f))[0]
        seed, cond = name[4:].split("_")
        v3.BLOCK = 2 + len(mk.mv.V2) + (cond != "base")  # heading, blank, rules, the one extra line
        b = v3.problems(f) + diff_problems(f, seed, cond)
        print("%s: %s" % (name, "ok" if not b else "%d problems" % len(b)))
        for x in b[:15]:
            print("  " + x)
        fail += bool(b)
    sys.exit(1 if fail else 0)
