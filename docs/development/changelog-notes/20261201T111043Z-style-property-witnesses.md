---
subject: "fix(engineering-standards): skip property accessors in visibility checks"
title: "Avoid visibility warnings for protocol property witnesses"
---

- Check a property's visibility through its declaration rather than its generated accessors, avoiding false single-use-internal findings for protocol witnesses.
- Keep reporting ordinary internal computed properties with no references from other files.
