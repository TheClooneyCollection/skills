---
subject: "fix(engineering-standards): avoid ordering false positives"
title: "Respect initializer calls and framework parameter order"
---

- Exclude initializer calls and static properties from declaration-order checks; preserve common delegate signatures, typealiased trailing closures and protocol default implementations.
- Correct the structure examples and document case-sensitive ties and unsupported property forms.
