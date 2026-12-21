---
subject: "feat(new-project-setup): list and bump breaking commits of any type"
title: "Breaking commits of any type bump the version"
---

- The changelog builder now lists any commit with a `!` subject (`refactor!: ...`, `chore(api)!: ...`), not just `feat` and `fix`. Under semver it bumps MAJOR; under beta, another type's `!` bumps MINOR like a `feat`.
- The versioning and changelog-notes templates state the same rule.
