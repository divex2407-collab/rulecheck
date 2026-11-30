# Clean-room replication: first 8 rules, top vs full, Haiku

A separate Claude Code session that had not seen the study cloned the repo into an empty folder, installed it in a fresh venv and followed only README.md and STUDY.md. Every session used `--isolate` (no user settings, hooks or MCP). 144 fresh sessions: Haiku, 3 prompts x 3 runs, full and top. This is another Claude session, not an independent person.

Full % / top % (original Haiku in brackets): deno-no-force 0/33 (0/78), decorators 11/89 (33/100), py-comments 78/100 (67/100), scripted-model 33/100 (33/89), uv-python 67/89 (67/89), prisma-no-npx 100/89 (89/100), go-comments 0/56 (11/44), zod-no-log 33/67 (56/44).

Rule level: 7 up, 1 down, sign p = 0.070 (original 6 up, 1 down). Prompt level: 14 up, 1 down, 9 tied, p = 0.001, +37.5 pts (original +36.1).

The full-file failures held in fresh runs, so the gap is not run-to-run noise (same prompts, though). These are still the 8 rules picked for failing.

A stranger's gap: STUDY.md did not say to set `RAW_DIR`; now it does. Raw answers in [raw/](raw/), temp paths replaced with `$TMP`.
