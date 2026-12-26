---
subject: "feat(docs-preview): add --lan mode"
title: "Review docs on a phone over Wi-Fi"
---

- Run docs-preview with `--lan` to open the printed LAN URL without Tailscale. Use it only on trusted networks because every device on the local network can access the preview.
- LAN mode requires a private IPv4 address on the default route.
