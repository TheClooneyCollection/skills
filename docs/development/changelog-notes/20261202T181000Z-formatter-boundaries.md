---
subject: "fix(engineering-standards): preserve formatter argument and line boundaries"
title: "Preserve formatter argument and line boundaries"
---

- Exempt trailing calls throughout argument closures in lint and formatting.
- Keep a separator when moving an EOF statement without a newline; refuse lone-CR files rather than misplace edits.
