# pocock-replica

Small agent skills I write myself, each in its own folder, so I can read every line and copy just the ones I want
into a repo (including work repos) for Claude Code or Codex to use.

## Credit

The ideas come from Matt Pocock's [skills](https://github.com/mattpocock/skills) library. I liked the workflows
(grilling a plan, keeping a glossary, handing off between sessions and so on) and rewrote simplified versions
here in my own words. Go to his repo for the originals and the full set.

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
- **Short enough to read in a minute.** If it needs more, it's probably two skills.
- **Credited.** The last line names the Matt Pocock skill that inspired it (see the template below). That
  credit line is the only link a skill may contain, and it's for people, not an instruction to the agent.
- **Self-contained.** A skill doesn't depend on another one. If two need to work together, say so in both, and
  copy both.

## Copy a skill into a repo

From the repo you want it in:

```sh
mkdir -p .claude/skills .agents/skills
cp -r ~/Projects/pocock-replica/skills/<name> .claude/skills/     # Claude Code
cp -r ~/Projects/pocock-replica/skills/<name> .agents/skills/     # Codex
```

Commit those folders with the repo so the skill travels with it. In Claude Code, type `/<name>`; in Codex, pick it
from `/skills` or mention it as `$<name>`. Either agent can also start it on its own when your request matches the
description. To have a skill in every project on this computer,
copy it to `~/.claude/skills/` and `~/.agents/skills/` instead.

## Add a skill

Make `skills/<name>/SKILL.md` (lowercase name with hyphens, matching the folder):

```markdown
---
name: <name>
description: What it does in one sentence. Use when <the situation or phrase that should trigger it>.
---

Step-by-step instructions for the agent, in plain words.

---
Inspired by `<his skill name>` in Matt Pocock's skills (https://github.com/mattpocock/skills), rewritten and simplified.
```

The `description` is what the agent sees when deciding whether to use the skill, so make the "Use when" part
specific. Add `disable-model-invocation: true` to the header if it should run only when you type `/<name>`. For
Codex, copy `skills/grill-me/agents/openai.yaml` and edit it; its `allow_implicit_invocation` setting is the Codex
equivalent.
