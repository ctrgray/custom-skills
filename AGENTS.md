# custom-skills

Instructions for Claude Code and Codex. `CLAUDE.md` only imports this file. Read README.md for what this folder is.

## Rules

- Read `GLOSSARY.md` before starting and use its terms.
- Skills here are the user's own. When one is based on someone else's work (so far, Matt Pocock's skills library),
  write it fresh in plain words; never copy text from the source, including the installed `mattpocock-skills` plugin.
- Every skill must follow the "Rules for every skill here" in README.md: plain text, no network, no settings
  changes, short, credited, self-contained.
- A skill based on someone else's work ends with the credit line from the README template, naming the specific
  source skill or skills, and that source is listed in README.md's "Credit" section.
- One folder per skill, `skills/<name>/SKILL.md`, with `name` in the header matching the folder. `agents/openai.yaml`
  (Codex display settings) is optional.
- Don't push or change the GitHub repo's visibility unless the user asks.

## Agent skills

### Issue tracker

Specs and tickets are local Markdown files under `.scratch/`, ignored by git. See `docs/agents/issue-tracker.md`.

### Triage labels

The five default labels, written as a `Status:` line. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: one `GLOSSARY.md` and one `docs/decisions/`. See `docs/agents/domain.md`.
