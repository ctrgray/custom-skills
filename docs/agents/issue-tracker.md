# Issue tracker: local Markdown

Specs and tickets live in `.scratch/<topic>/`, which git ignores. Don't create GitHub issues for this repo.

- **Spec:** `.scratch/<topic>/spec.md`
- **Tickets:** `.scratch/<topic>/issues/<NN>-<slug>.md`, one file each, numbered from `01`, blockers first
- **Near the top of each ticket:** `Status:` (see `triage-labels.md`) and `Blocked by:` (ticket numbers, or "None")
- **Comments:** added at the bottom under `## Comments`

To publish, create the file, and its folder if needed. To fetch, read the path or ticket number the user gives. If a
number matches tickets in more than one topic, ask which one.

`grill-me` writes `plan.md` and a `tickets/` folder in the same topic folder, with its own statuses (`to do`,
`in progress`, `done`). Read those too when they exist, and don't convert them to this layout unless asked.
