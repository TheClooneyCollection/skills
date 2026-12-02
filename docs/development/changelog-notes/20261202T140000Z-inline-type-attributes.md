---
subject: "fix(engineering-standards): retain fields after inline type attributes"
title: "Recognize stored properties after attributed types"
---

- Preserve the first stored property after inline type attributes, including MainActor, Observable and attributes with arguments, so grouped initializers need no workaround or suppression.
