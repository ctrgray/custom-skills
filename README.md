# pocock-replica

My own small, reviewed copy of the agent skills I want from Matt Pocock's library, kept as standalone folders so I
can read each one, scan it, change it, and copy it alone into another repo or onto another computer.

## Credit

The skills in `skills/` that have a `PROVENANCE.md` are copied or adapted from Matt Pocock's
[skills](https://github.com/mattpocock/skills) ("Skills for Real Engineers", [aihero.dev](https://www.aihero.dev)),
MIT License, Copyright (c) 2026 Matt Pocock. All credit for the ideas and wording is his; mistakes in local edits are
mine. The license text is in [LICENSE](LICENSE) and inside every imported skill's `PROVENANCE.md`, so it travels
with each copy. If you find these useful, use and support his original.

## Why this exists

- **Own it.** Nothing here changes unless I change it. The plugin updates itself; this folder doesn't.
- **Review it.** Every file is plain text that I read before use, and `tools/scan.py` checks for what reading can
  miss: hidden characters, scripts, links, and instructions that touch permissions or credentials.
- **Port it piece by piece.** Each skill is one folder. `tools/export_skill.py` copies it, plus any skill it calls,
  into a repo or into Claude Code's and Codex's personal skill folders.

## Layout

```
skills/<name>/       one folder per skill: SKILL.md, any extra .md files, agents/openai.yaml (Codex),
                     PROVENANCE.md (where it came from), REVIEWED.txt (optional, see below)
template/            starting point for writing my own skill
tools/
  import_skill.py    copy one skill from a local copy of the upstream library, recording where it came from
  scan.py            security and consistency review of skills/
  export_skill.py    copy a skill and the skills it calls to where an agent will find it
tests/               tests for the tools (python3 -m unittest discover tests)
UPSTREAM.md          one row per imported skill: upstream path, version, date
AGENTS.md            rules for agents working in this folder (CLAUDE.md imports it)
```

The tools use only the Python standard library, so they run as-is on any computer with Python 3.9 or later.

## Workflow

**1. Import.** Copies from the installed Claude Code plugin by default (or `--from` a local `git clone` of the
upstream repo). Nothing is ever downloaded by these tools.

```sh
tools/import_skill.py grill-with-docs
```

It writes `skills/grill-with-docs/PROVENANCE.md`, adds a row to `UPSTREAM.md`, lists the skills it calls that you
haven't imported (here `grilling` and `domain-modeling`), and scans it. Import those too, or edit the calls out.
Upstream `deprecated/` skills are refused; `in-progress/` ones need `--allow-in-progress`.

**2. Read every file** in the folder. That's the real review; the scanner backs it up.

**3. Scan.**

```sh
tools/scan.py                 # every skill
tools/scan.py grilling        # one skill
```

- **HIGH** (blocks export): hidden or invisible Unicode, HTML comments (invisible when rendered), scripts or any
  non-markdown/yaml file, executable bits, symlinks, non-UTF-8 files, broken frontmatter.
- **REVIEW** (read with care): shell and network commands, mentions of agent settings, hooks or permissions,
  credential-like paths, every link (with a list of domains per skill), calls to skills you don't have, skills that
  expect `setup-matt-pocock-skills`, and every file that differs from what was imported (your own edits included).

A HIGH finding for a script, non-text file or HTML comment can be cleared after you've read the file, for that exact
version only, by adding a line to the skill's `REVIEWED.txt`:

```
<sha256 of the file>  scripts/hitl-loop.template.sh  # read 2026-12-21: prints a loop template, no network
```

(`sha256sum skills/<name>/<file>` gives the hash.) Editing the file voids the entry. Hidden Unicode and broken
frontmatter can't be cleared this way; fix the file instead.

**4. Edit if you want, then commit.** Your edits show up as "modified since import" in the scan, so you can always
see what's yours.

**5. Export.**

```sh
tools/export_skill.py grill-with-docs ~/Projects/some-repo   # into its .claude/skills and .agents/skills
tools/export_skill.py grill-with-docs claude                 # ~/.claude/skills (all projects, Claude Code)
tools/export_skill.py grill-with-docs codex                  # ~/.agents/skills (all projects, Codex)
tools/export_skill.py grill-with-docs both
```

It brings the called skills along, refuses on any HIGH finding, copies rather than links (so it works on another
computer), and won't overwrite an existing folder without `--replace`.

While the Matt Pocock plugin is still installed, an exported skill appears twice in Claude Code (for example
`grilling` and `mattpocock-skills:grilling`). Uninstall the plugin when you're happy with your copies.

**On another computer** (such as a work laptop): copy this folder (or clone it), run the tests, then export what you
need. The tools don't need the plugin there; importing new skills does need a local copy of the upstream repo.

## Writing your own skill

```sh
cp -r template skills/my-skill
```

Then set `name: my-skill` in `SKILL.md`, write the description and body, and run `tools/scan.py my-skill`. Your own
skills have no `PROVENANCE.md`; the scan marks them "local". `agents/openai.yaml` is optional and only used by Codex.

## Updating from upstream

Never automatic. Import the new version into a scratch copy and compare:

```sh
tmp=$(mktemp -d) && cp -r . "$tmp" && "$tmp"/tools/import_skill.py grilling --replace && diff -ru skills/grilling "$tmp"/skills/grilling
```

Then decide what, if anything, to take.

## Limits

The scanner looks for shapes, not meaning. It can't tell whether plain-language instructions are good advice or
subtly steer an agent somewhere you wouldn't want; reading each skill is the actual safeguard. A skill's
dependencies are found from lines like `call the Skill tool with "name"`; a call worded differently is missed, so
skim for mentions of other skills when you read.
