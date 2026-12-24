---
name: grill-me
description: Question the user hard about a plan or design until every decision is settled, then save a short plan and a set of tickets in the repo's git-ignored .scratch/ folder. Records agreed terms in GLOSSARY.md and big decisions in .scratch/decisions/ or docs/decisions/, as the user chooses. Use when the user says "grill me" or asks you to stress-test a plan before building it.
---

# Grill me

Interview the user about their plan until the two of you agree on every decision in it, then write down the plan
and the tickets to build it. Build nothing yourself.

## 1. Set up

Working notes go in `.scratch/<topic>/` at the top of the repo the plan is about (`<topic>` is a short hyphenated
name). They are disposable and stay out of git.

1. Work out which repo the plan is about from the user's request and the current folder. If that's a weak guess, for
   example in a parent folder of several repos, ask which one. If it's not a git repo, use the folder itself.
2. Check two things: does the `.scratch/` folder exist there, and does git ignore it (`git check-ignore .scratch/`)?
   Only if both are true, go on without asking.
3. Otherwise, even if just one is missing (the ignore line can be there without the folder), ask once, covering only what's missing, then stop and wait for a yes before creating or changing
   anything:
   - the full path of the `.scratch/` folder you'll create
   - the `.scratch/` line you'll add to `.gitignore`, with a warning that this edit will show up in their next
     commit, where teammates will see it if the repo is shared. Outside a git repo, skip this part.
4. If a topic folder already covers this plan, read it. Recommend updating it, offer a new topic instead, and wait for
   the user's choice. Never change an existing plan or ticket without a yes.
5. Settle where decision records go. If `.scratch/decisions/` or `docs/decisions/` already exists, use it and don't
   ask. If both do, or neither does, ask which the user wants:
   - `.scratch/decisions/` (the default): stays on this computer, out of git
   - `docs/decisions/`: committed with the repo, so others can read them

   Ask in the same message as step 3 if you're sending one, otherwise with your first round of questions. If the reply
   doesn't say, use `.scratch/decisions/`, tell the user, and don't ask again. This question alone never holds up the
   rest of the work.

## 2. Ask

1. List the decisions the plan needs. Some depend on others: a choice can't be made until the ones it rests on are
   settled.
2. Each round, ask every question that is answerable now, and hold back those that depend on an open one.
3. Number the questions. Give each a recommended answer with a short reason, worded so that "yes" accepts it.
4. Use the answers to update your list, then ask the next round.
5. Facts are your job; decisions are theirs. If you can look something up in the code, files or docs, don't ask.
6. Push back. If an answer conflicts with an earlier one, the code or a defined term, say so and ask which is right.
   Test vague answers with concrete edge cases.
7. When no decisions are open, summarize what was decided and ask the user to confirm. Answers given before they saw
   the summary don't count as confirming it.

## 3. Record lasting things as you go

Write these two the moment they're settled, and say so each time. Never rewrite an existing entry without asking.

- **Glossary.** Committed with the repo. When a word is vague or overloaded, agree on one precise term. Add it to
  `GLOSSARY.md` at the repo root: the term in bold, then a one- or two-sentence definition, with no implementation
  details or plans. Then use it consistently, and point out when the user drifts from it.
  When you first create this file, offer to add a line to `AGENTS.md` telling every session to read `GLOSSARY.md`
  before starting and use its terms. Use `CLAUDE.md` if it's the only one there; if there's neither, offer to create
  `AGENTS.md`. Add it only on a yes, and don't ask if it's already there.
- **Decision records.** Only for a decision that is hard to undo, would puzzle a future reader, and came from a real
  trade-off. If any of the three is missing, skip it. Save it as `NNNN-short-title.md` (next number) in the folder
  chosen in step 1: the context, the decision, the options rejected and why, and the consequences.

## 4. Write the plan

Once the user confirms the summary, save `.scratch/<topic>/plan.md`. Keep it short, and clear to someone who never saw
this chat:

- **Problem:** what's wrong or missing now
- **Solution:** what the user will have when it's done
- **Decisions:** what was settled, and why
- **Testing:** how to tell it works
- **Out of scope:** what you agreed not to do

Give the user the full path, then go on to the tickets.

## 5. Split it into tickets

1. Split the work into small tickets that each fit in one agent session. Each one, including the first, delivers
   something the user can run or see, not just inner functions or one layer of a bigger change. If it all fits in one ticket, say so, suggest skipping
   ticket files, and stop there if the user agrees.
2. Show the breakdown in chat: number, title, what it delivers, and which tickets block it. Ask whether to merge,
   split or reorder any. Save nothing until the user approves.
3. Save each ticket as `.scratch/<topic>/tickets/NN-short-name.md`, numbered from 01 with blockers first:

   ```markdown
   # 02: Title

   **Status:** to do
   **Blocked by:** 01 (or "none")

   **What it delivers:** what the user will be able to do or see, clear without this chat

   **Done when:**
   - [ ] something that can be checked
   ```

4. Add this to the end of `plan.md`, listing each ticket's number, title and blockers, but not its status:

   ```markdown
   ## Tickets

   - 01: Title (blocked by: none)

   To build one: pick a ticket in `tickets/` that is `to do` and whose blockers are all `done`. Set it to
   `in progress`. Tick each item only after checking it, and set the ticket to `done` when all are ticked. Never
   renumber tickets; a new one takes the next unused number.
   ```

5. Give the user the paths, then stop. Start building only if they ask.

---
Inspired by `grill-with-docs` (with `grilling` and `domain-modeling`), `to-spec` and `to-tickets` in Matt Pocock's skills (https://github.com/mattpocock/skills), rewritten and simplified.
