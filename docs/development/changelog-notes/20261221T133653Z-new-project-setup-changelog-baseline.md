---
subject: "feat(new-project-setup): add a changelog baseline setting"
title: "Changelog versions can start from a baseline"
---

- `tools/build_changelog.json` takes an optional `baseline` (`{"version": "v1.0.0", "through": "<commit subject>"}`): commits through that subject share the baseline version, and later ones bump from it.
