---
name: assess-ui-experience
description: Assess an existing interface when a user is unhappy with how a feature, screen, or product looks or works and wants advice on what to change and why. Return a read-only recommendation grounded in the tasks and evidence in scope.
license: MIT
metadata:
  version: "0.1.0"
---

# Assess UI Experience

Use the user's concern, a locatable interface, and available project evidence to
recommend an improvement. A formal requirement or design system is optional. The
result is advice. Leave prototypes, implementation, and approval to the workflow
the user authorizes for those results.

## Establish what needs to improve

1. Identify who is affected, what they are trying to do or what visual quality
   they want to improve, and which screens or flows are in scope. Use the
   project's accessible materials to resolve ambiguity. If the target cannot be
   identified, ask for the screen, flow, or artifact needed to identify it.
2. Inspect the current experience and relevant project constraints. Prefer a
   running flow for behavior when access permits. Use screenshots, approved
   designs, product principles, shared components, feedback, or code as evidence
   for what each can show. Name the source or observed state. A screenshot
   supports observations about visible content and hierarchy. Treat behavior
   inferred from it, and causal explanations of feedback, as hypotheses until
   checked. State what the available evidence could not establish.
3. Tie each material issue to the task or visual goal it affects. Use the
   project's design principles to explain which experience to protect in a
   trade-off. If none is documented, label any principle you propose for this
   decision. Show how the project can express it through its design language,
   such as the wording, component, layout, or feedback. Preserve the task
   behavior and accessibility or platform constraints relevant to the change.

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
  evidence supports one. Name the smallest observation that could change the
  recommendation. A single symptom does not establish a system-wide cause.

Return the scope, material observations and hypotheses, the preferred change
and its rationale, relevant constraints, and a practical verification step.
State any open choice or evidence gap that could change the recommendation.
Describe a check that can distinguish the proposed result from the current
experience. For a task, use the same goal and relevant context for both. For a
visual change, check the relevant appearance in addition to any affected task.

## Example

A notes screen labels its primary action `On-device AI`. User feedback says
people cannot find how to organize a note, and an interaction trace shows that
the action opens organization options. Recommend `Organize note` as the visible
action and surface processing-location information where it informs a choice.
Preserve the options sheet. Check whether users can find the entry without a
hint and still find the processing information when they need it. Keep the
recommendation local unless other flows show the same naming problem.

## Self-check

- Each recommendation can be traced to an observation, reported feedback, or a
  labeled hypothesis.
- Its scope matches the affected tasks and available evidence.
- The rationale explains the expected improvement and what to preserve.
- The proposed check can reveal whether the expected improvement occurred.
