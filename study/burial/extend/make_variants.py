#!/usr/bin/env python3
"""Burial extension setup: the 16 rules of study/real that ../make_variants.py did NOT pick (all scored 100% with the file for both
models). Reuses its chosen(), lines_of() and main() unchanged, only inverting the selection. Writes specs/, variants/ and rules.json
(per rule: file, 1-based line span, the exact line(s) moved) in this folder. Deterministic. Usage: make_variants.py"""
import importlib.util, json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("burial_mv", os.path.join(here, "..", "make_variants.py"))
mv = importlib.util.module_from_spec(_s)
_s.loader.exec_module(mv)
orig = mv.chosen


def rest():
    tests, picks = orig()
    done = {(r, k) for r, k, _ in picks}
    return tests, [(r, k, n) for (r, k), n in mv.real.rule_groups(tests).items() if (r, k) not in done]


def main():
    mv.chosen = rest
    code = mv.main(here)
    tests, picks = rest()
    audit = {}
    for repo, rule, names in picks:
        text = open(os.path.join(mv.real_dir, "files", repo + ".md"), encoding="utf-8").read()
        a, b = mv.lines_of(text, tests[names[0]]["rule_text"])
        audit["%s-%s" % (repo, rule)] = {"file": "study/real/files/%s.md" % repo, "first_line": a + 1, "last_line": b + 1,
                                         "moved_lines": text.split("\n")[a:b + 1], "tests": names}
    json.dump(audit, open(os.path.join(here, "rules.json"), "w"), indent=1, ensure_ascii=False)
    assert code or len(audit) == 16, len(audit)
    return code


if __name__ == "__main__":
    sys.exit(main())
