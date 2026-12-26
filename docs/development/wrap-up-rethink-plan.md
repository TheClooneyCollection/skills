# Wrap-up rethink plan (M1)

Plan for making `wrap-up` fast: the agent writes `HANDOFF.md` itself and gives a four-line summary, with no choices to pick. The only question left is whether to save lessons, asked after the handoff is written and only when a lesson passes a strict filter. Decisions are in [docs/decisions/2026-12-26-wrap-up-writes-handoff-without-asking.md](../decisions/2026-12-26-wrap-up-writes-handoff-without-asking.md). Not implemented yet.

## Why

Today the skill opens with "Change nothing until the user picks": numbered save, continue or drop choices, a proposed home and wording for every lesson, and a skip list. Each wrap-up costs the user a read and a reply before they can clear. The user wants wrap up, clear and resume to be quick.

## New flow

### Wrap up

1. **Collect, without asking:** what was done, the task in progress, older unfinished work, live state (background jobs, agents, worktrees, uncommitted or unpushed changes), and the chain role if any.
2. **Write `HANDOFF.md` straight away.** Keep the local-only rules as they are (untracked, `/HANDOFF.md` in the local Git exclude file, never committed, report if tracked). Rewrite this session's own section whole; preserve other chains' sections and the user's content.
3. **Leave live state alone.** Record it; do not commit, push, stop jobs or close agents.
4. **Filter lessons strictly.** Keep a lesson only when the agent could not have corrected it on its own and it would likely go wrong again without a note. Drop anything the agent got right or caught and fixed itself, and anything already in repo docs, AGENTS.md, skills or memory. Most sessions should end with none.
5. **Give the four-line summary** (below).
6. **Ask about lessons only if any survive the filter:** one question after the summary, numbered, each with its proposed home and wording. Write nothing to AGENTS.md, docs, skills or memory without a yes. The surviving lessons are also in the handoff, so the user can clear without answering and decide later.

### Handoff sections

One section per session, headed by role or agent name when in a chain:

- **Goal:** one or two lines.
- **In progress:** the task being worked on at wrap-up and its next step.
- **Pending:** older unfinished work. Listed only; never resumed without the user asking.
- **Live state:** branches, worktree paths, jobs, agents, uncommitted or unpushed changes.
- **Lessons to confirm:** lessons that passed the filter and are not yet saved, each with home and wording. Omitted when empty.
- **Resume steps:** commands the next session runs first; for a chain role, always "Load `agent-chain`; you are `<role>` (`<name>`)".

### Summary shape

Four fixed lines, one sentence each:

1. Done: what this session finished.
2. Next: the in-progress task and its next step.
3. Attention: only what the user must know before clearing, such as a background job that dies with the session. Omit the line when there is nothing.
4. Handoff written, safe to clear.

### Resume

1. Read `HANDOFF.md` and run its Resume steps (load `agent-chain` first when a role is named or listed, as today).
2. Report in a few lines: the next step for the in-progress task, pending items, and any lessons still waiting for a yes or no.
3. Stop and wait for the user to say what to do. Start nothing on its own.

### Clearing entries

Unchanged in spirit: an entry leaves the file when completed, dropped by the user, or saved to its approved home. Delete the file when every entry is resolved.

## What changes in the files

- `skills/wrap-up/SKILL.md`: rewrite the body to the flow above; drop "Change nothing until the user picks", the numbered choices and the skip list. Update the description: it writes the handoff and summarises, instead of reporting what is worth saving. Use the `agent-docs` skill.
- `skills/wrap-up/README.md`: bring "What you get" in step. The Why line needs the user's own words for the new problem (wrap-up was slow because it asked before writing); ask the user, do not infer.
- Root `README.md`: the `wrap-up` table row and the Why line.
- `.claude-plugin/marketplace.json` and `.codex-plugin/plugin.json`: no change expected (no skill added or renamed).
- Changelog note under `docs/development/changelog-notes/` and a refreshed `CHANGELOG.md`.
- `docs/product/ideas.md`: move the 2026-12-26 entry from `planned` to `done`.

## Commit type

`feat(wrap-up)!`: the skill stops waiting for a pick and writes a file on its own, which breaks what a user of the old flow expects. If the user prefers not to bump MAJOR for this, use `feat(wrap-up)`. Ask when landing.

## Checks

`python3 tools/check_skills.py`, `python3 tools/build_changelog.py --check`, `claude plugin validate .`. Then a dry run in a scratch repo: wrap up with no surviving lessons (expect no question), wrap up with one (expect one question after the summary), clear, resume (expect a report, then a stop).

## Open points for the implementer

- The Why line wording, from the user.
- MAJOR or MINOR bump, from the user.
