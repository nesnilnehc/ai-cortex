---
name: orchestrate-ui-design
description: Coordinate UI experience improvement, interface design, and review. Route requests for advice on an existing interface to an assessment, or select one lead per prototype, implementation, review, or functional-design handoff.
license: MIT
metadata:
  version: "0.2.1"
---

# Orchestrate UI Design

## Purpose and entry

Coordinate advice on an existing interface or the delivery of a new interface
or significant change. Own the decision to reuse or explore, the selection of
one lead for the current deliverable, and the readiness of the handoff.

Choose the entry from the requested result:

- **Lead recommendation only.** When the user asks which skill, tool, or
  workflow to use, select one lead, give the reason and switch condition, and
  return the recommendation.
- **Experience improvement.** When the user asks what to improve in an
  existing interface, use [Assess the current experience](#assess-the-current-experience).
- **Delivery without a formal design handoff.** Select one lead for each
  explicitly requested prototype, implementation, or review deliverable.
  Complete each authorized stage in order, carrying verified artifacts and
  any required selection or approval into the next stage. Satisfy applicable
  project design gates before implementation. End this route when the requested
  results are delivered or their blockers are reported.
  For a small change that preserves the interaction and visual pattern, use
  the project's implementation workflow. Record the design skip in the
  existing handoff when writable, or in the reply.
- **Formal functional design and handoff.** Continue through composition and
  review below when the UI design trigger applies.

## Resolve the work

1. Identify the requested deliverable, target platform and stack, approved
   requirement and design revisions, existing components and tokens, and any
   required canvas or collaboration format. Read the project's agent
   instructions and the [UI design guide](../../docs/guides/ui-design-decisions.md).
2. Apply the [functional design trigger](../../specs/functional-design-modeling.md#534-ui-and-interaction-decisions-once-required).
   Before composing a formal functional design, verify the approved parent
   requirement. If it is missing, identify the prerequisite and continue any
   independent work within scope. For a new interface that can reuse a
   pattern, record the choice and rationale even when a new mockup is
   unnecessary.
3. Preserve platform conventions, the project stack, and settled decisions. An
   approved design settles the visual direction only when it covers the
   requested change. A redesign may reopen the decisions within its
   authorized scope.

## Assess the current experience

Use a suitable project assessment workflow or
[`assess-ui-experience`](../assess-ui-experience/SKILL.md) for design advice.
For a requested redesign, take this step when an unresolved problem could
change the design direction or scope of the work. An approved design that settles
the requested delivery can proceed directly to lead selection. Advice can
proceed without an approved parent requirement.

Use [Check and dispatch the lead](#check-and-dispatch-the-lead) with the user's
concern, target, available evidence, and constraints. When the user asks for
advice only, return the assessment result and preserve its evidence, rationale,
scope, verification criteria and statuses, and open choices. A concise reply
still accounts for each design-principle check the assessment returned.
For authorized delivery, carry the selected recommendation, evidence and
applicable revision, reuse constraints, and checks with their statuses into the
[existing handoff](../../docs/guides/ui-design-decisions.md#hand-off-to-implementation-and-acceptance).
Keep material product choices open for the decision owner. A later deliverable
has its own production lead.

## Select one lead

Classify **this deliverable** before choosing a lead. Match the target
platform and required output format before applying the table. Honor an
explicit lead when it handles that deliverable within scope. Otherwise use
the project's established workflow if it supports the requested operation,
source revision and output, as well as the outstanding decisions and any
required audit. For the remaining gap, use the first matching row.
State the recommendation, the project evidence that makes it fit, and the
condition that would change it. When direct reuse covers the work, recommend
the project workflow with zero visual-design or prototype calls.

| Deliverable | Scenario | Recommended lead | Why | Change the choice when |
| --- | --- | --- | --- | --- |
| Design advice | An existing interface needs improvement and no suitable project assessment workflow covers it | `assess-ui-experience` | It recommends a scoped change with evidence and a verification step | An equivalent project workflow is available or the user only asks which lead to use |
| Functional design | The existing pattern covers the new interface | This workflow using the approved project pattern | Existing components answer the design gap and support consistent interaction | A concrete interaction or visual question remains and a prototype would help answer it |
| Functional design | An unresolved native iOS interaction needs platform guidance | `mobile-ios-design` | The decision depends on native iOS navigation, layout, or interaction conventions | The requested result becomes an editable prototype or SwiftUI code |
| Functional design | An unresolved native Android decision needs Material 3 guidance and the project has adopted the skill | `mobile-android-design` | The decision depends on Material 3 and Android navigation or adaptive layout | The project uses other Android conventions or the requested result becomes code |
| Functional design | Another Web or native interface decision needs review and handoff | This workflow using the project's design system and platform conventions | The functional design owns the user task, key states, and rationale | The user requests a distinct artifact, such as an editable prototype or running code |
| Editable prototype | The requested deliverable is an existing frontend imported into Stitch | `stitch::code-to-design` | It brings the rendered page and existing design rules into the target canvas | The requested result becomes an edited screen or a set of variants |
| Editable prototype | Work must continue on a Figma master or be delivered in Figma | `figma-generate-design` | Designers can reuse the library and continue editing the same file | The required canvas or design source changes |
| Editable prototype | The requested deliverable is a new or edited Stitch screen or editable Stitch variants | `stitch::generate-design` | It produces the requested screen or alternatives in the required canvas | The required canvas or requested deliverable changes |
| Editable prototype | The deliverable is a versioned `.pen` file | The project's Pencil workflow | The design stays editable in the same format and can be versioned alongside the code | The project designates another format |
| Editable prototype | A different editable canvas or format is required | The project's workflow for that format | It meets the handoff requirement in the format the team can edit | Another format becomes acceptable |
| Editable prototype | No specific canvas is required and the project already has a suitable prototype workflow | The project's established prototype workflow | It delivers the requested artifact with tools and formats the team already uses | The required capability or format changes |
| Editable prototype | No specific canvas or suitable project workflow is available and a local prototype meets the editing, interaction, and collaboration needs | A local prototype in the project | It provides the necessary evidence with the fewest new dependencies | The task requires a capability or format the local prototype cannot provide |
| Editable prototype | Editable variants are needed, and neither an established workflow nor a local prototype covers the need | `stitch::generate-design` | One canvas can hold editable alternatives for comparison | A suitable local option becomes available, the required format changes, or Stitch is unavailable |
| Running code | Explicitly convert or synchronize an approved Stitch screen into React | `stitch::react-components` | It uses the selected screen as the conversion source and preserves its revision in the handoff | The task becomes ordinary implementation or uses a different target stack |
| Running code | A marketing site, landing page, or portfolio needs both a visual decision and implementation, and either the user names `design-taste-frontend` or the redesign requires a preservation audit of brand, content, navigation, or SEO | `design-taste-frontend` | It reads the audience and brand brief to choose a direction and audits existing assets before a preservation-focused redesign | An approved design covers the change, or the task moves to a dashboard, data table, or multi-step application flow |
| Running code | The deliverable is SwiftUI code | `swiftui-expert-skill` | It matches the implementation stack and its state and layout concerns | The task becomes native interaction design or the stack changes |
| Running code | An approved design or existing component pattern covers the work | The project's existing implementation workflow | The code can follow the approved interactions and reuse working components | The work reopens an authorized design decision or explicitly requires a design-to-code conversion |
| Running code | Other Web work also needs a visual direction | `frontend-design` | One skill can establish the visual direction and implement it in the project's Web stack | A compatible specialist is explicitly chosen, a public marketing site, landing page, or portfolio needs a preservation audit, or an approved design settles the visual direction |
| Running code | Other stack or ordinary code-only change | The project's established implementation workflow | It matches the existing runtime and component conventions | The requested work includes an open design decision |
| Review findings | The artifact is a functional design | `review-functional-design` | It evaluates user workflows, states, permissions, and acceptance traceability | The artifact under review changes |
| Review findings | The artifact is a technical design | `review-technical-design` | It evaluates technical boundaries, contracts, and verification | The artifact under review changes |
| Review findings | The request is an interface or accessibility review of implemented Web UI | `web-design-guidelines` | It targets interface code and user-facing behavior | The request changes to the full engineering gate or to a different platform |
| Review findings | Other implemented code or a full engineering gate | The project's existing review workflow | It applies the project's platform and engineering checks | The requested review scope narrows to an applicable specialist check |

Keep one active design lead for each deliverable. A flowchart, bitmap asset,
research result, or review finding may support that lead. When the requested
work spans a prototype and implementation, carry forward the selected
prototype revision and reuse constraints. For a request to deliver Stitch
variants from an existing frontend, generation is the lead and import is a
preparation step. When the user requests the imported screen as a separate
deliverable, choose its own lead, then use that screen as the source for
generation.

### Check and dispatch the lead

Use these steps for execution. In lead-recommendation-only mode, describe any
unverified prerequisite and return the recommendation.

1. For AI Cortex delegation, locate the local entry in the
   [skill index](../../skills/INDEX.md) and read its instructions. For an
   external skill, verify that the reviewed local copy and its pin are
   recorded under the [external skill policy](../../CONTRIBUTING.md#externally-derived-skills)
   and [source registry](../../skills/SOURCES.yaml). A named candidate without
   that evidence remains a recommendation.
2. For an available skill or project workflow, discover the host capabilities
   for the required operation, such as reading the master, creating editable
   variants, or exporting the result. Check the target workspace, output
   format, and [authorization for external actions and disclosures](../../AGENTS.md#external-resources-and-links).
3. Carry the decision to resolve, project constraints, source revision, and
   required output to the selected lead. Check that the result meets the
   requested output. Record any returned artifact and revision. Advice may be
   delivered in the reply. Report the intended lead and actual calls distinctly.

If an optional lead is unavailable, apply the same selection order to the
remaining eligible workflows. A required format may use another authorized
workflow that can produce that exact format, provided the user has not
required a particular lead. If the required lead, workspace, or format is
unavailable, name the blocker and continue independent work in scope. Accept
a supplied artifact when it satisfies the intended handoff.

If a call that could write fails, times out, or returns an unverified format or
revision, check the target for a partial or completed write before retrying or
switching leads. Verify each dependent result in its required form, including
the revision of any artifact. If a dependency cannot be verified within scope,
report the gap and continue only independent work.

## Compose, review, and hand off

1. If a prototype is needed, use a suitable supplied asset or select and
   dispatch one lead for that deliverable. Scope alternatives to the actual
   decision and compare them against the same user tasks and acceptance
   criteria. For a choice reserved for the product or business owner,
   present the alternatives and their effect on the user journey or
   acceptance. Keep the decision pending until the owner resolves it.
2. Use the [functional design spec](../../specs/functional-design-modeling.md)
   to select the document to review. Reuse the approved revision as it is
   when it covers every decision in scope. For new decisions, update the
   active writable draft or create one at the authorized path. Preserve
   approved and superseded snapshots using the project's successor process.
   When there is no authorized file destination, return draft content for
   review. Record new decisions in the draft, including the selected pattern
   or asset revision, reuse constraints, key states and recovery, and links
   to numbered acceptance criteria. Keep the mockup as a separate,
   versioned asset.
3. Reuse a passing review that still applies to the same unchanged revision
   and scope. Otherwise, call
   [`review-functional-design`](../../skills/review-functional-design/SKILL.md)
   against the actual artifact and the
   [quality rule](../../rules/functional-design-quality.md). If the task
   authorizes edits, make one targeted correction batch by default based on
   the findings and existing evidence, then review the revised artifact.
   Carry any unresolved findings or decisions into the handoff. If the
   required review could not run, report it as pending.
4. Report the reviewed functional-design path and revision or the reviewed
   draft content. Include the selected pattern or asset revision, recommended
   lead and rationale, actual calls, review result, and next owner or blocker.
   Treat zero findings as review evidence. A draft is ready for approval when
   the required review passes and material decisions are resolved. Hand the
   version to
   [technical design](../../specs/technical-design-modeling.md) once a
   passing review and the project's business and product approval both apply
   to it, with any material decisions resolved.

## Self-check

- Every current deliverable has one recommended lead, with a reason and an
  observable condition for switching.
- Advice replies and delivery handoffs preserve evidence, rationale, checks and
  their statuses, and unresolved choices from the assessment.
- A reusable pattern or approved design is carried forward with its constraints.
- The recommendation is distinguishable from actual tool or skill execution.
- Each dispatched lead receives the necessary inputs and returns a verifiable
  result in the requested form, or the handoff identifies the gap.
- The handoff names the reviewed revision and reports review and approval as
  distinct facts.
