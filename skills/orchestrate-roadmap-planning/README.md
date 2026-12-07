# Orchestrate Roadmap Planning

Coordinates the atomic skills for the requested roadmap work, including structure, intake, priorities, readiness and placement.

## Purpose

The workflow checks each selected step's prerequisites. If strategic evidence is missing, it reports the gap and continues with work that has independent support. Strategic goal design can be suggested or run when explicitly requested.

Every step carries one of three grades — **required** (runs as soon as its condition matches, cannot be skipped), **default** (can be skipped explicitly), **recommended** (prompts only, never runs on its own). The grade is a mechanical mapping of each atomic skill's existing constraints, not a judgement made by the orchestration layer.

## When to use

- **Existing-project first alignment**: choose `align-existing`: review → necessary structure repair → re-review. Retain decisions and links; do not run strategy/intake/scoring/promotion/archiving merely to satisfy planning preconditions. Source gaps remain explicit.

- **Full planning**: coordinate structure, intake, priorities, dependency analysis and promotion as needed
- **Unsure where it is stuck**: when it is unclear which skill to run now, the health-check step decides
- **Cold start on a new project**: establish the roadmap structure and capture available work, then use the evidence available for each decision

For a single-step operation, call the matching atomic skill directly — `promote-roadmap-items` if you only want promotion, `review-roadmap` if you only want the health check.

## Inputs

- An optional scope hint and any unrecorded raw input
- Governance document paths are discovered automatically, per the project norm

## Outputs

One aggregated report: the result of each step, which steps were skipped and why, the roadmap change list, the priority-ordered tier report, unresolved findings, and next-step suggestions.

## Boundary with the existing orchestration layers

| Skill | Coverage | Relationship |
| :--- | :--- | :--- |
| `plan-next` | Cross-layer diagnosis | This skill does not reimplement its goal-tree walk |
| `orchestrate-governance-step` | Cross-layer, executes 1 suggestion | It can call this skill as one executable action |
| This skill | The roadmap vertical slice only | Must not call back into either of the two above |

## Install

Handled centrally by the canonical AI Cortex install; see the repository root [README](../../README.md#-install-and-use).

## Related skills

The atomic skills it orchestrates: `review-roadmap`, `design-strategic-goals`, `define-roadmap`, `capture-work-items`, `prioritize-backlog`, `map-item-dependencies`, `promote-roadmap-items`, `update-roadmap`, `archive-milestone`.

## Full definition

See [SKILL.md](./SKILL.md).
