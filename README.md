# AI Cortex

A governance and delivery asset library for AI agents: reusable **skills**, **specs**,
**protocols** and **rules** for software delivery and project governance.

[Website](https://ai-cortex.nesnilnehc.top/) · [中文介绍](https://ai-cortex.nesnilnehc.top/zh) · [Quick start](#quick-start) · [Recommended external skills](#recommended-external-skills) · [MIT license](LICENSE)

Use the website to explore the capability map and examples, or start below to
install the library. Read the [mission](docs/project-overview/mission.md) and
[vision](docs/project-overview/vision.md) for the project's direction.

For agents working in this repository, [AGENTS.md](AGENTS.md) defines the execution
contract, asset precedence and discovery. See [terminology](docs/architecture/terminology.md)
for the four asset layers and the [website guide](website/README.md) for site maintenance.

---

## 🧭 What's inside

**81 skills** ([index](skills/INDEX.md)), **35 rules** ([index](rules/INDEX.md)), **21 specs** ([index](specs/INDEX.md)) and **1 protocol** ([index](protocols/INDEX.md)).

| Area | Count | Representative skills |
| :--- | ---: | :--- |
| **Governance & planning** | 21 | Deriving mission → vision → North Star → strategic goals → roadmap layer by layer; requirement clarification, delivery splitting, backlog scoring, dependency mapping, promotion and archival; `plan-next` diagnoses what to do next |
| **Design & review** | 30 | UI experience assessment and design coordination, pre-coding artifact review and requirements repair, post-coding implementation alignment, and `orchestrate-code-review` across 8 languages, frameworks, libraries and seven engineering concerns |
| **Engineering operations** | 11 | Commits, worktree delivery and integration, dependency upgrades, version notes, artifact delivery and inspection, test execution, and local redeployment |
| **Docs & assets** | 8 | Generating README, AGENTS.md and GitHub Actions; refining skill design; decontextualizing text; preparing presales responses; producing video from [presentations](skills/produce-video-from-presentation/SKILL.md) or [narration scripts](skills/produce-video-from-script/SKILL.md) |
| **Integration & ops** | 6 | NATS cross-team messaging, macOS Keychain credential management, agent test scaffolding, [agent harness audits](skills/audit-agent-harness/SKILL.md) and [current-session naming](skills/rename-session/SKILL.md) |
| **Research & opportunity** | 5 | Open, policy, market and competitive research, and product opportunity analysis |

Builds, artifact distribution, store submissions and release announcements are implemented by consuming projects. AI Cortex does not require a shared release workflow or Release Package; see the [scope decision](docs/adr/0017-project-owned-releases.md).

Skills are callable from Claude Code, Cursor, Codex, WorkBuddy and 20+ other agents. For roadmap capabilities, presentation forms and a worked flow, see the [roadmap planning guide](docs/guides/roadmap-planning-usage.md); to find an entry point by collaboration stage, see the [stage-to-skill table](docs/guides/proactive-suggestions.md).

For open research, focused policy/market/competitive studies and product opportunity decisions, see the [research Skills usage guide](docs/guides/research-skills-usage.md).

For project adoption of requirement/design/task constraints and the post-coding engineering + functional repair loop, see [engineering quality governance](docs/guides/engineering-quality-governance.md).

For an optional path from existing SDLC artifacts to adaptive agent execution, see [Start using adaptive engineering](docs/guides/agent-native-engineering-adoption.md).

### How this differs from similar libraries

- **Four separated asset layers** — Skill (what an agent can do) / Spec (what a thing looks like) / Protocol (how parties coordinate) / Rule (what must not happen), with explicit boundaries. See [terminology](docs/architecture/terminology.md).
- **Skills own coherent tasks** — an orchestrator owns its workflow decisions and reuses independent Skills for the tasks they own. See [choosing a skill boundary](CONTRIBUTING.md#choosing-a-skill-boundary).
- **Review criteria live outside the skills** — evaluative skills read their criteria from `rules/*-quality.md`, so one definition serves the producing, diagnosing and reviewing sides.
- **Vendored-only distribution** — externally derived skills are pinned to a commit and digest with their license recorded. Nothing is installed from the network at runtime. See [ADR 0011](docs/adr/0011-vendor-external-skills.md).

---

## 📦 Install and use

### Quick start

```bash
mkdir -p ~/.local/share
git clone --depth 1 https://github.com/nesnilnehc/ai-cortex.git ~/.local/share/ai-cortex
~/.local/share/ai-cortex/bin/cortex install
```

`cortex` manages the assets shipped with AI Cortex. Install [recommended external skills](docs/references/recommended-external-skills.md) separately as needed and update them through their upstream installation channel.

`cortex install` also puts the command itself at `~/.local/bin/cortex`, which is where the short `cortex` used below comes from; it warns if `~/.local/bin` is not on your `PATH`, and until it is, call the script by its full path.

It symlinks the skills shipped with AI Cortex, including reviewed local copies derived from upstream projects, into `~/.agents/skills/<skill>`, where Codex and other agents reading that path discover them in a new session. It also detects installed IDEs (Claude Code, Cursor, WorkBuddy) and syncs their skill paths. User-scoped Rules are symlinked for Claude Code and converted to `.mdc` for Cursor; project-scoped engineering Rule sets stay in the canonical clone and are loaded on demand by their review Skills, avoiding permanent context inflation. For agents reading the canonical path, `specs/` and `protocols/` need no installation. Nothing is ever installed from skills.sh or GitHub at runtime.

**WorkBuddy.** When `~/.workbuddy` exists, the installer links every skill into `~/.workbuddy/skills/<skill>`, so the complete library appears in the skills list and can be invoked with `/` in a new session. Skill bodies reference assets such as `../../specs/findings-list.md`, `../../rules/`, `../SOURCES.yaml` and `../../docs/`; relative to an installed skill these resolve under `~/.workbuddy/`. The installer therefore mirrors the referenced top-level assets as links — `specs/`, `rules/`, `docs/`, `protocols/`, `AGENTS.md`, `CONTRIBUTING.md` and the `skills/` index, sources and provenance files — pointing at the canonical clone. This keeps cross-asset references readable without copying the library or breaking the single source of truth. User-owned files, real directories and foreign links at those destinations are preserved. `cortex update` re-syncs the links, `cortex status` reports the counts, and `cortex uninstall` removes only cortex-owned links.

When the installer detects Antigravity or its shared Gemini configuration,
it uses Python 3 to add the canonical skill directory to
[`~/.gemini/config/skills.json`](https://antigravity.google/docs/customization-discovery/#discovery-manifests).
Install and update preserve existing entries and settings, including filters
on an existing entry for the same directory. If Python 3 is unavailable or the
manifest cannot be edited safely, the installer reports a warning and continues
syncing other clients.

Codex Rule loading needs an explicit instruction entry; the installer does not
edit `~/.codex/AGENTS.md` or load arbitrary Markdown from `~/.codex/rules/`.
For cross-project ZenTao authoring, add a trigger to the existing global
`~/.codex/AGENTS.md`, preserving other instructions: before creating, updating or
reviewing a ZenTao requirement, defect or task (including drafting its text), read
`~/.local/share/ai-cortex/rules/writing-zentao-work-items.md`. Use the actual
canonical path if installation is overridden. The
[rule](rules/writing-zentao-work-items.md) owns the constraints; the entry only
routes loading. Verify the installed file and trigger, then check the instruction
chain in a new session; an existing chat is not evidence that new global
instructions were automatically reloaded. See the
[official AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

Existing user-owned skill directories, command files and foreign rule links are preserved.
Cursor rules are rewritten only when they are regular files beginning with the
Cortex generation marker; files without that marker and symbolic links are kept.
Install and update remove obsolete managed links and generated rules before syncing.
A target in an adjacent checkout is not owned merely because its path has a similar prefix.

### Upgrade

```bash
cortex update
```

Fetches `origin` and **hard-resets the canonical clone onto it**, then re-syncs, pruning orphaned links for deleted skills and rules. It refuses to run on a dirty working tree; `cortex update --force` overrides that and discards whatever was uncommitted. Local commits on the tracked branch are discarded either way, so keep your own changes on a branch or a fork rather than in the canonical clone.

When updating from an installer that predates Antigravity support, run
`cortex install` once after updating to apply the new configuration step.

Updates to the reviewed copies shipped with AI Cortex go through maintainer review and reach users with an AI Cortex update or release.

### Stable version selection and upgrade

```sh
cortex upgrade          # Select the highest stable vMAJOR.MINOR.PATCH tag on origin
cortex upgrade 0.5.1    # Select an explicit stable version (v prefix is optional)
```

Requires an existing clean canonical Git clone with an `origin` remote. Selection
uses remote stable tags in numeric version order, excluding prerelease/build labels
and local-only tags; it does not query GitHub's latest Release API. The command
fetches and validates the target, checks out its commit detached, and prunes and
resynchronizes assets with the running manager. It never force-resets local edits
or overwrites local tags. Previously fetched release tags that change on origin
are rejected. Explicit selection may move backwards; branches/local commits are
retained, but the active checkout changes. Installation is not transactional.

The entry is available in this development checkout, not retroactively in older
tags. To select an older release that lacks it, retain this manager outside the
clone first and use it explicitly afterward; see
[installer recovery](docs/guides/installer-recovery.md#stable-release-selection).
`cortex update` continues to follow the remote default branch and leaves a pin.

### Pinning and rollback

A release pin is a detached checkout; `cortex update` follows the remote default
branch and does not retain that pin. Before returning to an older release, keep a
0.5.1-or-newer installer outside the checkout and use it to resynchronize the selected
asset set. Running the older release's own installer restores its older behavior.
See [installer recovery](docs/guides/installer-recovery.md) for the complete procedure.

### Status

```bash
cortex status
```

Shows `CORTEX_HOME`, the current commit, link counts per IDE, WorkBuddy asset mirror counts, and any legacy artifacts detected.

### Clean up legacy artifacts

If this machine previously installed AI Cortex some other way, review before removing:

```bash
cortex clean --dry-run   # report only
cortex clean             # interactive, confirms each category
```

### Uninstall

```bash
cortex uninstall                # remove cortex-managed symlinks and .mdc files, keep CORTEX_HOME
cortex uninstall --remove-home  # also delete the CORTEX_HOME directory
```

Uninstall preserves Antigravity's shared manifest. To stop discovery, remove
the entry for the canonical Cortex skill directory from `~/.gemini/config/skills.json`.

Install design is recorded in [ADR 0010](docs/adr/0010-installation-strategy.md); external skill management in [ADR 0011](docs/adr/0011-vendor-external-skills.md).
Engineering Rule profiles and review-gate responsibilities are recorded in [ADR 0012](docs/adr/0012-adopt-profiled-engineering-rules.md).

---

## Recommended external skills

See the [recommendation list](docs/references/recommended-external-skills.md) for host-specific installation, updates, and guidance on switching from an older AI Cortex copy.

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), and read the [Code of Conduct](CODE_OF_CONDUCT.md) before taking part. Report security issues privately per the [security policy](SECURITY.md) rather than opening a public issue.

Maintainers releasing AI Cortex: [docs/guides/releasing.md](docs/guides/releasing.md) covers what counts as worth releasing, the independent version domains, and the Skills that own each step.

Documentation is written in English; the exceptions are listed in [docs/LANGUAGE_SCHEME.md](docs/LANGUAGE_SCHEME.md).

---

## 📄 License

Original AI Cortex content is [MIT](LICENSE). Vendored externally derived skills keep their own licenses — see the [license policy](docs/references/LICENSE_POLICY.md) and [third-party notices](docs/references/THIRD_PARTY_NOTICES.md).

---

## 🙏 Acknowledgements

- [Contributors](https://github.com/nesnilnehc/ai-cortex/graphs/contributors)
- Pinned sources and local modifications for externally derived skills are listed in [ATTRIBUTIONS.md](docs/references/ATTRIBUTIONS.md) and [skills/SOURCES.yaml](skills/SOURCES.yaml)

## Stability and support

AI Cortex is preparing a bounded 1.0 stable core. The approved
[scope and dependency inventory](docs/project-overview/stable-core.md) separates
protected contracts from experimental capabilities; approval is not a 1.0 release.
See the [readiness assessment](docs/project-overview/release-readiness.md) for
remaining evidence and [SECURITY](SECURITY.md) for current and planned support.
