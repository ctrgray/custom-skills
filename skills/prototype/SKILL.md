---
name: prototype
description: Build a small throwaway prototype that answers one design question, either how some logic should behave or what a screen should look like. Use when the user wants to try an idea out before building it for real, or asks for a prototype, demo or mock-up.
---

# Prototype

A prototype is disposable code whose only job is to answer one question. Decide what the question is before
writing anything, because it determines what you build.

## 1. Name the question

Write the question in one sentence and always show it to the user, even if it seems obvious, for example "Does a refund after a partial shipment
leave the order in a sensible state?" If the request is unclear, ask. Then decide which kind it is:

- **Logic:** how something behaves as events happen (rules, states, calculations, data shape).
- **Looks:** what a page, report or figure should look like.

## 2. Agree where it goes

Recommend a folder, then wait for the user to confirm it or name another one. Create and change nothing before that.
Look at the top of the repo the prototype is for (or in the current folder, if it's not in a
repo), and recommend the first of these that fits:

1. **`.scratch/` exists:** `.scratch/<topic>/`, where `<topic>` is a short hyphenated name. If a topic folder there
   already covers this idea, use that one, so the prototype sits beside its plan.
2. **Only `scratch/` exists:** `scratch/<topic>/`.
3. **Neither exists:** offer to create `.scratch/<topic>/`.

If you recommend `.scratch/` in a git repo, check whether git ignores it (`git check-ignore .scratch/`).

Your first message always has these parts, however simple the request:

- **Question:** the one-sentence question from step 1
- **Folder:** the full path you recommend, and whether it's new
- **`.gitignore`:** only if you recommend `.scratch/` in a git repo that doesn't ignore it yet. Ask to add a `.scratch/`
  line, and warn that the edit will show up in their next commit, where teammates will see it if the repo is shared.

## 3a. Logic: something you can click or step through

- Put the logic in one small, pure piece: functions that take the current state and an action and return the new
  state, with no screen or file code inside. This part can later move into the real code.
- Wrap it in the simplest thing to run: a single HTML file that opens with a double-click, or a single script
  (for example `python prototype_refunds.py`) in the project's language.
- Use the project's own words for every button and label, not variable names.
- After every action, show the whole relevant state, and point out what changed.
- Include a few ready-made scenarios that reset and replay: the normal case, an awkward edge case, and one that
  should be impossible. Also allow free play, one action at a time in any order.

## 3b. Looks: a few genuinely different versions

- Make 3 versions (never more than 5) that differ in layout and what they emphasize, not just colors.
- Versions shown inside the existing page or report, with the real data, are easier to judge. If that fits better
  than the agreed folder, say so in step 2 and let the user choose. Add
  an easy way to switch between them (a URL setting such as `?variant=B`, a small switcher bar, or one output file
  per version).
- Use the project's existing styling and components.

## Rules for both

- **Obviously throwaway.** Put it in the folder the user agreed to, with `prototype` in the file or folder name.
- **One command to run.** Tell the user exactly how to open or run it.
- **Nothing permanent.** Keep data in memory. If the question really needs storage, use a scratch file clearly
  named as a prototype, never a real database.
- **No polish.** No tests, no error handling beyond what keeps it running, no generalizing for later.

## When it has answered the question

1. Ask the user what they concluded, and write the question and answer down in a short note beside the prototype. If the
   topic has a `plan.md`, offer to add it there instead, and change the plan only on a yes.
2. Move only what was decided into the real code.
3. Ask whether to delete the prototype, leave it where it is, or commit it to a separate branch for reference. If git
   ignores its folder, leaving it is harmless, but it exists only on this computer. If git doesn't, don't let it reach
   the main branch.

---
Inspired by `prototype` in Matt Pocock's skills (https://github.com/mattpocock/skills), rewritten and simplified.
