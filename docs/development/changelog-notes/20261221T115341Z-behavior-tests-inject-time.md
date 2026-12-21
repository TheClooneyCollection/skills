---
subject: "fix(behavior-tests): inject time only when a test controls it"
title: "Time injection matches engineering-standards"
---

- `behavior-tests` now injects time, randomness and IDs only when a test needs to control them, as `engineering-standards` does; other side effects are still always injected.
