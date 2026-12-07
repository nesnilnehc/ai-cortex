---
name: capture-work-items
description: Capture requirements, bugs, or issues from free-form input into structured, persistent artifacts. Use when user wants to record a work item quickly without deep validation.
version: 3.0.0
license: MIT
---

# Skill: Capture Work Items

## Purpose

Capture a requirement, bug, or issue from free-form input and turn it into a structured, persistent artifact. It gives a fast structured record without the deep validation that `review-requirements` performs. It keeps the output path aligned with the project's documentation structure (a project documentation template, for instance) and covers governance status tracking.

---

## Core Objective

**Primary goal**: turn the requirement, bug, or issue description the user gives into a structured work item carrying every required field, and persist it to the path agreed for the project.

**Success criteria** (all must be met):

1. ✅ **Type identified**: the work item is classified as a requirement, a bug, or an issue
2. ✅ **Required fields complete**: every required field for that type is filled in from the user's input or grounded project evidence; ask when a field cannot be established
3. ✅ **Status set**: the front-matter starts at `status: captured`
4. ✅ **priority marked unset**: a new work item's frontmatter carries `priority: unset`, waiting for `prioritize-backlog` to apply project policy or assess priorities
5. ✅ **Path detected**: the output path is chosen from the project's documentation structure (see Path Detection)
6. ✅ **Artifact persisted**: the work item is written to the chosen path
7. ✅ **Priority scoring suggested after a bulk capture**: at the end of a bulk capture, count the unscored backlog entries and suggest running `prioritize-backlog` (**never automatically**)

---

## Scope Boundaries

**This skill does**:

- Free-form input → a structured work item
- Single or bulk capture
- Output local Markdown under the path agreed for the project
- The status lifecycle: the initial "captured" only (downstream updates it to "triaged", "in progress", "done", "blocked", "cancelled")

**This skill does not do**:

- Deep validation of a written requirements document → use `review-requirements`; interactive clarification belongs to the requirement-authoring workflow a runtime platform carries (see [docs/requirements-planning/README.md](../../docs/requirements-planning/README.md))
- Design or architecture → carried by the runtime; the artifact shapes are [specs/functional-design-modeling.md](../../specs/functional-design-modeling.md) and [specs/technical-design-modeling.md](../../specs/technical-design-modeling.md)
- Direct API calls to Zentao/GitHub to create issues (an extension point; not needed for v1)

**Handoff point**: once the artifact is persisted and its location is reported, hand off to `review-requirements` where the item needs deeper validation, or to `prioritize-backlog` and `promote-roadmap-items` for planning.

---

## Use Cases

- **Quick backlog entry**: the user says "record this bug" or "add this requirement" — structure it and persist it, with no full analysis.
- **Meeting / email capture**: pull the work items out of meeting notes or email and save them as structured artifacts.
- **Triage intake**: capture items so they can be triaged and ranked later, during milestones or task breakdown.
- **Backlog evidence**: fill the backlog gap an assessment document identified (such as "backlog: weak — no explicit backlog document").

---

## Behavior

### Path Detection

Use the first applicable `backlog-item` path from the caller's `artifact_norms_path`,
`.ai-cortex/artifact-norms.yaml`, or `docs/ARTIFACT_NORMS.md`. If no source supplies a
path, use the fallback below.

| Condition | Output path |
| :--- | :--- |
| `docs/process-management/` exists | `docs/process-management/project-board/backlog/YYYY-MM-DD-<slug>.md` |
| Otherwise | `docs/backlog/YYYY-MM-DD-<slug>.md` |

Use today's date for date placeholders and the kebab-case title for `{slug}` or
`{topic}`. Resolve `{parent_slug}` from `upstream_ref` and `{author}` from the caller
or local Git configuration. Ask about unresolved path placeholders, competing
destinations, or an ambiguous existing item before writing.

### Phase 0: Classify — identify the type

**Announce at the start:** "I am using the capture-work-items skill to record this work item."

Classify the input as:

- **Requirement**: a new need, a feature request, or an enhancement
- **Bug**: a defect, incorrect behaviour, a failure to meet the spec
- **Issue**: a task, an improvement, or a question (the generic work item)

### Phase 1: Extract — identify the fields

Extract the available fields from the input. Required fields by type:

| Type | Required fields |
| :--- | :--- |
| Requirement | Title, problem/need, acceptance criteria |
| Bug | Title, description, steps to reproduce, expected vs actual, severity |
| Issue | Title, description, type (task\|improvement\|question) |

**Optional strategic goal reference**

- Use the strategic goal source declared by the project, or `docs/project-overview/strategic-goals.md` when present.
- Add `strategic_goal_id` to the frontmatter only when the project source verifies the user's selection or clearly supports a single goal.
- If the source is missing or the association is unclear, omit `strategic_goal_id` and continue capturing the item. Mention possible associations in the capture report when useful.

### Phase 2: Prompt — fill in the missing required fields

Fill required fields from explicit input and reliable project evidence. Label any grounded inference in the artifact. Ask for the remaining missing decisions together when possible; do not invent facts or leave required fields blank.

### Phase 3: Persist — write the artifact

1. Resolve the destination using Path Detection above. Create missing directories for a new file.
2. Read the template for the item type and use it to structure the record.
   - [Requirement template](references/requirement-template.md)
   - [Bug template](references/bug-template.md)
   - [Issue template](references/issue-template.md)
3. Write a new record with `status: captured` and `priority: unset`. For a
   project-declared aggregate, add the record in its existing layout and preserve
   other entries. When the caller supplies `upstream_ref`, record it as `parent`
   where the layout supports that field.

### Phase 4: Report

Report the written artifact's path and any remaining uncertainty. Do not commit to version control unless the user explicitly asks.

### Phase 5: Suggest batch scoring (never automatic)

At the end of a capture (single or bulk), run the following **suggest action**:

1. Count entries at `priority: unset` in the resolved backlog layout
2. If that count is ≥ the threshold (default ≥ 3), or this bulk capture held ≥ 2 items, emit the suggestion:
   > "The backlog currently holds N entries with no priority set. Running `prioritize-backlog` to settle them under project policy or assessment is recommended. This skill does not invoke it automatically — the timing is the user's call (full reassessment is a separate explicit request)."
3. **Never invoke** `prioritize-backlog` automatically (capture records the need; priority decisions run on their own planning rhythm)

---

## Input & Output

### Input

- The user's raw description of a requirement, a bug, or an issue
- Optional: project context (the existing "docs/" structure used for path detection)

### Output

A structured work-item record in the project's Markdown layout, with YAML
frontmatter for a file-per-item backlog.

### Status Lifecycle

This skill only sets "status: captured". Downstream processes (milestones, promotion into iteration tasks, run checkpoints) may update it to "triaged", "in progress", "done", "blocked", or "cancelled".

---

## Restrictions

### Hard Boundaries

- **Do not skip a required field**: where a required field cannot be grounded, ask the user. Do not leave it blank.
- **Do not invoke prioritize-backlog automatically**: at the end of a capture, only suggest it and let the user decide when to score the batch (policy application can handle a single item; framework assessment benefits from comparison).
- **No diagnostic flow**: Do not run diagnostic states (RA0–RA5). Where the input is very vague, the suggestion is to capture first, then go deeper on clarification once the intent is confirmed.
- **Resolve the path before writing**: avoid overwriting unrelated content; ask when the target remains unclear.
- **Paths follow the project structure**: use the path detection rules; do not hard-code a single path.

### Skill Boundaries (avoid overlap)

**Do not do these** (other skills handle them):

- **Deep requirement validation**: diagnostic states, problem articulation, scope boundaries → use `review-requirements`
- **Design and architecture**: solutions, alternatives, trade-offs → carried by the runtime, to the shapes in [specs/functional-design-modeling.md](../../specs/functional-design-modeling.md) and [specs/technical-design-modeling.md](../../specs/technical-design-modeling.md)
- **Task breakdown**: epic/task breakdown, refining acceptance criteria → use process management or the implementation plan

**When to stop and hand off**:

- The user says "this needs more analysis" → hand off to `review-requirements`
- The user says "design this" → hand off to the runtime's design workflow
- The artifact is persisted and reported → the handoff is complete

---

## Self-Check

### Core Success Criteria (all must be met)

- [ ] **Type identified**: the work item is a requirement, a bug, or an issue
- [ ] **Required fields filled in**: every required field is explicit or grounded in project evidence
- [ ] **priority is unset**: the frontmatter carries `priority: unset`
- [ ] **Status set**: "status: captured" sits in the front-matter
- [ ] **Path detected**: the output path follows the path detection rules
- [ ] **Artifact persisted**: the file is written to the chosen path
- [ ] **Batch scoring suggested**: in a bulk scenario, running `prioritize-backlog` was put to the user (and not run automatically)

### Process Quality Checks

- [ ] **Questions kept focused**: only decisions that evidence could not resolve were put to the user
- [ ] **Optional goal reference**: any recorded `strategic_goal_id` resolves to a goal in the project source, and capture proceeds when the reference is unavailable
- [ ] **No solution language in the requirement**: the problem/need describes the problem, not the implementation
- [ ] **Destination**: the project path and existing layout were followed, or the dated fallback was used

### Acceptance Test

Capture is complete when the chosen destination contains a readable record with the
required fields for its type and the initial capture values. Resolve any missing
required field through Phase 2. An optional goal link can be resolved after capture.

---

## Examples

### Example 1: Bug capture

**User**: "When I use special characters in the password field, the login page returns a 500."

**Agent announces**: "I am using the capture-work-items skill to record this work item."

**Classify**: classified as a bug.

**Extract**: the title and the description are there; steps to reproduce, expected vs actual, and severity are missing.

**Prompt** (one at a time):

Agent: "What are the exact steps to reproduce this?"

User: "1. Go to /login 2. Enter any username 3. Enter a password containing @ or # 4. Click "Log in""

Agent: "How does what you expected differ from what actually happened?"

User: "Expected: a normal login, or a validation error. Actual: a 500 internal server error."

Agent: "What severity would you assign: critical, major, or minor?"

User: "Major."

**Persist**: `docs/process-management/` exists. The project has no strategic goal source. Save the bug as `captured` at `docs/process-management/project-board/backlog/2026-03-06-login-500-special-chars.md` and omit `strategic_goal_id`.

**Confirm**: "Written. Would you like to adjust anything, or hand it to triage?"

### Example 2: Requirement capture — vague input

**User**: "We need better error messages."

**Agent announces**: "I am using the capture-work-items skill to record this work item."

**Classify**: classified as a requirement (it could be an issue; the agent picks requirement as the default for a "need").

**Extract**: the title can be derived ("better error messages"); the problem/need and the acceptance criteria are missing.

**Prompt**:

Agent: "Who runs into this problem? What exactly is wrong with the current error messages?"

User: "Our API users get a generic 'something went wrong' with nothing actionable in it."

Agent: "What would 'done' look like — at least one concrete acceptance criterion?"

User: "An error response should include a code (ERR_001, for example) and a short human-readable message explaining what went wrong."

**Persist**: path detected — `docs/process-management/` does not exist. Write to "docs/backlog/2026-03-06-better-error-messages.md".

**Handoff suggestion**: "This could benefit from the deeper validation in review-requirements. Carry on with capture alone, or hand off for the full analysis?"

User: "Capture only, for now."

**Confirm**: "Written. Hand it to triage when you are ready."

### Example 3: Issue capture — edge case (several items in one message)

**User**: "Two things: 1) update the README install section. 2) add CONTRIBUTING.md."

**Agent announces**: "I am using the capture-work-items skill. I see two separate work items. I will capture them one at a time."

**Item 1** — type: issue (task). Title: "update the README install section". Description: from the context. Persisted as "2026-03-06-update-readme-install.md".

**Item 2** — type: issue (task). Title: "add CONTRIBUTING.md". Description: from the context. Persisted as "2026-03-06-add-contributing.md".

**Confirm**: "Both items are captured. Review and adjust them if you need to."

## Deliverable language

Before writing roadmap-chain deliverables, apply the [language contract](../../specs/roadmap-modeling.md#57-deliverable-language-schema-15).
Read the user instruction, consuming-project policy and existing artifact first;
retain a settled choice across handoffs. For a new artifact infer only from consistent
reader/document evidence; ask only unresolved gaps or winning-level conflicts.
Conversation language and English templates alone do not select artifact language.
Record the choice and source in existing norms/planning decisions; no new mandatory
configuration. Localize all new prose and display labels consistently while preserving
IDs, machine fields, canonical enums, source links and historical originals.

For roadmap intake, carry this choice into new work-item prose; preserve the
requirement schema and frontmatter lifecycle values. Existing source records retain
their own applicable policy and are not translated merely for a roadmap refresh.

Self-check: language evidence and retained choice are explicit; all new display prose
is consistent, machine contracts are unchanged, and unavailable checks are reported.
