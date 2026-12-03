---
subject: "fix(docs-preview): restrict hosts and clean up private previews"
title: "Safer private document previews"
---

- Accept only the preview loopback and detected tailnet hosts, sandbox image responses, and remove interactive image maps from rendered documents.
- Disable the owned Tailscale Serve endpoint on normal exit, Ctrl-C or SIGTERM, keeping the printed cleanup command as a fallback.
- Skip hidden and node_modules directories during directory selection; run the offline preview tests in CI and clarify bundled asset licensing.
