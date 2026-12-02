---
subject: "fix(engineering-standards): keep statement ordering lint-only"
title: "Keep statement ordering lint-only"
---

- Remove statement reordering and its EOF handling from the formatter: setters, observers and aliases can make reordering change behavior.
- Keep ordering diagnostics for manual review and reasoned suppressions; retain spacing and trailing-closure fixes.
