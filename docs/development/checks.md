# Checks

`python3 tools/check_skills.py` checks that the skills, plugin manifests and README agree. CI runs it on every push and pull request, with `python3 tools/build_changelog.py --check` and the tool tests (`.github/workflows/check.yml`).

It reports:

- a skill folder without `SKILL.md`, `README.md` or frontmatter, a frontmatter `name` that differs from the folder, a name that is not lowercase-hyphenated or is over 64 characters, a missing description or one over 1024 characters;
- `/Users/...` or `/home/...` paths in skill files, which tie a skill to one machine;
- a skill missing from, or extra in, the `skills` list of `.claude-plugin/marketplace.json` or the README table;
- a `version` in the Claude manifest (Claude Code should track the commit);
- plugin or marketplace names that differ between the Claude and Codex manifests;
- a Codex `version` that is not `MAJOR.MINOR.PATCH`, or that is older than the latest `v*` tag (a release bumps it before tagging).

The tests are in `tools/test_check_skills.py`; add a case there with each new rule.

`claude plugin validate .` checks the Claude manifest against Claude Code's own rules. CI does not install Claude Code, so run it locally when the manifest changes.

`python3 tools/test_serve_lab.py` checks the design-lab server offline with a temporary directory and a loopback server on an ephemeral port: visual files and indexes load, dot-prefixed path segments and directory listings return 404, and responses disable caching.

`python3 tools/test_docs_preview.py` runs in CI without network access: generated Markdown fixtures, an in-memory HTTP socket and an injected Tailscale runner cover file selection and refresh, path boundaries, allowed Host headers, sandboxed images and proxy cleanup. The optional `node tools/test_docs_preview_browser.cjs` uses Playwright and headless Chromium to check rendering and interactions on loopback while blocking external requests.

`python3 tools/test_agents_usage.py` runs the agents-usage report against generated Claude and Codex transcripts under a temporary `HOME`, covering request de-duplication, agent names, `CLAUDE_CONFIG_DIR` and which Codex homes are read.

`python3 tools/test_tmux_workspace.py` exercises the standalone workspace CLI on isolated tmux sockets with sleep stubs, including grouped links, restoration conflicts and failure recovery. Requires tmux on PATH.
