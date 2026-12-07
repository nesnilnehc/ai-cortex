# Promote Roadmap Items

Promotes prioritized requirements and defects into the roadmap's Now / Next / Later slots using settled priorities and dependency readiness. It includes verified strategic goal links when available.

## Purpose

It reads the prioritized backlog and current roadmap, proposes tier changes, and updates the roadmap and supported planning fields after the user confirms each decision. It preserves approval status. If strategic evidence is missing, it holds only decisions that require it and proceeds with supported candidates.

Compare under the existing policy and settled same-level decisions, not another
scoring scheme. Check the deliverable needed for the next step; verified independent
work may proceed before a later dependency is available. Missing evidence is not a
readiness pass. Default tier advice and explicit project constraints remain intact.

## When to use

- **Items completed**: after the previous batch of Now-tier items is done
- **Strategy refresh**: after the strategic goals or priorities change
- **Filling a large gap**: a large governance gap reported by `plan-next` reaches promotion once it has been captured and prioritized
- **Planning on demand**: started by the user, not bound to a fixed cycle

## Inputs

- `docs/process-management/roadmap.md`
- Backlog items whose priority is already set
- Strategic goal evidence, when available or required by a specific decision

## Outputs

- A decision table in the conversation (promotions plus demotions)
- An updated `roadmap.md`
- Updated project-defined planning fields, where supported; source approval status stays unchanged

## Install

Handled centrally by the canonical AI Cortex install; see the repository root [README](../../README.md#-install-and-use).

## Related skills

- `prioritize-backlog` — upstream: supplies backlog items whose priority is already set
- `define-roadmap` — upstream structural dependency: defines the roadmap structure and promotion criteria
- `design-strategic-goals` supplies strategic goals when needed for planning
- `capture-work-items` records missing requirement or defect sources before promotion
- `plan-next` — signal source: a large gap reaches Now via capture-work-items → prioritize-backlog → this skill

## Full definition

See [SKILL.md](./SKILL.md).

Roadmap rows contain requirements and defects only. Task-only changes stay in source
task lists unless they change the parent outcome, status or key blocker.

## Finished example

[Filled placement decisions](../define-roadmap/references/service-desk/placement-decisions.md).

Material planning changes are recorded in separate history linked from the main roadmap’s References section under the [revision contract](../../specs/roadmap-modeling.md#54-revision-records). Regeneration and archive cleanup preserve earlier decisions.

Optional iteration views and one-main-plus-detail layouts follow the
[Roadmap Spec](../../specs/roadmap-modeling.md#reading-order-and-document-boundaries).
Iteration boundaries do not prove acceptance or release; linked/generated summaries
retain one editable source per fact. See the skill for maintenance/review ownership.

Scenario-based intake and retention follow the
[selection contract](../../specs/roadmap-modeling.md#56-context-recommendations-and-retained-selection-schema-14):
read evidence first, ask only material gaps, recommend with reasons and reuse the
settled combination during maintenance. Legacy and custom choices remain valid.
