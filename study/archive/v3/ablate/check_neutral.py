#!/usr/bin/env python3
"""Exit 1 if an ablation variant's filler could help or hurt a rule, is the wrong size, or repeats lines, or if it is not
exactly mix/variants/mixB.md plus one added rule line. Reuses mix's checker. Usage: check_neutral.py [FILE...] (default: variants/*)."""
import difflib, glob, importlib.util, os, sys

here = os.path.dirname(os.path.abspath(__file__))
load = lambda n, p: (lambda s: (lambda m: (s.loader.exec_module(m), m)[1])(importlib.util.module_from_spec(s)))(importlib.util.spec_from_file_location(n, os.path.join(here, p)))
v3 = load("v3_check_neutral", "../check_neutral.py")
av = load("abl_make_variants", "make_variants.py")

def one_line_added(path):
    a = open(os.path.join(here, "..", "mix", "variants", "mixB.md")).read().split("\n")
    b = open(path).read().split("\n")
    d = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")]
    return [] if len(d) == 1 and d[0][0] == "+" else ["not mixB plus exactly one added line: %r" % d[:4]]

if __name__ == "__main__":
    fail = 0
    for f in sys.argv[1:] or sorted(glob.glob(here + "/variants/*.md")):
        name = os.path.splitext(os.path.basename(f))[0]
        v3.BLOCK = 2 + len(av.BLOCKS[name])  # heading, blank, rules
        b = v3.problems(f) + one_line_added(f)
        print("%s: %s" % (name, "ok" if not b else "%d problems" % len(b)))
        for x in b[:15]:
            print("  " + x)
        fail += bool(b)
    sys.exit(1 if fail else 0)
