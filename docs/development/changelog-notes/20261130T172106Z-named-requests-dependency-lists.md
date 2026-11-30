---
subject: "feat(engineering-standards): require named requests and grouped dependency lists"
title: "Named request payloads and grouped dependency lists"
---

- Rule 14: an injected function type with more than one input takes one named request struct; a single input stays positional.
- Rule 15: a dependency list's typealiases, stored properties, initializer parameters and live wiring call site share the same responsibility groups and order, with blank lines between groups in typealiases and properties only.
