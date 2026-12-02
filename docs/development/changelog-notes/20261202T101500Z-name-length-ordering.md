---
subject: "feat(engineering-standards): enforce name-length ordering"
title: "Order Swift properties and parameters by name"
---

- Replace declaration-width ordering with internal-name length and alphabetical ties, keeping responsibility groups, natural pairs and framework-fixed signatures.
- Add parameter-order and no-default-parameter diagnostics with source locations; align property lint and safe literal formatting with the new rule.
- External protocol witnesses not recognized by the lexical checker need a reasoned suppression; multiline or attributed properties and dependency-list correspondence still need review.
