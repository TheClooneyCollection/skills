---
subject: "feat(engineering-standards): group same-subject operations and order dependency lists short to long"
title: "Grouped operation values and short-to-long dependency lists"
---

- Rule 7: functions that act on the same thing (fetch and submit orders, load and save a token) go in one named operation value; a consumer that uses only one takes that function alone.
- Rule 15: dependency-list groups, and the items within each group, order short to long by declaration line, typealiases included.
