---
subject: "feat(engineering-standards): order independent configuration statements"
title: "Check configuration statement order"
---

- Order independent configuration runs by left-hand or receiver key-path length, with multiline statements last; constraint closures use their constraint chains.
- Conservatively leave dependencies, overlapping writes and unknown ordering effects to review; support local reasoned suppressions.
