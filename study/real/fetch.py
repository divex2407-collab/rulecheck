#!/usr/bin/env python3
"""Download the 6 public agent-instruction files at their pinned commits and check sha256.
Writes files/<name>.md (what each test run copies in as CLAUDE.md). Exit 0 only if every hash matches.
Usage: fetch.py [--force]   (skips files that already exist with the right hash)"""
import hashlib, os, sys, urllib.request

here = os.path.dirname(os.path.abspath(__file__))
# name, repo, path in repo, commit, license, stars (GitHub, 2026-11-30), sha256 of the file at that commit
FILES = [
    ("zod", "colinhacks/zod", "AGENTS.md", "d40c329910436e528d3c26cb1b9179e05abebf05", "MIT", 44526,
     "cecbb81057e3ab2ec9062c529af489c2de12743786308979105fdd2a5b4ba765"),
    ("prisma", "prisma/prisma", "AGENTS.md", "7703944428dcfc3de8137aaa973a54b466f024bf", "Apache-2.0", 47813,
     "3de7105c4599e66519a4b985c8aa3c864e9efc6d4be721c1bafc2a7214b2e35e"),
    ("pydantic-ai", "pydantic/pydantic-ai", "AGENTS.md", "94636ba02afe2fc648b4eaa985732386d42ce897", "MIT", 21470,
     "332988d9bc7c7736662baff7bfeac48e2f8c0815264b82d45c876c4f3a3d7e17"),
    ("openai-agents", "openai/openai-agents-python", "AGENTS.md", "cfc8872dce04bcd66a50aaf7c91731591d93c94d", "MIT", 30949,
     "04c67f35d86eb2312f3e18435fb9a5e115e85d7837c10b7c39f57002a8d72b64"),
    ("deno", "denoland/deno", "CLAUDE.md", "15e499e04b45014f510f71b164ebbdacf6063f45", "MIT", 109054,
     "69015aad5ec6666900043d15d0d5a82bd961327821bd891659c14d6b0113f22f"),
    ("prometheus", "prometheus/prometheus", "AGENTS.md", "abe91c0c81c627d45b3dba0b0ac70124561fb99a", "Apache-2.0", 68051,
     "4a7df07e3805fd0dba4a9ce67cd92f45bdff4a69a2d1cce45d5872338ed1c7be"),
]


def sha256(b):
    return hashlib.sha256(b).hexdigest()


def main():
    force = "--force" in sys.argv
    os.makedirs(os.path.join(here, "files"), exist_ok=True)
    bad = 0
    for name, repo, path, commit, lic, stars, want in FILES:
        out = os.path.join(here, "files", name + ".md")
        if not force and os.path.exists(out) and sha256(open(out, "rb").read()) == want:
            print("sha256 OK  %-14s (cached)  %s" % (name, want[:12]))
            continue
        url = "https://raw.githubusercontent.com/%s/%s/%s" % (repo, commit, path)
        try:
            data = urllib.request.urlopen(url, timeout=60).read()
        except OSError as e:
            print("FAIL %-14s %s: %s" % (name, url, e))
            bad += 1
            continue
        got = sha256(data)
        if got != want:
            print("FAIL %-14s sha256 %s != %s" % (name, got[:12], want[:12]))
            bad += 1
            continue
        with open(out, "wb") as fh:
            fh.write(data)
        print("sha256 OK  %-14s %s  %s %s" % (name, got[:12], lic, url))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
