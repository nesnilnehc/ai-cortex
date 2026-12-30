---
name: assess-ui-experience
description: Assess an existing interface when a user is unhappy with how a feature, screen, or product looks or works and wants advice on what to change and why. Return a read-only recommendation grounded in the tasks and evidence in scope.
license: MIT
metadata:
  version: "1.1.0"
---

# Assess UI Experience

Use the user's concern, a locatable interface, and available project evidence to
recommend an improvement. A formal requirement or design system is optional. The
result is advice. Leave prototypes, implementation, and approval to the workflow
the user authorizes for those results.

## Design principles

- **Consistency.** Use the same terms, meanings, and feedback for equivalent
  actions and states. Use native patterns when the interface spans platforms.
  Compare the affected flows for matching labels and expected behavior.
- **Economy.** Reduce the work people need to complete or recover a task. Reuse
  suitable components and patterns to reduce maintenance. Compare the steps,
  waiting, rework, or variants that the decision could change.
- **Simplicity.** Make the current task, essential information, and next action
  easy to identify. Keep secondary actions discoverable when needed. Check
  whether people can identify the next step and find a relevant secondary action
  without prompting.

Use the project's design principles and constraints to resolve trade-offs.
When these principles compete, protect the core task and accessibility, then
explain which improvement matters most in the user's context. For example,
putting a frequent action in overflow can clarify a crowded toolbar while
adding work to the main task.

## Establish what needs to improve

1. Identify who is affected, what they are trying to do or what visual quality
   they want to improve, and which screens or flows are in scope. Use the
   project's accessible materials to resolve ambiguity. If the target cannot be
   identified, ask for the screen, flow, or artifact needed to identify it.
2. Inspect the current experience and relevant project constraints. Use an
   available, authorized way to inspect a running flow without changing user or
   project data. Stop before a control that might write to that data. Where the
   flow is unavailable or stops there, use an existing recording, screenshots,
   approved designs, feedback, or local code and tests. Inspect relevant product
   principles and shared components for context. Name what each source
   establishes. A screenshot shows visible content and hierarchy. Behavior
   inferred from it and explanations of feedback remain hypotheses until checked.
   When platform behavior or the fit of an external example could change the
   recommendation, see [Decide from existing assets first](../../docs/guides/ui-design-decisions.md#decide-from-existing-assets-first)
   for guidance on comparing options for the same task.
3. Tie each material issue to the task or visual goal it affects. Apply the
   three principles to the observed design decision. If you propose an additional
   product principle, label it as a proposal. Show how the decision is expressed
   in wording, components, layout, or feedback. Preserve relevant task behavior
   and accessibility or platform constraints.

## Recommend and verify

- **Local issue.** Recommend an adjustment within the existing design language
  if it addresses the evidence. Explain why keeping the current design is
  preferable when it already serves the task and the reported problem lies
  elsewhere.
- **Shared issue.** Recommend changing a shared pattern or exploring a broader
  direction when evidence across flows points to a common cause, or when the
  user explicitly asks to revisit that direction. State which flows benefit,
  what current behavior each option needs to preserve, and any product choice
  still open. Compare alternatives against the same task or visual goal when
  they offer meaningfully different outcomes.
- **Limited evidence.** Give a provisional recommendation when the available
  evidence supports one. If it does not support a choice, report the usable
  observations and the smallest missing observation needed to make one. Keep
  the scope within the evidence.

Return the scope, material observations and hypotheses, the preferred change
and its rationale, relevant constraints, and verification criteria. For each
principle, state what the decision changes or preserves and how to check it. If
a principle has no material effect, explain why within the assessed scope.
Name any open choice or evidence gap that could change the recommendation.

Use the same goal and relevant context when comparing the current and proposed
designs. Check appearance for visual changes as well as any affected task.
Tie verification results to the version and evidence actually checked. Mark
unrun and inconclusive checks as pending. When the recommendation moves into
delivery, carry the rationale and checks into the existing
[handoff and acceptance](../../docs/guides/ui-design-decisions.md#hand-off-to-implementation-and-acceptance).

## Example

A notes screen labels its primary action `On-device AI`. User feedback says
people cannot find how to organize a note, and an interaction trace shows that
the action opens organization options. Recommend `Organize note` as the visible
action and surface processing-location information where it informs a choice.
For consistency, compare the label with other entry points for the same action.
For economy, confirm it still opens the existing options sheet in one action.
For simplicity, ask people to find the entry without a hint and locate the
processing information when needed. Keep the recommendation local unless other
flows show the same naming problem.

## Self-check

- Each recommendation can be traced to an observation, reported feedback, or a
  labeled hypothesis.
- Its scope matches the affected tasks and available evidence.
- Each principle has an observable check or a scope-specific reason that it
  has no material effect. The rationale explains any material trade-off.
- Reported outcomes cite evidence from the checked version. Proposed checks
  remain pending until executed.
