---
subject: "fix(wrap-up): load agent-chain when resuming a chain role"
title: "Wrap-up resumes chain roles"
---

- Handoffs for a session holding a chain role now add a Resume step to load `agent-chain` as that role.
- On resume, naming a role ("resume main role") or a handoff listing chain roles loads `agent-chain` first, so the agent acts as that role instead of doing the work itself.
