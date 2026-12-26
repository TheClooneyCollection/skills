# Wrap-up writes the handoff without asking

Decided 2026-12-26. Scope: wrap-up. Status: active.

**Decision:**

- On wrap-up the agent writes `HANDOFF.md` itself and gives a fixed four-line summary: done, next, attention (omitted when empty), handoff written and safe to clear. No save, continue or drop choices.
- Lessons are the one thing it may ask about, as a question after the summary. Before asking, it must think each lesson through and keep only what it could not have corrected on its own. Lessons it got right or fixed itself are not saved and not asked about. Nothing goes to AGENTS.md, docs, skills or memory without the user's yes.
- On resume the agent reads the handoff, runs its Resume steps, reports, then waits for the user. It starts no work on its own.

**Why:** The old flow made the user read numbered choices and reply before every clear, which slowed the wrap up, clear, resume loop. The user wants that loop fast, still wants a say over what becomes a lasting rule, and has seen agents save lessons they had already corrected themselves.

**How to apply:** When changing `skills/wrap-up`, add no question before the handoff is written, keep the lesson filter strict, and keep resume stopping after its report. Live state is recorded, not acted on. Plan: [wrap-up-rethink-plan.md](../development/wrap-up-rethink-plan.md).
