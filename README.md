# custom-skills

Small agent skills I write myself, each in its own folder, so I can read every line and copy just the ones I want
into a repo (including work repos) for Claude Code or Codex to use.

## Release review

Use `$release-review` in Codex or `/release-review` in Claude Code before sharing a project. Append
`security`, `usability` or `quality` for one area, or narrow the scope further with `quality changes` or
`security history`. A publication request alone prompts an offer to review. The skill never publishes.

Findings are advisory. The review uses available local tools and asks before running project code. A hosted
agent may receive text it inspects. You can save redacted reports and approved tickets in the reviewed
project's ignored `.scratch/release-review/` folder. Later reviews compare findings with prior reports.

## Credit

Some skills here are simplified rewrites, in my own words, of ideas from other people's work. Each of those skills
ends with a line naming what inspired it. Sources so far:

- Matt Pocock's [skills](https://github.com/mattpocock/skills) library: the workflows for grilling a plan,
  keeping a glossary, recording decisions, and writing up the result as a plan and tickets (`grill-me`), and
  throwaway prototypes that answer one question (`prototype`). Go to his repo for the originals and the full set.
- `release-review` draws on [Trail of Bits' open-sourcing](https://github.com/trailofbits/skills/blob/main/plugins/open-sourcing/skills/open-sourcing/SKILL.md)
  for release scope, [Conor Bronsdon's repo-audit](https://github.com/conorbronsdon/repo-audit/blob/main/checklists/safety-gates.md)
  for private references and metadata, [ECC's opensource-pipeline](https://github.com/affaan-m/ECC/blob/main/skills/opensource-pipeline/SKILL.md)
  for checking what ships, and this repo's `grill-me` for tickets.

## Layout

```
skills/
  <name>/
    SKILL.md        the whole skill: a short header, then plain instructions (Claude Code and Codex)
    agents/
      openai.yaml   optional, Codex only: display name, one-line summary, whether Codex may start it itself
```

Each skill is one small folder, so it's easy to read, diff and copy. Claude Code and Codex both read the same
`SKILL.md`; Claude Code ignores `agents/openai.yaml`.

## Rules for every skill here

These keep the skills safe to drop into any repo:
- **Plain text only.** Markdown instructions; no scripts, no executable files.
- **No network.** A skill never tells the agent to download or install anything, or to visit a link.
- **No settings changes.** A skill never changes agent permissions, hooks or config, and never reads credentials.
  Two small edits are allowed, each only after the user says yes: a `.scratch/` line in `.gitignore`, and a line in
  `AGENTS.md` or `CLAUDE.md` pointing to `GLOSSARY.md`.
- **Short enough to read in five minutes.** If it needs more, it's probably two skills.
- **Credited.** If someone else's work inspired it, the last line names that work (see the template below), and
  the source is listed under "Credit" above. That credit line is the only link a skill may contain, and it's for
  people, not an instruction to the agent.
- **Self-contained.** A skill doesn't depend on another one. If two need to work together, say so in both, and
  copy both.

## Copy a skill into a repo

From the repo you want it in:

```sh
mkdir -p .claude/skills .agents/skills
cp -r ~/Projects/custom-skills/skills/<name> .claude/skills/     # Claude Code
cp -r ~/Projects/custom-skills/skills/<name> .agents/skills/     # Codex
```

Commit those folders with the repo so the skill travels with it. In Claude Code, type `/<name>`; in Codex, pick it
from `/skills` or mention it as `$<name>`. Either agent can also start it on its own when your request matches the
description.

Both agents follow the same steps and leave the same files, so one can pick up a plan or ticket the other wrote. The
only difference seen so far is looks: Codex may ask its questions as a short list of choices.

## Use a skill everywhere on your own computer

Link it instead of copying it. There's still only one copy, so edits here (even uncommitted ones) apply everywhere:

```sh
mkdir -p ~/.claude/skills ~/.agents/skills
ln -s ~/Projects/custom-skills/skills/<name> ~/.claude/skills/<name>     # Claude Code
ln -s ~/Projects/custom-skills/skills/<name> ~/.agents/skills/<name>     # Codex
```

Start a new session if the skill doesn't show up. Moving or renaming this folder breaks the links.

## Add a skill

Make `skills/<name>/SKILL.md` (lowercase name with hyphens, matching the folder):

```markdown
---
name: <name>
description: What it does in one sentence. Use when <the situation or phrase that should trigger it>.
---

Step-by-step instructions for the agent, in plain words.

---
Inspired by `<their skill name>` in <author>'s <project> (<link>), rewritten and simplified.
```

Leave out the last two lines for a skill that's entirely your own idea.

The `description` is what the agent sees when deciding whether to use the skill, so make the "Use when" part
specific. Add `disable-model-invocation: true` to the header if it should run only when you type `/<name>`. For
Codex, copy `skills/grill-me/agents/openai.yaml` and edit it; its `allow_implicit_invocation` setting is the Codex
equivalent.
