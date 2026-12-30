# Contributing

Thanks for your interest in AI Cortex. This document covers how to contribute skills, rules and improvements.

## Quick start

1. Fork the repository
2. Create a branch: `git checkout -b feat/your-skill-name`
3. Make your changes following the guidance below
4. Run the [checks](#checks) and open a pull request

## Language

Write in English. The only exceptions are immutable records — existing ADRs, released changelog entries and design snapshots — documented in [docs/LANGUAGE_SCHEME.md](docs/LANGUAGE_SCHEME.md).

If you are converting existing Chinese content, read §6 of that document first. **Machine translation is not accepted.** Read the paragraph, understand what it asserts, then write that assertion in English.

## Capability quality principles

A good capability helps users accomplish their intended task
through sound judgment grounded in the project's goals,
constraints and evidence.

Apply three principles when designing or reviewing capabilities.

- **Consistency.** Give shared concepts a clear owner and
  preserve their meaning across entry points. Apply the same
  decision criteria to equivalent situations.
- **Economy.** Reuse existing capabilities and knowledge.
  Minimize unnecessary steps, dependencies, duplication and
  maintenance without weakening safeguards.
- **Simplicity.** Make the purpose, essential inputs, key
  decisions and next action easy to understand. Reveal
  supporting detail when needed.

Adapt recommendations to the project. When principles compete,
prioritize the user's intended outcome and applicable
constraints. Explain material trade-offs and uncertainties.

Judge effectiveness by observable outcomes and available
evidence. These principles guide judgment without introducing
a score or an additional acceptance gate.

## Adding a skill

Skills follow the [agentskills.io](https://agentskills.io) standard format. Draft new skills against this section and the existing directory layout; do not install an external skill generator as part of the contribution flow.

1. **Draft**: write `skills/<skill-name>/SKILL.md`. Agent Skills requires `name` and `description` in YAML frontmatter. Record the Skill version as a string in the `metadata.version` field and declare its `license`. The repository also reads existing top-level `version` declarations.
2. **Optional**: use `README.md` for usage and Skill-specific details. Link to the owning Specs and Rules for shared contracts and to `SKILL.md` for the current version. Avoid copying field lists or version numbers.
3. **Register**: follow [Skill provenance and index generation](#skill-provenance-and-index-generation). Unresolved provenance blocks registration.
4. **Open a PR.**

`description` must be English and make the skill's purpose and usage clear. It is the discovery field used by Agent Skills and this repository.

Keep optional frontmatter only when a consumer uses it. `output_schema.type: findings-list` selects the shared [findings-list](specs/findings-list.md) contract; other typed handoffs may declare a schema when an actual consumer needs one. Place operational defaults and prerequisites in the instructions when no machine reads an input schema.

Research Skills use optional `metadata.ai_cortex_type` (`foundation`, `domain`, or `orchestrator`) and `metadata.ai_cortex_user_invocable` (`"true"` or `"false"`). Declare both together; the index generator validates and displays them. The flag is a repository routing contract, not a guarantee that every host hides an internal Skill. Use explicit local artifact handoffs between Skills and preserve the [Research Evidence](specs/research-evidence.md) and [Opportunity Package](specs/opportunity-package.md) contracts. The five public research names are a narrow [naming exception](docs/adr/0013-research-skill-entry-names.md).

The new research Skills are original AI Cortex content. Only copy an external Skill through the vendored-source process below; a link to an external prompt is not a local implementation. The [checks](#checks) below say what to run before opening a pull request.

### Choosing a skill boundary

A Skill is a discoverable entry for a coherent task. For each proposed or
re-scoped entry, identify its trigger, inputs, usable result and completion
condition. Base the decision on a concrete standalone request or a demonstrated
handoff that multiple distinct workflows need to invoke as a unit. Compare the
proposed scope with existing entries before adding it. This follows the
[Agent Skills guidance on coherent units](https://agentskills.io/skill-creation/best-practices#design-coherent-units).

| Place | Use it for |
| --- | --- |
| Standalone Skill | Work with a distinct trigger and usable result. Make the entry discoverable through the normal catalog and distribution. |
| An owning Skill's `SKILL.md` | Core steps, decisions and completion conditions for that Skill's task, including phases whose result serves its own workflow. |
| An owning Skill's `references/` | Substantial detail that can be loaded at a particular stage or under a particular condition. |

Once the owner is clear, assess the complexity of its `SKILL.md`. Consider how
much detail a typical run needs, how many branches the agent must follow, and
whether the core flow remains easy to scan. Keep short, routinely used
instructions inline. Extract detail when reading it separately makes the flow
easier to follow or avoids loading material for paths the agent may never take.
Keep the decision and its conditions in the main flow, and link the supporting
file from the step that says when to read it. Use the Agent Skills guidance of
[under 500 lines and about 5,000 tokens](https://agentskills.io/skill-creation/best-practices#structure-large-skills-with-progressive-disclosure)
as a prompt to review readability and loading cost.

An orchestrator owns the decisions needed to complete its workflow, such as
selecting checks, prioritizing repairs or deciding when to stop. It delegates
independently useful tasks to the Skills that own them. Shared structural
contracts and checkable criteria stay with their owning Specs and Rules.

Apply the [capability quality principles](#capability-quality-principles)
when assessing a capability's scope and workflow.

Use these examples when reviewing the boundary.

- `automate-tests` can discover and run tests on its own and return execution
  evidence. `orchestrate-repair-loop` reuses that result and owns the repair and
  recheck decisions.
- Forming a recommendation from scoped research belongs in the core flow of
  `product-opportunity-analysis`. A short assessment rubric can stay inline.
  If detailed conflict-handling guidance or examples interrupt the flow, link
  them from the assessment step.

Before folding an existing entry into a Skill, check its callers, installed
paths and [compatibility obligations](docs/project-overview/stable-core.md).
Treat that migration as a separate change with its own verification.

### Maintainer-owned original transfers

An original Skill written in another maintainer-owned project may be transferred
as `native`, including from an uncommitted working copy. Follow the
[original-transfer contract](specs/skill-source-modeling.md#541-maintainer-owned-original-transfers):
record the transfer request, original file hashes, intake changes, license and
explicit maintainer confirmation in local public evidence. Use the existing
requirement creation record and content-bound provenance decision. Preserve the
source working copy and keep private environment details out of the evidence.
No public upstream repository or source commit is required for this route;
third-party creative references still require the third-party process below.

### Externally derived skills

AI Cortex distributes vendored copies only. We do not accept a skill that requires an agent to run `npx skills add`, clone an external repository, or read a floating raw URL at runtime.

When you copy, adapt or fork an external skill you must:

1. Place a complete, callable copy under `skills/<skill-name>/`, removing any dependency on sibling skills that are not distributed with this repository.
2. Pin the upstream in `skills/SOURCES.yaml`: repository, path, full commit, tree, `SKILL.md` SHA-256, license, local modifications and update policy. Record the verified classification in `skills/PROVENANCE.json`; an unchanged copy requires an empty modifications list and a matching full distributed file set with upstream SHA-256 values.
3. Preserve license and copyright notices, and update `docs/references/ATTRIBUTIONS.md` and `THIRD_PARTY_NOTICES.md`.
4. Review scripts, assets and licensing. Do not copy fonts, music, images or binaries that are not explicitly licensed for redistribution.
5. Verify the skill passes validation and that `bin/cortex install` / `update` distributes it alongside the other local skills.

**License compatibility is a hard requirement.** This repository is MIT. A skill derived from a copyleft or non-commercial upstream — CC BY-NC-SA, AGPL and similar — cannot be redistributed under MIT and will not be accepted. Check the upstream license before you start, not after.

The full data contract is [skill-source-modeling](specs/skill-source-modeling.md).

### Naming

See [docs/architecture/asset-naming.md](docs/architecture/asset-naming.md), the single document covering naming for all four asset types.

## Adding a rule

Rules live in `rules/` and must be registered in `rules/INDEX.md`. Follow the format of the existing rules. `bin/cortex` installs user-scoped Rules for supported IDEs (Claude Code links them; Cursor receives `.mdc` translations), while project-scoped Rules stay in the canonical clone for on-demand loading. Other consumers must follow their own supported loading path.

## Returning forward-test evidence

Some Rule items are marked `Verification: adopter`. They govern a population this repository cannot host — a running service's indicators, a benchmark suite, a declared service level, a reviewed project's coverage report — so their activation evidence has to come from a project that has one.

To return it, add a fixture for each of three representative shapes under `tests/fixtures/<population>/`, in the JSON shape `scripts/test-rule-scenarios.py` reads: the inputs the evaluator needs, plus `expected_failed_rules` naming what that shape must report. Extend the evaluator for that population to decide the item, run `python3 scripts/test-rule-scenarios.py`, and confirm it goes red when the new check is removed. Then open a pull request and change the item's `Verification` row from `adopter` to the fixture directory.

An item is not promoted on a claim that the evidence exists elsewhere; it is promoted when the fixtures are in the repository and the test decides them.

## Versioning

The [stable-core policy](docs/project-overview/stable-core.md) owns the product
compatibility boundary and stable dependency inventory. Review that inventory
when a change adds a dependency or changes a globally loaded Rule. Stable contract
breakage requires a product MAJOR; an independent asset version cannot waive it.
The 1.x guarantee begins at 1.0 and does not retroactively apply to 0.x tags.

This project follows [Semantic Versioning](https://semver.org/). For independent
asset versions, classify the actual behavior before using the examples below.
A new required step, changed permission or incompatible output is MAJOR even if
implemented as prose. When you modify a skill:

- **PATCH** (1.0.0 → 1.0.1): errata, metadata adjustments, reference updates
- **MINOR** (1.0.0 → 1.1.0): backward-compatible optional steps, improved examples without changed obligations, compatible interaction additions
- **MAJOR** (1.0.0 → 2.0.0): breaking structural changes, including making a previously optional output format mandatory

### Skill provenance and index generation

Choose the version by the effect of the change. Review provenance whenever the
[reviewed subject](specs/skill-source-modeling.md#54-reviewed-provenance-presentation-schema-2)
changes, even for a README-only edit. Changing only the export revision needs
no new confirmation.

1. Run `python3 scripts/skill-provenance.py --review <skill>` to inspect the current files, recorded sources and candidate digest without writing. Resolve missing facts and obtain explicit maintainer confirmation for each changed subject. Record the decision in `skills/PROVENANCE.json` and link its matching public confirmation file.
2. For confirmed changes awaiting a source commit or pin, run `python3 scripts/sync-skills-index.py --preview-dir <new-directory-outside-repo>`. This isolated preview leaves the official index and website unchanged.
3. Once the asset and provenance revisions in [the source manifest](website/explore/source-manifest.json) match the committed inputs, run `python3 scripts/sync-skills-index.py`, then repeat with `--check`. The generator updates `skills/INDEX.md` and the website together. Never edit the generated index by hand.

## Checks

CI runs these on every pull request and they all block a merge, so run the ones your change touches first. Each prints what it validated rather than only a pass or fail.

| Command | Run it when |
| --- | --- |
| `python3 scripts/check-markdown-links.py` | Any markdown change — relative links must resolve, and a Spec, Protocol or Rule must not link into `skills/` |
| `python3 scripts/check-doc-hygiene.py` | Any markdown change — orphaned documents, temporary filenames, and a temporary document that is not labelled as one |
| `python3 scripts/test-cortex-installer.py` | `bin/cortex` or its installer integration tests changed — executes real shell commands in isolated homes with local Git origins and release tags, including stable upgrades; CI runs on Linux and macOS |
| `python3 scripts/check-stable-consumers.py`, `python3 scripts/test-stable-consumers.py` | Findings, Rule coverage or consumer fixtures changed — pinned historical descriptors and old/current reference readers; requires full Git history |
| `python3 scripts/check-stable-governance-consumers.py`, `python3 scripts/test-stable-governance-consumers.py` | Project configuration, Rule parameter/provenance/waiver contracts or deprecation policy evidence changed — historical/current reference cases; requires full Git history |
| `python3 scripts/check-cortex-docs.py` | `bin/cortex` gained or lost a subcommand or flag, or a document changed how it tells someone to invoke it |
| `python3 scripts/check-asset-counts.py` | A skill, rule, spec or protocol was added or removed — the README states the counts in a sentence and again in the capability table |
| `python3 scripts/sync-skills-index.py --check` | Verify the [formal generated outputs](#skill-provenance-and-index-generation) once the source revisions match |
| `python3 scripts/check-asset-versions.py` | A skill, rule, spec or protocol changed — an edited asset must move its `version`, and the check compares the range since the last product tag |
| `python3 scripts/validate-rules.py` | A modeled Rule document changed |
| `python3 scripts/check-findings-contract.py` | A review Skill's prose changed — a Skill that emits findings must cite `specs/findings-list.md` for what a finding carries, not restate the list |
| `python3 scripts/test-roadmap-renderer.py` | The bundled roadmap renderer, its input contract or examples changed |
| `python3 scripts/test-roadmap-eval-evidence.py` | Roadmap live evidence export or provenance handling changed; no model calls |
| `python3 scripts/test-roadmap-conversations.py` | Roadmap structure/population workflow, conversation fixtures or its evaluator changed; offline replay only |
| `python3 scripts/test-roadmap-platform.py` | Remote roadmap integrity, platform adapter, authority migration or captured-delivery fixtures changed; offline checks only |
| `python3 scripts/test-roadmap-examples.py` | Roadmap example source facts, decisions, snapshots or generated illustrations changed |
| `python3 scripts/test-rule-scenarios.py` | A modeled Rule item changed, or its fixtures did |
| `python3 scripts/test-skills-index.py`, `python3 scripts/test-research-artifacts.py`, `python3 scripts/test-markdown-links.py`, `python3 scripts/test-doc-hygiene.py`, `python3 scripts/test-asset-counts.py`, `python3 scripts/test-cortex-docs.py`, `python3 scripts/test-asset-versions.py`, `python3 scripts/test-validate-rules.py` | The generator or checker they cover changed |
| `python3 scripts/mutation-check.py` | A checker, its fixtures, or `rules/task-quality.md` changed |
| `shellcheck --shell=sh --severity=style --enable=add-default-case bin/cortex` | `bin/cortex` changed — it is the only executable this repository ships, and the only code that runs on someone else's machine |
| `npx markdownlint-cli2 "**/*.md" "!.cortex/vendor/**" "!tests/fixtures/**"` | Any markdown change |

`mutation-check.py` is the one that needs explaining. Every other check reports a verdict, and a clean verdict proves nothing on its own — a checker that has stopped looking returns exactly the same thing. This one perturbs what each checker reads and requires the verdict to change: a defect seeded into a checker must turn its fixture test red, an edit to an already-translated document must be blocked by the translation verifier, and two controls must be allowed through, or the verifier is refusing everything rather than catching anything.

A perturbation whose pattern no longer matches its target fails the run rather than being skipped. So a refactor that moves the code a case quotes, or an edit to `rules/task-quality.md`, means updating the case — that coupling is the point. Its predecessor skipped instead, and eleven of its fifteen cases had quietly stopped matching before anyone noticed.

## Releasing

This repository maintains its own [release procedure](docs/guides/releasing.md); consuming projects own their build, artifact delivery and announcement workflows. Generic release Skills and the Release Package contract were withdrawn before 1.0.

## Code of conduct

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Report security issues privately per [SECURITY.md](SECURITY.md) rather than opening a public issue.

## Questions

Open an issue with the `question` label, or browse [the skill index](skills/INDEX.md) to see what already exists.
