#!/usr/bin/env python3
"""Exit 1 if the mix filler could help or hurt a rule, is the wrong size, or repeats lines. Reuses v3's checker
with the rules-block length set per variant. Usage: check_neutral.py [FILE...]  (default: variants/*)."""
import glob, importlib.util, os, sys

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("v3_check_neutral", os.path.join(here, "..", "check_neutral.py"))
v3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v3)
spec = importlib.util.spec_from_file_location("mix_make_variants", os.path.join(here, "make_variants.py"))
mv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mv)

if __name__ == "__main__":
    fail = 0
    for f in sys.argv[1:] or sorted(glob.glob(here + "/variants/*.md")):
        name = os.path.splitext(os.path.basename(f))[0]
        v3.BLOCK = 2 + len(mv.BLOCKS[name])  # heading, blank, rules
        b = v3.problems(f)
        print("%s: %s" % (name, "ok" if not b else "%d problems" % len(b)))
        for x in b[:15]:
            print("  " + x)
        fail += bool(b)
    sys.exit(1 if fail else 0)
