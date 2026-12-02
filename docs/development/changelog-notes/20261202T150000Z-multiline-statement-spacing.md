---
subject: "feat(engineering-standards): separate multiline statements"
title: "Check spacing around multiline statements"
---

- Require blank lines around multiline calls, assignments and expressions within blocks, case bodies and conditional-compilation branches, while keeping attached comments with their statements.
- Exempt block edges, control-flow blocks and declarations with bodies; ignore newlines belonging only to strings or closure bodies. Share reasoned suppressions across app and test sources.
