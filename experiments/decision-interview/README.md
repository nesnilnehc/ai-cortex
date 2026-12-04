# Challenge Assumptions source review

[Challenge Assumptions](https://github.com/nesnilnehc/ai-cortex/blob/3e22f895fda80236fdde5211e5cb59e3da40f05a/skills/challenge-assumptions/SKILL.md) returns a
decision summary that can stand on its own or inform a requested draft. Its
[source review](source-review.json) follows the repository's
[provenance review](../../specs/skill-source-modeling.md#54-reviewed-provenance-presentation-schema-2).

Use this skill when the user explicitly requests a decision interview. It can
apply to ideas, plans, and decisions in any domain. The existing
[product requirement clarification skill](../../skills/clarify-product-requirement/SKILL.md)
handles product intake and the handoff to requirement authoring.

## Method references

Reviewed on 2026-11-30. The skill uses these methods as references and carries
locally written instructions.

- Addy Osmani's `interview-me` informed the single-question pace and the use of
  an intent summary. [Source revision](https://github.com/addyosmani/agent-skills/blob/1d32b886c25d189b6dd6a455e76728bcaefb96b0/skills/interview-me/SKILL.md)
- Matt Pocock's `grilling` informed the order of dependent decisions and the
  distinction between facts the agent can check and decisions for the user. [Source revision](https://github.com/mattpocock/skills/blob/7739eaed7f8f3915437a8def198a6d0d7206dbc7/skills/productivity/grilling/SKILL.md)
- Antigravity's `/grill-me` provided a reference for following each answer with
  one question at a time. [Official documentation](https://antigravity.google/docs/commands/grill-me)
