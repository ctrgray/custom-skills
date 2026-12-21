---
name: grill-me
description: Question the user hard about a plan or design until every decision is settled, recording agreed terms in GLOSSARY.md and big decisions in docs/decisions/. Use when the user says "grill me" or asks you to stress-test a plan before building it.
---

# Grill me

Interview the user about their plan until the two of you agree on every decision in it. Build nothing until they
say the plan is settled.

## Asking

1. Start by listing the decisions the plan needs. Some depend on others: a choice can't be made until the ones it
   rests on are settled.
2. Each round, ask every question that is answerable now, meaning its prerequisites are already settled. Hold
   back questions that depend on an answer you don't have yet.
3. Number the questions. For each one, give your recommended answer and a short reason, and word the question
   so that "yes" means accepting your recommendation.
4. After the user answers, update your list: answers settle some decisions, open new ones, and sometimes make
   others irrelevant. Then ask the next round.
5. Facts are your job; decisions are theirs. If a question turns on something you can look up (in the code, the
   files or the docs), look it up instead of asking.
6. Push back. If an answer conflicts with an earlier one, with the code, or with a term already defined, say so
   plainly and ask which is right. Use concrete edge cases to test vague answers.
7. Stop when no open decisions remain. Summarize what was decided and ask the user to confirm before doing
   anything else.

## Recording as you go

Write things down the moment they're settled, not at the end. Tell the user each time you add or change a file.

- **Glossary.** When the user uses a vague or overloaded word, propose one precise term and agree on its meaning.
  Add it to `GLOSSARY.md` at the repo root (create the file the first time): the term in bold, then a one- or
  two-sentence definition in the project's own language. Definitions only, with no implementation details or
  plans. Once a term is in the glossary, use it consistently and point out when the user drifts from it.
- **Decision records.** Write one only if a decision is hard to undo, would puzzle a future reader, and came from a
  real trade-off between options. If any of the three is missing, skip it. Save it as
  `docs/decisions/NNNN-short-title.md` (next number in sequence), with four short parts: the context, the
  decision, the options rejected and why, and the consequences.

Never rewrite existing glossary entries or decision records silently. Ask first, then update them.

---
Inspired by `grill-with-docs` (with `grilling` and `domain-modeling`) in Matt Pocock's skills (https://github.com/mattpocock/skills), rewritten and simplified.
