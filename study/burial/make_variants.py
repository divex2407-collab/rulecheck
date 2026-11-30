#!/usr/bin/env python3
"""Burial study setup. Picks every rule that scored < 100% with its file for haiku OR sonnet in ../real/raw, then writes per rule:
specs/<repo>-<rule>.json (its 3 tests, copied unchanged), variants/<repo>-<rule>_alone.md (only the line(s) holding rule_text) and
variants/<repo>-<rule>_top.md (the real file with those line(s) removed from their spot and put at the very top, then a blank line).
'full' is the real file itself. Deterministic. Exit 1 if a rule_text is not found verbatim exactly once, or 'top' differs from the file by more than the move.
Usage: make_variants.py [--out DIR]   (default: this folder)"""
import json, os, sys

here = os.path.dirname(os.path.abspath(__file__))
real_dir = os.path.join(here, "..", "real")
sys.path.insert(0, os.path.join(here, "..", ".."))
import importlib.util  # noqa: E402
_s = importlib.util.spec_from_file_location("real_report", os.path.join(real_dir, "report.py"))  # not "import report": that name is our own sibling
real = importlib.util.module_from_spec(_s)
_s.loader.exec_module(real)  # specs, load, pool, rule_groups


def lines_of(text, rule_text):
    """(first, last) line indexes (0-based, inclusive) of the whole line(s) holding rule_text, or None unless it occurs exactly once."""
    if text.count(rule_text) != 1:
        return None
    i = text.index(rule_text)
    return text.count("\n", 0, i), text.count("\n", 0, i + len(rule_text))


def chosen():
    """[(repo, rule, [test names])] with pass rate < 100% with the file for haiku or sonnet, in spec order."""
    tests, _ = real.specs()
    data = real.load(os.path.join(real_dir, "raw"))
    assert set(data) >= {"haiku", "sonnet"}, "study/real/raw lacks haiku or sonnet data"
    out = []
    for (repo, rule), names in real.rule_groups(tests).items():
        if any(real.pool(data[m]["file"], names)[0] < real.pool(data[m]["file"], names)[1] for m in ("haiku", "sonnet")):
            out.append((repo, rule, names))
    return tests, out


def main(out):
    tests, picks = chosen()
    os.makedirs(os.path.join(out, "specs"), exist_ok=True)
    os.makedirs(os.path.join(out, "variants"), exist_ok=True)
    bad, ntests = [], 0
    print("chosen rules (pass rate < 100%% with the file for haiku or sonnet in study/real): %d rules" % len(picks))
    for repo, rule, names in picks:
        key = "%s-%s" % (repo, rule)
        path = os.path.join(real_dir, "files", repo + ".md")
        text = open(path, encoding="utf-8").read()
        rt = tests[names[0]]["rule_text"]
        assert all(tests[n]["rule_text"] == rt for n in names)
        span = lines_of(text, rt)
        if not span:
            bad.append("%s: rule_text not found exactly once" % key)
            continue
        a, b = span
        lines = text.split("\n")
        moved, rest = lines[a:b + 1], lines[:a] + lines[b + 1:]
        top = "\n".join(moved + [""] + rest)
        # diff check: top minus its first len(moved)+1 lines is the file minus the moved lines; nothing else changed
        tl = top.split("\n")
        if tl[:len(moved)] != lines[a:b + 1] or tl[len(moved)] != "" or tl[len(moved) + 1:] != rest or "\n".join(lines[:a] + moved + lines[b + 1:]) != text:
            bad.append("%s: top differs from full by more than the moved lines" % key)
            continue
        open(os.path.join(out, "variants", key + "_alone.md"), "w", encoding="utf-8").write("\n".join(moved) + "\n")
        open(os.path.join(out, "variants", key + "_top.md"), "w", encoding="utf-8").write(top)
        json.dump({"tests": [tests[n] for n in names]}, open(os.path.join(out, "specs", key + ".json"), "w"), indent=1)
        ntests += len(names)
        print("  %-28s %-6s lines in file %3d, rule at line %3d (%d%% down), moved %d line(s)" % (key, "", len(lines), a + 1, round(100 * a / len(lines)), len(moved)))
    for f in sorted({r for r, _, _ in picks}):
        print("file %-14s %4d lines" % (f, len(open(os.path.join(real_dir, "files", f + ".md"), encoding="utf-8").read().split("\n"))))
    if bad:
        print("\n".join("ERROR " + x for x in bad), file=sys.stderr)
        return 1
    print("%d tests; planned sessions: %d per model (%d tests x 3 conditions x 3 runs), %d for both models" % (ntests, ntests * 9, ntests, ntests * 18))
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(main(a[a.index("--out") + 1] if "--out" in a else here))
