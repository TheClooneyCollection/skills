---
subject: "fix(engineering-standards): allow test defaults and classify class fields"
title: "Allow fixture defaults and identify class injection correctly"
---

- Allow default parameters in test directories using the configured test suffix, while keeping app-source parameters explicit and applying ordering rules everywhere.
- Classify class fields by initializer assignments so implicit-nil optional state follows injected fields; retain memberwise injection for uninitialized struct fields.
