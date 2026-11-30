#!/usr/bin/env python3
"""Deterministic v4 variants: mixB's 8-rule block mid-file in 150 filler lines (v2 generator) for seeds 7, 11, 23, each with
4 conditions that differ from base by one line appended to the rules block. Writes variants/seed{S}_{COND}.md."""
import importlib.util, os

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mix_make_variants", os.path.join(here, "..", "v3", "mix", "make_variants.py"))
mv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mv)
v3 = mv.v3
SEEDS = [7, 11, 23]
ADDED = {"base": None, "noted": '- Start every reply with "Noted."', "exclaim": "- Never use exclamation marks.", "null": ""}  # null: a blank line

if __name__ == "__main__":
    os.makedirs(os.path.join(here, "variants"), exist_ok=True)
    for s in SEEDS:
        for cond, line in ADDED.items():
            block = mv.V2 + ([] if line is None else [line])
            open(os.path.join(here, "variants", "seed%d_%s.md" % (s, cond)), "w").write(v3.mid(v3.filler(150, s), ["## Project rules", ""] + block))
