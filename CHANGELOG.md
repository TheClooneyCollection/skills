# Changelog

## Clear a session without choosing what to save

`v1.39.0` · 2026-12-30 · Feature

- `wrap-up` writes a local `HANDOFF.md` and gives a short summary. Any question about saving lessons can wait until after the clear.
- On resume, the agent reports the next step, pending work and unresolved lessons, then waits for instructions.

## Read-only Vision Pro network checks

`v1.38.1` · 2026-12-30 · Fix

- The Vision Pro stutter resolver limits sudo to `wdutil info`, including the command you paste into your own terminal. It leaves system and network changes to you.

## Browse selected documents by folder

`v1.38.0` · 2026-12-26 · Feature

- Files mode shows a collapsible tree on desktop and phones. Following a document link opens its folders and highlights the current file.
- Each folder lists `README.md` and `SKILL.md` first.

## Review docs on a phone over Wi-Fi

`v1.37.0` · 2026-12-26 · Feature

- Run docs-preview with `--lan` to open the printed LAN URL without Tailscale. Use it only on trusted networks because every device on the local network can access the preview.
- LAN mode requires a private IPv4 address on the default route.

## Collaborated machine cleanup

`v1.36.0` · 2026-12-26 · Feature

- When the machine is slow, rank CPU and memory use, map agent processes to tmux panes, and ask each project's main to close its own stale agents, then report before and after.

## Vet app installs

`v1.35.0` · 2026-12-22 · Feature

- Before installing or running a new app, CLI or package, check the publisher, the brew cask or formula, the checksum and the macOS signature, and stop at the first check that fails.

## Breaking commits of any type bump the version

`v1.34.0` · 2026-12-21 · Feature

- The changelog builder now lists any commit with a `!` subject (`refactor!: ...`, `chore(api)!: ...`), not just `feat` and `fix`. Under semver it bumps MAJOR; under beta, another type's `!` bumps MINOR like a `feat`.
- The versioning and changelog-notes templates state the same rule.

## Changelog versions can start from a baseline

`v1.33.0` · 2026-12-21 · Feature

- `tools/build_changelog.json` takes an optional `baseline` (`{"version": "v1.0.0", "through": "<commit subject>"}`): commits through that subject share the baseline version, and later ones bump from it.

## Catch-up parts sized by need

`v1.32.3` · 2026-12-21 · Fix

- Each catch-up part now runs as long as the user needs to act on it, instead of a fixed one or two sentences.

## Swift template folders follow the standards

`v1.32.2` · 2026-12-21 · Fix

- New Swift projects group app code under `Domain/` and by concept inside each layer, matching `engineering-standards`, instead of a flat `DomainModels/` folder.

## Time injection matches engineering-standards

`v1.32.1` · 2026-12-21 · Fix

- `behavior-tests` now injects time, randomness and IDs only when a test needs to control them, as `engineering-standards` does; other side effects are still always injected.

## Reversible tmux workspaces

`v1.32.0` · 2026-12-04 · Feature

- Create independent workspaces and hide selected windows without stopping their processes, from one terminal command or agent request.
- Restore original links and hidden options, preserving new windows and retaining recovery state on failure. Navigation filtering requires a picker that honors hidden options.

## New skill: agents-usage

`v1.31.0` · 2026-12-03 · Feature

- `agents-usage` reports Claude Code and Codex token use from local transcripts, by project, day, model, agent or session, and measures the fixed context of a new session.
- Reads `$CLAUDE_CONFIG_DIR` or `~/.claude` and `$CODEX_HOME` or `~/.codex`; add more Codex homes with `--codex-home` or `AGENTS_USAGE_CODEX_HOMES`.

## Compare every document version on one page

`v1.30.2` · 2026-12-03 · Fix

- Show all selected versions as labeled columns on a single scrolling page; on phones, stack complete versions one after another with clear labels.
- Keep version links within the existing columns and use the supplied first-person Why in both READMEs.

## Safer private document previews

`v1.30.1` · 2026-12-03 · Fix

- Accept only the preview loopback and detected tailnet hosts, sandbox image responses, and remove interactive image maps from rendered documents.
- Disable the owned Tailscale Serve endpoint on normal exit, Ctrl-C or SIGTERM, keeping the printed cleanup command as a fallback.
- Skip hidden and node_modules directories during directory selection; run the offline preview tests in CI and clarify bundled asset licensing.

## Offline Markdown previews

`v1.30.0` · 2026-12-03 · Feature

- Add docs-preview with a GitHub-styled file browser, relative document links, local images, light/dark themes and all versions side by side on one scrolling page, stacked with labels on phones.
- Bundle pinned Markdown rendering, HTML sanitizing, code highlighting and CSS assets; preview pages make no external requests.
- Serve fresh files through a Python loopback server, optionally reachable through private Tailscale Serve, with printed URLs and cleanup commands. Remote resources stay inactive; refresh reads edits and restart changes the file selection.

## Keep statement ordering lint-only

`v1.29.4` · 2026-12-02 · Fix

- Remove statement reordering and its EOF handling from the formatter: setters, observers and aliases can make reordering change behavior.
- Keep ordering diagnostics for manual review and reasoned suppressions; retain spacing and trailing-closure fixes.

## Preserve formatter argument and line boundaries

`v1.29.3` · 2026-12-02 · Fix

- Exempt trailing calls throughout argument closures in lint and formatting.
- Keep a separator when moving an EOF statement without a newline; refuse lone-CR files rather than misplace edits.

## Align style checks with review boundaries

`v1.29.2` · 2026-12-02 · Fix

- Exempt trailing closures nested in arguments in both lint and fixes; keep object configuration runs separate and multiline statements outside ordering.
- Cover awaited super calls, computed accessors and return-if conditions; consolidate rule and formatter documentation.

## Preserve guard gaps through formatting

`v1.29.1` · 2026-12-02 · Fix

- Disable the conflicting SwiftFormat guard-gap rule and test that standard formatting preserves custom multiline-block spacing.

## Fix independent statement order

`v1.29.0` · 2026-12-02 · Feature

- Reuse lint dependency checks to sort eligible whole paragraphs; preserve comments, suppressions, unclassified work and constraint runs for review.

## Fix trailing closure layout

`v1.28.0` · 2026-12-02 · Feature

- Expand eligible trailing closure bodies without changing strings or signatures; leave comment-bearing closures for review.

## Fix multiline statement spacing

`v1.27.0` · 2026-12-02 · Feature

- Insert missing gaps around multiline expressions and control blocks, keeping comments attached and respecting suppressions.

## Fix setup paragraph spacing

`v1.26.0` · 2026-12-02 · Feature

- Add a suppression-aware syntax formatter for declaration and super-call gaps, with round-trip and idempotence coverage.

## Expand trailing closure bodies

`v1.25.0` · 2026-12-02 · Feature

- Check nonempty trailing closures in app and test sources with shared reasoned suppressions.

## Separate multiline control-flow blocks

`v1.24.0` · 2026-12-02 · Feature

- Extend multiline-statement-spacing to control-flow blocks, retaining first/last-block exemptions and treating an else/catch chain as one statement.
- Cover return and assigned if/switch expressions while leaving function and computed-property declarations exempt.

## Separate super calls and local declarations from execution

`v1.23.0` · 2026-12-02 · Feature

- Check blank lines after super calls and between local declarations and subsequent non-declaration statements, retaining comments with their statement.
- Keep consecutive declarations together and leave semantic configuration grouping to review.

## Check configuration statement order

`v1.22.0` · 2026-12-02 · Feature

- Order independent configuration runs by left-hand or receiver key-path length, with multiline statements last; constraint closures use their constraint chains.
- Conservatively leave dependencies, overlapping writes and unknown ordering effects to review; support local reasoned suppressions.

## Check spacing around multiline statements

`v1.21.0` · 2026-12-02 · Feature

- Require blank lines around multiline calls, assignments and expressions within blocks, case bodies and conditional-compilation branches, while keeping attached comments with their statements.
- Exempt block edges, control-flow blocks and declarations with bodies; ignore newlines belonging only to strings or closure bodies. Share reasoned suppressions across app and test sources.

## Check guard, if and while condition layout

`v1.20.0` · 2026-12-02 · Feature

- Check multi-condition headers with SwiftSyntax: keyword, indented conditions and aligned body opening each have their own lines, with one source-located diagnostic per header.
- Preserve single-condition statements and distinguish nested pattern, tuple, generic, call, string and closure commas; support shared reasoned suppressions in app and test sources.

## Recognize stored properties after attributed types

`v1.19.3` · 2026-12-02 · Fix

- Preserve the first stored property after inline type attributes, including MainActor, Observable and attributes with arguments, so grouped initializers need no workaround or suppression.

## Allow fixture defaults and identify class injection correctly

`v1.19.2` · 2026-12-02 · Fix

- Allow default parameters in test directories using the configured test suffix, while keeping app-source parameters explicit and applying ordering rules everywhere.
- Classify class fields by initializer assignments so implicit-nil optional state follows injected fields; retain memberwise injection for uninitialized struct fields.

## Respect initializer calls and framework parameter order

`v1.19.1` · 2026-12-02 · Fix

- Exclude initializer calls and static properties from declaration-order checks; preserve common delegate signatures, typealiased trailing closures and protocol default implementations.
- Correct the structure examples and document case-sensitive ties and unsupported property forms.

## Order Swift properties and parameters by name

`v1.19.0` · 2026-12-02 · Feature

- Replace declaration-width ordering with internal-name length and alphabetical ties, keeping responsibility groups, natural pairs and framework-fixed signatures.
- Add parameter-order and no-default-parameter diagnostics with source locations; align property lint and safe literal formatting with the new rule.
- External protocol witnesses not recognized by the lexical checker need a reasoned suppression; multiline or attributed properties and dependency-list correspondence still need review.

## Order properties by name length

`v1.18.2` · 2026-12-01 · Fix

- Property ordering checks and fixes use name length, then name, independent of type or initializer length.
- Align the Swift declaration and dependency-list guidance with the name-based order.

## Avoid visibility warnings for protocol property witnesses

`v1.18.1` · 2026-12-01 · Fix

- Check a property's visibility through its declaration rather than its generated accessors, avoiding false single-use-internal findings for protocol witnesses.
- Keep reporting ordinary internal computed properties with no references from other files.

## Style tooling for the engineering standards

`v1.18.0` · 2026-11-30 · Feature

- `engineering-standards/tooling/` holds SwiftFormat and SwiftLint configs plus `lint.sh` and `format.sh`, which check the layout and structure rules in the references.
- A swift-syntax CLI checks function stages, `default` in enum switches and shared type placement; an index store check flags internal declarations no other file uses.
- Exceptions are line comments with a required reason (`// stylelint:disable:next rule - reason`); setup steps and environment overrides are in `tooling/README.md`.
- Swift and Xcode projects only; the first run compiles swift-syntax and IndexStoreDB, which takes a few minutes.

## Grouped operation values and short-to-long dependency lists

`v1.17.0` · 2026-11-30 · Feature

- Rule 7: functions that act on the same thing (fetch and submit orders, load and save a token) go in one named operation value; a consumer that uses only one takes that function alone.
- Rule 15: dependency-list groups, and the items within each group, order short to long by declaration line, typealiases included.

## Named request payloads and grouped dependency lists

`v1.16.0` · 2026-11-30 · Feature

- Rule 14: an injected function type with more than one input takes one named request struct; a single input stays positional.
- Rule 15: a dependency list's typealiases, stored properties, initializer parameters and live wiring call site share the same responsibility groups and order, with blank lines between groups in typealiases and properties only.

## Wrap-up resumes chain roles

`v1.15.1` · 2026-11-29 · Fix

- Handoffs for a session holding a chain role now add a Resume step to load `agent-chain` as that role.
- On resume, naming a role ("resume main role") or a handoff listing chain roles loads `agent-chain` first, so the agent acts as that role instead of doing the work itself.

## Semantic code layout and cohesive operation values

`v1.15.0` · 2026-11-17 · Feature

- Engineering standards now sort properties by complete declaration-line length within semantic groups, with precise spacing for stages, initializers and test flows.
- Cohesive operation values preserve narrow dependency injection; named enum projections keep extraction separate from behavioural pattern matching.
- Swift examples now specify multiline conditions, argument lists and nested calls, while preserving explicit argument labels and required external signatures.

## Explicit argument labels with clear call-site meaning

`v1.14.0` · 2026-11-17 · Feature

- Engineering standards now require explicit external labels for every function and initializer parameter, including the first, with names that reveal domain meaning at calls.
- Required external signatures remain intact; Swift closure inputs use named boundary payloads when positional arguments hide their roles.

## Resume from the handoff after a clear

`v1.13.0` · 2026-11-17 · Feature

- `wrap-up` now resumes after a clear: it reads `HANDOFF.md`, runs its Resume steps and reports the next actions, without re-briefing other agents or restoring roles unless asked.
- `HANDOFF.md` gains a fixed Resume steps section listing the commands the next session runs first.

## Keep error diagnostics and cancellation intent

`v1.12.0` · 2026-11-16 · Feature

- Typed error boundaries retain necessary diagnostics through optional boundary logging or error metadata.
- Intentional cancellation is lifecycle control rather than a request failure requiring user action; no universal cancellation case or logging implementation is prescribed.

## Give boundary values and code groups clear meaning

`v1.11.0` · 2026-11-16 · Feature

- Choose request encoding without mechanically duplicating domain types; a format-shaped wire value is an optional, deliberate choice.
- Name cohesive boundary payloads and group properties, methods and function stages by responsibility, with Swift ordering guidance.
- Verify final wire output, including explicit null, rather than internal conversion steps.

## Choose what survives a session clear

`v1.10.0` · 2026-11-16 · Feature

- Wrap-up presents numbered choices for completed work, unfinished work and live state, and resumes only work the user explicitly selects.
- Selected context survives in a locally excluded, uncommitted HANDOFF.md, preserving existing content and removing entries only after they are resolved or saved to an approved persistent record.

## Copy gallery item IDs for phone feedback

`v1.9.0` · 2026-11-16 · Feature

- Design-lab galleries now require short, stable item IDs and Copy ID buttons, with text selection when clipboard access is unavailable.
- Each round's landing page lists every item with its ID, making it easy to identify choices from a phone.

## Use the catch-up format when returning from away mode

`v1.8.0` · 2026-11-15 · Feature

- Turn the away log into a catch-up brief, including defaulted decisions and their reasons in the current state.
- Bring parked work into the pending section and ask for a decision only when needed.

## Add concise catch-up briefs

`v1.7.0` · 2026-11-15 · Feature

- Summarise changes since the user's last message as landed work, pending or blocked work, and a decision question only when needed.
- Omit empty parts, tool narration and messages the user can already read.

## Keep skill entry points to the always-needed core

`v1.6.0` · 2026-11-15 · Feature

- Put only the minimal core needed on every invocation in SKILL.md.
- Move other material to reference files linked from the main file at the step that needs them.

## Add layered engineering standards for app code

`v1.5.0` · 2026-11-15 · Feature

- Keep five core rules in the main skill and load structure, screen-state and test references when needed.
- Provide 22 principles with inline Swift examples, encouraging canned values at unit boundaries and separating fixture provenance from invalid test inputs.

## Dark design-lab screenshots no longer depend on the Mac's appearance

`v1.4.1` · 2026-11-15 · Fix

- Use `--blink-settings=preferredColorScheme=0` for dark and `=1` for light screenshots; `--force-dark-mode` never switched `prefers-color-scheme` and only looked right on a Mac in Dark mode.

## Review design labs locally without Tailscale

`v1.4.0` · 2026-11-15 · Feature

- Use the loopback URL on the same machine, or optionally share over a tailnet for phone review.
- Keep the server on 127.0.0.1; public tunnels and binding to 0.0.0.0 are excluded from the workflow.

## Keep hidden files and directory listings out of the design lab

`v1.3.1` · 2026-11-15 · Fix

- Return 404 for dot-prefixed request path segments and directories without index.html, while keeping visual files available without caching on loopback.
- Add offline HTTP tests and include them in release checks.

## Add a private design lab workflow

`v1.3.0` · 2026-11-15 · Feature

- Compare visual directions, mockups and image rounds through one phone-friendly index before implementation.
- Include a gallery guide, sample index and no-store local server.

## Illustrate a post with image variants

`v1.2.0` · 2026-11-14 · Feature

- New `illustrate-post` skill: plans the images with the user, has Claude hand-draw exact diagrams as SVG while an image model makes every concept in 3 or 4 style families, and shows all variants in one local HTML gallery to pick from.
- Only the picked images enter the repo; everything else stays in a gitignored temp folder.

## Vision Pro MVD and ALVR stutter resolver

`v1.1.0` · 2026-11-14 · Feature

- New `avp-mvd-alvr-stutter-resolver` skill: audits the Mac, router, wired path, subnets and the ALVR PC, and fixes AWDL channel hopping by locking the router to the AWDL social channel.
- Verified on a real setup: the AWDL schedule became single-channel and ALVR no longer stutters.

## First stable release

`v1.0.0` · 2026-11-14 · Feature

- The skills install on their own: as a Claude Code plugin (`/plugin marketplace add TheClooneyCollection/skills`), a Codex plugin (`codex plugin marketplace add TheClooneyCollection/skills`), with `npx skills add TheClooneyCollection/skills`, or by copying a folder.
- Ten skills: `afk`, `agent-docs`, `agent-pool`, `behavior-tests`, `logo`, `new-project-setup`, `polish-readme`, `release`, `tiny-slice` and `wrap-up`.
- Plugin and marketplace names (`clooney`, `clooney-skills`) are now stable.

## New projects get a release section

`v0.16.0` · 2026-11-14 · Feature

- The AGENTS.md template now has a `## Release` section (version files, checks, prep commit, title, notes, post-release steps) that the `release` skill reads.

## Release skill

`v0.15.0` · 2026-11-14 · Feature

- New `release` skill: cut a release by hand from the repo's own `## Release` section in AGENTS.md, deriving the version from commits, tagging, publishing the GitHub release and running post-release steps.
- Installed with the rest of the plugin; needs the GitHub CLI (`gh`).

## install as a Claude Code or Codex plugin, or with npx skills

`v0.14.0` · 2026-11-14 · Feature

## wrap-up skips lessons the agent already gets right

`v0.13.0` · 2026-11-12 · Feature

## restore agent-docs SKILL.md overwritten by skill.md

`v0.12.1` · 2026-11-12 · Fix

## replace writing-for-agents with local agent-docs

`v0.12.0` · 2026-11-12 · Feature

## add wrap-up skill

`v0.11.0` · 2026-11-12 · Feature

## generate logo images with Codex

`v0.10.0` · 2026-11-11 · Feature

## add polish-readme skill

`v0.9.0` · 2026-11-11 · Feature

## add logo skill

`v0.8.0` · 2026-11-11 · Feature

## add behavior-tests and agent-pool skills

`v0.7.0` · 2026-10-30 · Feature

## add afk skill, import frontend-design from anthropics/skills

`v0.6.0` · 2026-10-29 · Feature

## research and decisions docs in new-project-setup

`v0.5.0` · 2026-10-29 · Feature

## optional local swift package in new-project-setup

`v0.4.0` · 2026-10-29 · Feature

## add swift reference and templates to new-project-setup

`v0.3.0` · 2026-10-29 · Feature

## add new-project-setup skill

`v0.2.0` · 2026-10-29 · Feature

## add local tiny-slice skill for all agents

`v0.1.0` · 2026-10-25 · Feature
