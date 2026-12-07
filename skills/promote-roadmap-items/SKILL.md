---
name: promote-roadmap-items
description: Promote prioritized requirements and defects into Now/Next/Later using settled project priorities and dependency readiness; preserve version membership and timing commitments.
version: 5.0.0
license: MIT
---

# Skill: Promote Roadmap Items

## Purpose

Promote priority-set backlog items into the roadmap's Now / Next / Later slots using settled priorities and prerequisite checks. Include verified strategic goal links when available. This skill runs on demand or after a relevant planning change.

---

## Core Objective

**Primary goal**: decide which items are promoted / demoted / held, based on backlog priorities and prerequisite readiness, and update roadmap.md.

**Success criteria** (all of them must hold):

1. ✅ Backlog items with a priority set were read (unset ones skipped)
2. ✅ Current items and eligible backlog items were compared in priority order
3. ✅ Promotion candidates carry priority, dependency readiness, a reason for their proposed tier, and any verified strategic goal link
4. ✅ The user confirmed every promotion / demotion decision
5. ✅ roadmap.md and each item's project-defined planning fields were updated without changing approval status
6. ✅ A priority-ordered tier report was emitted with reasons for held or deferred items

**Acceptance test**: can a reader trace each tier decision to its priority and readiness evidence and see which decisions still need evidence?

---

## Scope Boundaries

**This skill owns**:

- Backlog → Roadmap promotion / demotion decisions
- Ordering candidates by priority and checking prerequisite readiness
- Updating roadmap.md and project-defined planning fields of promoted requirements and defects

**This skill does not own**:

- Creating new backlog items (`capture-work-items`)
- Scoring backlog items (`prioritize-backlog`)
- Defining the roadmap's base structure / milestones (`define-roadmap`)
- Task breakdown (the AgentFabric runtime takes it)
- Requirement capture (`capture-work-items`)

**Handoff point**: pass existing Now-tier records to the runtime for the next authorized design, task breakdown or execution step.

---

## Use Cases

- **Items completed**: previous Now-tier items finished and the next priorities need reassessing
- **Strategy refresh**: after the strategic goals shift, re-assess whether the Now-tier items still fit
- **Filling a large gap**: a large gap reported by `plan-next` reaches the promotion decision after capture + prioritize
- **Planning on demand**: the user starts roadmap planning themselves, tied to no fixed cycle

---

## Behavior

### Stage 0: read the inputs

1. Read `docs/process-management/roadmap.md` (the current Now / Next / Later state) and [roadmap-quality](../../rules/roadmap-quality.md) for row presentation and source status mapping
2. Read requirement and defect records in the backlog and select the items whose `priority` is set (not unset) **and whose `status` is not `declined`** — `declined` is the terminal state for never doing it, written by `prioritize-backlog`, and it takes no part in promotion
3. Read each item's current tier, priority rationale, and prerequisite state
4. For strategic goal references, use the project-declared source or `docs/project-overview/strategic-goals.md` when available

**halt conditions**:

- roadmap.md does not exist → suggest running `define-roadmap` first
- eligible records exist but every one is `priority: unset` → suggest running `prioritize-backlog` first
- no eligible records exist → emit an empty candidate report; do not request scoring or fabricate items

Only requirements and defects are candidates. Resolve task-only inputs to their parent
record and consolidate them; never promote task IDs or task groups as rows. Missing
parent registration is handed to `capture-work-items`. Preserve explicit project
capacity, approval and pause decisions; no default quota is introduced.

### Stage 1: compare the current priority order

Combine current roadmap items with eligible backlog items and compare them by `priority` (P0 > P1 > P2 > P3), regardless of goal grouping.

For equal priorities, consume settled source-backed precedence under the project
policy. Preserve existing order when no such decision changes it. Genuine ties may
remain tied; new tied items use stable ID/path presentation order, never claimed as
business precedence. Missing business precedence matters only when a concrete choice
requires it: obtain that decision under the policy, not a second scoring scheme.

### Stage 2: generate promotion candidates

**Now-tier admission rule**: propose P0/P1 items for Now, P2 for Next, and P3 for Later. These are defaults; an explicit user decision may change the proposed tier, with its reason recorded. Prerequisite checks still apply to every Now candidate. There is no default item-count limit or effort prerequisite; explicit project decisions apply.

The dependency check reads each item's frontmatter `depends_on` (registered by `map-item-dependencies`):

| `depends_on` state | Handling |
| --- | --- |
| `—` (checked, no dependency) | may enter Now |
| required deliverables for the next intended step are verified available | may enter Now; supplying requirements need not be complete |
| a deliverable required for that step is unavailable, even if its supplier is in Now | **must not enter Now** for that step; keep in Next and name the condition |
| a dependency is needed only later and sources establish independent work now | may enter Now for that work; record the later need-by condition without claiming it resolved |
| field missing (never checked) | do not wave it through silently. Prompt for a `map-item-dependencies` run first; when the user insists on continuing, mark it "dependencies unchecked" in the candidate table and leave the risk with the user |

Generate candidates in priority order. Apply the default tier mapping,
next-step prerequisite checks under the [Spec](../../specs/roadmap-modeling.md#prerequisite-readiness),
and declared project criteria. Keep a P0/P1 item whose next step cannot start in
Next and explain the condition; do not lower its priority to justify the deferral.
Unknown evidence remains unchecked, never assumed blocked or ready. Retain existing
execution facts; a proposed deferral is a placement decision, not proof work stopped.

Show a verified goal link when available. If the goal source or mapping is unavailable,
mark the association unverified and continue with supported decisions. If a declared
project criterion or the requested decision requires that evidence, hold only the
affected decision at its current placement and state what evidence would resolve it.

Emit the candidate table:

```markdown
## Promotion candidates

| Goal | Item | Priority | Dependencies | Action | Reason |
| --- | --- | --- | --- | --- | --- |
| Goal 1 | #42 payment optimization | P0 | Checked, none | Later → Now | Highest priority, ready |
| Goal 3 | #17 auth refactor | P1 | Blocked by #12 | Backlog → Next | Prerequisite unresolved |
| Unverified | #23 export timeout fix | P1 | Checked, none | Backlog → Now | Priority and readiness support placement |
```

### Stage 3: demotion / deferral decisions

Check the current Now-tier items:

- if the priority has dropped (a re-score after a strategy change, say) → suggest demoting it to Next or Later
- if a deliverable required for the next intended step is unavailable or project criteria no longer hold → suggest deferring to Next and name the condition. A later dependency alone does not justify deferring source-backed independent work

Emit the demotion suggestions.

### Stage 4: the user confirms each decision

Present the merged list (promotions + demotions) and have the user confirm item by item:

```markdown
## Confirmation list

[ ] #42 promote Later → Now?
[ ] #17 promote Backlog → Now?
[ ] #8 demote Now → Next? (priority dropped)
[ ] ...
```

### Stage 5: persist

Load [roadmap modeling](../../specs/roadmap-modeling.md). Tier movement does not
change version membership, dates or commitments. Refresh tier summaries in selected
views without rescheduling. Version changes go to `update-roadmap`; structural
delivery-group changes go to `define-roadmap`.

For each confirmed decision:

1. Update only the project-defined planning tier field when its contract permits it. Preserve approval/lifecycle `status` such as `draft` or `approved`. If the source has no planning field, roadmap placement alone records the decision; do not invent a new field or convert approval into execution.
2. Update roadmap.md with a concise requirement or defect row: a descriptive title linked to its source, priority, and separate approval and execution status. Surface blockers that affect placement or delivery outside the table. Use one fixed execution label from the quality rule, backed by source evidence; tier movement does not itself change execution state. Keep task progress and acceptance evidence in the source.
3. Record the update date in the roadmap; write `promoted_at` / `demoted_at` only when supported by the project source contract.

### Stage 6: emit the final report

- Counts promoted / demoted / held
- Priority-ordered items by tier, with reasons for held or deferred items
- Missing strategic evidence and any placement decisions that depend on it
- The next authorized step for newly promoted items, with their existing source links

---

## Input and Output

**Inputs** are the roadmap, prioritized backlog and prerequisite evidence. Strategic goal evidence is used when available or when a specific decision requires it.

**Output**: the decision table in chat + the roadmap.md update + the item frontmatter update (project-defined planning fields, if supported; approval status preserved).

---

## Restrictions

### Hard Boundaries

- Do not promote a `priority: unset` item (go through `prioritize-backlog` first)
- Do not promote a `status: declined` item — that terminal state means never doing it, and taking it back in needs the user to lift the terminal state explicitly
- Do not promote a P3 item into Now automatically (P3 goes to Later by default)
- Do not promote an item whose next intended step lacks a required deliverable into Now. Grounded parallel work with a later dependency follows the Spec; unknown evidence is not a pass.
- Do not introduce staffing, effort, quota or item-count gates; preserve explicit project constraints

### Skill boundaries

**Not done here (other skills own it)**:

| Action | Owner |
| --- | --- |
| Creating backlog items | `capture-work-items` |
| Scoring the backlog | `prioritize-backlog` |
| Defining roadmap structure | `define-roadmap` |
| Breaking a Now item into tasks | AgentFabric runtime (outside AI Cortex) |
| Detailed requirement capture | `capture-work-items` |

---

## Anti-Patterns

- ❌ **Do not tie it to a fixed cycle** ("run it every Monday") — this skill is **event-driven** (items completed / priority or strategy change / on demand)
- ❌ **Do not partition priority by goal quotas** — compare candidates across goals in priority order
- ❌ **Do not act on priority-unset items** — settle them under project policy or assessment first
- ❌ **Do not skip the next-step dependency check** — high priority alone is no readiness evidence, and a later need is not automatically a present blocker
- ❌ **Do not change the roadmap structure** (adding a milestone, say) — that is `define-roadmap`'s business

---

## Self-Check

- [ ] The roadmap and backlog were read, and available strategic goal evidence was checked
- [ ] Only backlog items with `priority` set and `status` other than `declined` were handled
- [ ] Current and candidate items were compared in priority order regardless of goal grouping
- [ ] Promotion candidates were generated by priority order, stage criteria, and dependency readiness
- [ ] Now-tier candidates passed the dependency check; items missing `depends_on` were told to run `map-item-dependencies` first, not waved through silently
- [ ] Readiness distinguishes available next-step deliverables, verified parallel work with later conditions and unchecked evidence; same-level precedence follows policy decisions, not a new score
- [ ] No default resource gate was imposed; explicit project decisions were preserved
- [ ] Missing strategic evidence was reported, and only placement decisions that required it were held
- [ ] Only requirement and defect rows were persisted, with separate approval and execution columns; fixed execution labels agree with sources and were not advanced by tier changes
- [ ] The demotion suggestions weigh priority changes and prerequisite readiness
- [ ] The user confirmed item by item; nothing was auto-approved
- [ ] roadmap.md and supported planning fields agree; approval states were not changed by placement
- [ ] The final priority-ordered tier report was emitted

---

## Examples

### Example 1: priorities determine promotion (mainstream case)

**Context**: previous Now items have finished. #42 belongs to Goal 1 and is P0; #17 belongs to Goal 3 and is P1. Both have checked dependencies and are ready. Staffing and effort estimates are absent.

**Flow**:

1. Compare both items across goals in priority order: #42 before #17.
2. Propose both for Now, explaining their priorities and readiness.
3. The user confirms each decision.
4. Update roadmap.md and supported planning fields; preserve the source approval state.
5. Report the resulting priority order and confirmed changes.

**Result**: both items enter Now without resource estimates or goal quotas.

With no goal source, the same priority and readiness evidence supports these proposals.
If the project requires a confirmed goal for #17, hold #17 at its current placement,
report the missing link, and still present #42 for confirmation when its criteria are met.

### Example 2: a priority change causes demotion (edge case)

**Context**: after a strategy refresh, `prioritize-backlog` changes #17 from P1 to P3. A new P0 item #60 depends on an unresolved prerequisite #12.

**Flow**:

1. Read the updated priorities and dependency evidence.
2. Propose demoting #17 from Now to Later because its priority dropped.
3. Propose #60 for Next until #12 is resolved; retain its P0 priority and name the blocker.
4. The user confirms the proposals and the files are updated.

**Result**: tier placement reflects priorities and readiness; neither item is lost.

### Example 3: the required result, not the supplier's whole status

Four fictional P1 candidates share a supplying platform requirement that remains
In progress. Compare their source evidence, without changing the platform's priority:

| Candidate evidence | Proposal |
| --- | --- |
| Its needed interface contract is verified available | Now is eligible even though the platform requirement is unfinished |
| Its next step requires an unavailable test environment | Keep Next; name environment availability as the start condition |
| Source scope permits independent backend work now; design is needed at the midpoint | Now is eligible for that work; keep the later design owner/need-by condition visible |
| The description does not establish what it needs or what can start | Dependencies unchecked; obtain evidence before claiming readiness |

One candidate would receive the same check: dependencies can be outside the current
candidate set. Eligibility changes neither approval nor execution; retain the
user's placement authority and the existing tier defaults.

## Filled deliverable example

[Filled placement decisions](../define-roadmap/references/service-desk/placement-decisions.md). This is a fictional completed output, not a template
or authorization to change the adopting project.

## Phase and milestone contract

Tier promotion applies to requirement/defect entries. Version membership, phase
scope and milestone relations are separate dimensions under the
[Roadmap Spec](../../specs/roadmap-modeling.md). Promotion does not reach an event,
move its date, approve work or create a phase; report related impacts for maintenance.

Self-check: concepts, selected views and linked evidence agree with the source records.

## Revision history maintenance

When an authorized tier decision is applied, retain a revision under the
[revision contract](../../specs/roadmap-modeling.md#54-revision-records). Record the
before/after tier, priority/readiness rationale and affected scope or commitments;
link the confirmed placement decision. Reuse one ID for one batch decision and
preserve existing history when refreshing the roadmap. No-op comparison reports
and repeated renders do not add revisions. Keep unchanged version/time facts.

Self-check: material changes are traceable, retained links resolve, and repeated execution adds no duplicate revision.

## Iteration and document projections

Tier movement does not assign an iteration or change its goal, cadence, scope or
timebox. Refresh affected main/detail tier summaries under their declared source
ownership and reuse the confirmed decision's revision ID. Iteration boundaries are
not promotion criteria by themselves; preserve explicit project readiness decisions.

Self-check: tier projections agree; iteration and version assignments remain unchanged.

## Preserve the chosen combination

Reuse the source-backed primary perspective, enabled views, layout and destination
when refreshing tier summaries. Promotion does not select a new scenario or run an
intake interview. If context suggests another combination, hand the suggestion to
define-roadmap without changing the retained choice or assigning extra delivery scope.

Self-check: tier decisions leave scenario selection and delivery commitments intact.

## Deliverable language

Before writing roadmap-chain deliverables, apply the [language contract](../../specs/roadmap-modeling.md#57-deliverable-language-schema-15).
Read the user instruction, consuming-project policy and existing artifact first;
retain a settled choice across handoffs. For a new artifact infer only from consistent
reader/document evidence; ask only unresolved gaps or winning-level conflicts.
Conversation language and English templates alone do not select artifact language.
Record the choice and source in existing norms/planning decisions; no new mandatory
configuration. Localize all new prose and display labels consistently while preserving
IDs, machine fields, canonical enums, source links and historical originals.

Apply the retained choice to new reports, rationale, tables and diagram labels as
well as refreshed roadmap projections. Preserve existing source-record policies;
this workflow does not authorize bulk translation of unrelated documents.

Self-check: language evidence and retained choice are explicit; all new display prose
is consistent, machine contracts are unchanged, and unavailable checks are reported.
