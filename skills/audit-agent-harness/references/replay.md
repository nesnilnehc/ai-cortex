# Local replay guide

Use the [audit runner](../scripts/audit.py) from the installed skill directory.
The runner requires Python 3.11 or later, Git, and the selected clients on
`PATH`. Use a trusted working directory and absolute paths for the fixture,
plan and new report directory. The examples use shell variables for those
paths. Set `skill` to the directory containing this skill's `SKILL.md`.

## Fixture

Create two sibling directories, `workspace/` and `home/`, under a new private
fixture root. Keep the fixture within 4,096 entries and 64 MiB of file content.
Use a minimal, sanitized copy of a project and the configuration
needed for its tasks. Keep the plan and output outside the fixture.

| Candidate | Supported path relative to fixture |
| --- | --- |
| Shared skills | `workspace/.agents/skills/<name>/`, `home/.agents/skills/<name>/` |
| Codex skills | `home/.codex/skills/<name>/` |
| Antigravity skills | `workspace/.agent/skills/<name>/`, `home/.gemini/config/skills/<name>/`, `home/.gemini/skills/<name>/`, `home/.gemini/antigravity-cli/skills/<name>/` |
| Shared instructions | `workspace/AGENTS.md` |
| Codex instructions | `workspace/AGENTS.override.md`, `home/.codex/AGENTS.md` or `home/.codex/AGENTS.override.md` |
| Antigravity instructions | `workspace/GEMINI.md`, `home/.gemini/AGENTS.md`, `home/.gemini/GEMINI.md` |
| Codex MCP | `home/.codex/config.toml` with ordinary `[mcp_servers.name]` tables |
| Antigravity MCP | `home/.gemini/config/mcp_config.json` or `workspace/.agents/mcp_config.json` with a `mcpServers` object |

The runner works at the fixture workspace root. It accepts direct skill
directories with a plain, matching frontmatter name. It rejects symlinks,
duplicate skill names per client, competing instruction files and skill
manifests. Resolve manifest entries and linked skills to their effective
copies first. Keep a mapping to the originals. If flattening changes
precedence, dependencies or the behavior under test, exclude that target
and explain the limitation. Treat nested instructions, plugins, rules,
hooks and custom search paths as potential confounders.

Do not copy a home directory, repository history, tokens, login state,
session logs or production MCP credentials. A temporary directory separates
files but is not an operating-system security boundary. Inspect all commands,
imports, paths and service endpoints. Use only approved, read-only task
inputs and trusted local services. Do not let a service write outside the
trial or share mutable state across runs. The runner rejects `.env` and
`.env.*` files. Inspect other files for secrets before copying them.

## Inventory and plan

List supported candidates and potential consumers without starting a model.

```sh
python3 "$skill/scripts/audit.py" "$fixture"
```

Choose the clients in `models` and set their exact model IDs. Use the same
tasks for each client and condition. Each target has a unique lowercase
ID using letters, digits and hyphens. Reserve `baseline` for the original
configuration. Use a directory path for a skill, a file path for an entire
instruction file, inclusive one-based `lines` for a smaller instruction
change, or a config file and a `server` name for one MCP entry.

The following example assumes a fixture with a report skill, an instruction
on line 4, and a Codex docs service. Replace the example models, tasks,
coverage and expected values with verified local inputs. Each prompt asks
for a bare JSON object. Score an independently known outcome, such as the
correct classification or an extracted value. Do not reveal the expected
answer in the prompt.

```json
{
  "models": {
    "codex": "your-codex-model-id",
    "antigravity": "your-antigravity-model-id"
  },
  "repetitions": 2,
  "targets": {
    "summary": {"path": "workspace/.agents/skills/summary"},
    "priority": {"path": "workspace/AGENTS.md", "lines": [4, 4]},
    "docs": {"path": "home/.codex/config.toml", "server": "docs"}
  },
  "cases": [
    {
      "id": "incident",
      "prompt": "Classify incident.txt under the project policy. Return only a JSON object with the field priority.",
      "expected": {"priority": "high"},
      "covers": ["summary", "priority"]
    },
    {
      "id": "release",
      "prompt": "Look up the current release in the approved local documentation. Return only a JSON object with the field version.",
      "expected": {"version": "2.1"},
      "covers": ["docs"]
    }
  ]
}
```

Give each client an equivalent way to perform each baseline task. For
example, if only Codex has a docs service, supply Antigravity with the
same approved source through its own configuration. Separate client plans
when the tasks cannot be made comparable. Keep the shared edit withheld
until both have valid evidence for the same source.

The runner compares parsed JSON objects with sorted keys. A valid but
different answer is a mismatch. Invalid JSON, timeouts and failed processes
are execution failures. Use `covers` only for cases that can expose the
loss of the named behavior. All cases run for each condition, even when
a case covers another target. Missing coverage prevents a removal proposal.

## Preflight and live execution

Validate the plan, inspect local CLI versions and check that each targeted
MCP server disappears from the enabled list while its peers stay available.
The preflight uses disposable copies and makes no model calls.

```sh
python3 "$skill/scripts/audit.py" "$fixture" --plan "$plan"
```

The maximum session count is the number of cases times repetitions times
the sum, across clients, of one baseline plus each applicable target.
The example has 28 sessions. Repetitions default to two and may be set
from two to ten. A failed baseline stops that client's removal trials.
The runner rejects plans above 512 sessions before replay. Split larger
audits into smaller plans, preserving coverage and a fresh baseline in each.

For an authorized live run, supply the selected client's supported API
credential through the environment. The runner forwards only
`CODEX_API_KEY` to Codex or `GEMINI_API_KEY` to Antigravity, along with
the executable path and isolated home settings. Never put secrets in the
plan or command line. If the isolated client cannot authenticate, report
the limitation. Do not copy live credentials into the fixture.

```sh
python3 "$skill/scripts/audit.py" "$fixture" --plan "$plan" --run "$output"
```

Codex uses `exec` with a read-only sandbox, ephemeral sessions and a final
message file. Antigravity uses `agy` in print mode with `--no-server`,
`--sandbox` and plan mode. A client that cannot run a task with these
permissions needs a different test setup. Do not relax permissions to
turn a failure into a pass.

## Review

The runner publishes the report directory only after every proposed patch
passes `git apply --check`. Use a new directory under an existing parent.
Read `report.json` for client versions, models, plan digest, coverage,
individual case results, decisions and patch paths. Keep the plan private
for reproducibility. Compare the local source with the audited copy before
accepting any proposal. A patch can contain original configuration text.

Each patch is independent and uses `before/` and `after/` prefixes. Verify
it from the fixture root with `git apply --check -p2`. For a matching real
workspace or home root use `-p3` to remove the scope prefix as well.

```sh
git -C "$fixture" apply --check -p2 "$output/priority.patch"
git -C "$project" apply --check -p3 "$output/priority.patch"
```

Check the target path, source bytes and consumer list before using a patch.
For a materialized alias or generated fixture, prepare an equivalent
source-level diff instead of applying the fixture patch directly. Never
apply a patch to a symbolic link or a different version of the source.
