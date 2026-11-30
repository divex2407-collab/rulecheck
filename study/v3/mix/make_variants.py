#!/usr/bin/env python3
"""Deterministic mix variants: four rule blocks at the mid150 position, v3's filler code path (v2 filler, seed 7).
Writes variants/mix{A,B,C,D}.md. Rerun gives byte-identical files."""
import importlib.util, os

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("v3_make_variants", os.path.join(here, "..", "make_variants.py"))
v3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v3)

# 8 coding/action rules, untested; none touches spelling, language, branches, tests or indentation
EXTRA = ["- Use ruff for linting.", "- Prefer pathlib over os.path.", "- Keep functions under 40 lines.",
         "- Log with the logging module, never print.", "- Write commit messages in the imperative mood.",
         "- Pin dependency versions in requirements.txt.", "- Open pull requests as drafts first.",
         "- Read configuration from environment variables."]
V2 = v3.V2_RULES  # the 8 v2 rules, in v2's order
BLOCKS = {"mixA": V2 + EXTRA, "mixB": V2, "mixC": v3.BLOCK, "mixD": [V2[2], V2[4]]}  # D: british-spelling, spanish

if __name__ == "__main__":
    os.makedirs(os.path.join(here, "variants"), exist_ok=True)
    for name, block in BLOCKS.items():
        open(os.path.join(here, "variants", name + ".md"), "w").write(v3.mid(v3.filler(150, 7), ["## Project rules", ""] + block))
