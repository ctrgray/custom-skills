# pocock-replica

Instructions for Claude Code and Codex. `CLAUDE.md` only imports this file. Read README.md for what this folder is.

## Rules

- **No network.** Never fetch anything from the internet into `skills/`. New skills come in only through
  `tools/import_skill.py` from a local copy of the upstream library, so `PROVENANCE.md` and `UPSTREAM.md` are kept.
- **Scan after every change.** Run `tools/scan.py` and `python3 -m unittest discover tests` after changing a skill
  or a tool. Never weaken the HIGH checks in `tools/scan.py`.
- **REVIEWED.txt is the user's call.** Add an entry only after the user has read that file and agreed. Never add one
  for hidden Unicode.
- **Keep the credit.** Don't remove or reword the credit in README.md, `LICENSE`, or any `PROVENANCE.md`.
- **Don't publish.** Don't add a git remote, push, or create a GitHub repo unless the user asks.
- **Exports are the user's call.** Run `tools/export_skill.py` only when the user asks, since it writes outside this
  folder (into other repos or `~/.claude/skills` / `~/.agents/skills`).
