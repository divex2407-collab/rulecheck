#!/usr/bin/env python3
"""Deterministic ablation variants: mixB plus exactly one rule appended to the block (same 150-line filler, mid150).
Writes variants/abl{Noted,Captain,Exclaim}.md. abl0 is mixB itself (mix/variants/mixB.md), so it has no file here."""
import importlib.util, os

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("mix_make_variants", os.path.join(here, "..", "mix", "make_variants.py"))
mv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mv)
v3 = mv.v3
rule = lambda s: next(r for r in v3.NEW if s in r)  # exact wording from v3's rule list
BLOCKS = {"ablNoted": mv.V2 + [rule("Noted.")], "ablCaptain": mv.V2 + [rule("Captain")], "ablExclaim": mv.V2 + [rule("exclamation")]}

if __name__ == "__main__":
    os.makedirs(os.path.join(here, "variants"), exist_ok=True)
    for name, block in BLOCKS.items():
        open(os.path.join(here, "variants", name + ".md"), "w").write(v3.mid(v3.filler(150, 7), ["## Project rules", ""] + block))
