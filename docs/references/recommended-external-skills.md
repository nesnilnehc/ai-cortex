---
artifact_type: reference
created_by: ai-cortex
lifecycle: living
created_at: 2026-12-04
status: active
---

# Recommended external skills

Install the original version of any skill you need using the upstream instructions for your agent. Use that same channel to update or remove it. Use `cortex` to manage the assets shipped with AI Cortex.

| Skill | Use it for | Install | Update |
| --- | --- | --- | --- |
| [`eli5`](https://github.com/anthropics/claude-plugins-community/blob/main/eli5/skills/eli5/SKILL.md) | Explain an unfamiliar topic with pictures and a few words. | In Claude Code, install `eli5` from `claude-community`. Claude Cowork users can use its plugin directory. [Marketplace instructions](https://github.com/anthropics/claude-plugins-community#using-this-marketplace) | Manage updates through Claude's plugin manager. [Claude Code plugin management](https://code.claude.com/docs/en/plugins/install) |
| [`interview-me`](https://github.com/addyosmani/agent-skills/blob/main/skills/interview-me/SKILL.md) | Clarify an idea or decision one question at a time. The skill can also activate for an underspecified request. | Select `interview-me` in the [upstream installation instructions](https://github.com/addyosmani/agent-skills#quick-start). Antigravity users can also use the [built-in `/grill-me`](https://antigravity.google/docs/commands/grill-me). | With the Skills CLI, run `npx skills update interview-me` in the scope where you installed it. [Skills CLI update reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-update) |
| [`ponytail`](https://github.com/dietrichgebert/ponytail) | Make the smallest complete change and avoid unnecessary code. | Choose the upstream installation for your agent, such as the Codex or Claude Code plugin. [Installation instructions](https://github.com/dietrichgebert/ponytail/blob/main/INSTALL.md) | Use your agent's plugin manager for the plugin, or the tool you used to install the standalone skill. |

## Switch from an older AI Cortex installation

1. Update to an AI Cortex version that has retired `eli5`, `ponytail`, and `challenge-assumptions`. Follow the [AI Cortex upgrade instructions](../../README.md#upgrade) for your release channel.
2. Confirm that your agent's skill list no longer shows the AI Cortex copies. The installer prunes broken links it owns. If a same-name skill or plugin is still listed, check which tool installed it before changing it.
3. Install the upstream originals you want to keep. Use `interview-me` in place of `challenge-assumptions` in saved prompts. Open a new agent session and check that it discovers the intended version.
