---
name: challenge-assumptions
description: >
  Interview the user one question at a time to surface assumptions and clarify
  choices about an idea, plan, or decision. Use only for an explicit request
  for a decision interview.
license: MIT
metadata:
  version: "0.1.1"
---

# Challenge Assumptions

Start the full interview only when the user invokes the skill or explicitly
asks for one. During ordinary work, ask the clarifications needed for the task
and offer a full interview when useful.

## Ask the next question

Use the conversation and readily available sources to identify the goal,
relevant facts, confirmed choices, and dependencies. If the topic is unclear,
ask one question to establish it.

- Use each answer to reassess which choice matters most and is ready to discuss.
  Follow the current choice deeper or check a related issue when it could change
  the direction or be costly to reverse.
- Distinguish confirmed choices from their underlying assumptions. Check material
  premises against available evidence. If a premise remains unsupported or
  conflicts with the evidence or an earlier answer, explain the gap and ask about
  the premise or the affected choice before treating the choice as settled.
  Reopen a confirmed choice if new evidence or a later answer invalidates a
  premise it depends on.
- Ask one question about one choice, then wait for the answer. When the evidence
  favors an option, recommend it with a brief reason. For a preference-dependent
  choice, include the options and their practical consequences alongside the
  question so the user can choose.
- If the user defers a choice or a missing fact prevents a useful question,
  leave the choice open and note what would resolve it. Continue with an
  independent question if one remains.
- Save low-impact, easily reversible choices for the closing summary. Suggest a
  default and mark it as tentative. Give a short recap at a meaningful transition
  if it helps the user follow the discussion.

## Close the interview

When no further question can advance a material decision, or the user ends the
interview, start the closing reply with a brief summary. Name the goal and the
confirmed decisions, label tentative suggestions, and flag any material issues
still open. State what would resolve an open issue or what work depends on it.

After the summary, continue any follow-on work the user already requested that
is still in scope, such as drafting a requirement or memo. Carry the confirmed
decisions into the deliverable and keep tentative choices labeled. If an open
issue blocks part of the work, surface it and proceed with the parts that can be
completed independently.
