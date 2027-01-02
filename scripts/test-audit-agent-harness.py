"""Offline integration tests for the audit runner. Only the CLI process is substituted."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/audit-agent-harness/scripts"))
import audit


class AuditTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.fixture = self.root / "fixture"
        self.workspace = self.fixture / "workspace"
        self.home = self.fixture / "home"
        self.skill = self.workspace / ".agents/skills/format"
        self.skill.mkdir(parents=True)
        (self.skill / "SKILL.md").write_text("---\nname: format\ndescription: Format output.\n---\n")
        (self.skill / "example.txt").write_text("example\n")
        (self.workspace / "AGENTS.md").write_text("Keep this.\nUse short names.\nKeep this too.\n")
        self.codex = self.home / ".codex/config.toml"
        self.codex.parent.mkdir(parents=True)
        self.codex.write_text('[mcp_servers.docs]\ncommand = "docs"\n[mcp_servers.docs.env]\nX = "x"\n'
                              '[mcp_servers.other]\ncommand = "other"\n')
        self.agy = self.home / ".gemini/config/mcp_config.json"
        self.agy.parent.mkdir(parents=True)
        self.agy.write_text(json.dumps({"mcpServers": {"docs": {"command": "docs"},
                                                       "other": {"command": "other"}}}))
        self.plan = {
            "models": {"codex": "model-c", "antigravity": "model-a"},
            "targets": {
                "format": {"path": "workspace/.agents/skills/format"},
                "names": {"path": "workspace/AGENTS.md", "lines": [2, 2]},
                "c-docs": {"path": "home/.codex/config.toml", "server": "docs"},
                "a-docs": {"path": "home/.gemini/config/mcp_config.json", "server": "docs"},
            },
            "cases": [{"id": "sample", "prompt": "Return the sample as JSON.",
                       "expected": {"result": 1}, "covers": ["format", "names", "c-docs", "a-docs"]}],
        }
        self.output = self.root / "report"

    def test_trials_remove_one_item_when_both_clients_replay(self):
        """Covers: HARNESS-01#AC1."""
        observations = []

        def observe(agent, model, prompt, workspace, home):
            self.assertEqual(model, self.plan["models"][agent])
            self.assertEqual(prompt, self.plan["cases"][0]["prompt"])
            self.assertFalse((workspace / "state").exists())
            (workspace / "state").touch()
            config = home / (".codex/config.toml" if agent == "codex" else ".gemini/config/mcp_config.json")
            self.assertIn("other", config.read_text())
            observations.append((agent, (workspace / ".agents/skills/format").exists(),
                                 "short names" in (workspace / "AGENTS.md").read_text(),
                                 "docs" in config.read_text()))
            return {"result": 1}

        report = audit.run(self.fixture, self.plan, self.output, observe)

        for agent in self.plan["models"]:
            for state in [(True, True, True), (False, True, True), (True, False, True), (True, True, False)]:
                self.assertEqual(observations.count((agent, *state)), 2)
        self.assertEqual(len(observations), 16)
        self.assertEqual(len(report["patches"]), 4)
        self.assertTrue((self.skill / "example.txt").exists())
        self.assertFalse((self.workspace / "state").exists())
        for patch_file in report["patches"].values():
            subprocess.run(["git", "apply", "--check", "-p2", str(self.output / patch_file)],
                           cwd=self.fixture, check=True)

    def test_shared_change_is_withheld_when_one_client_regresses(self):
        """Covers: HARNESS-01#AC2."""
        def replay(agent, model, prompt, workspace, home):
            passed = agent == "codex" or (workspace / ".agents/skills/format").exists()
            return {"result": int(passed)}

        report = audit.run(self.fixture, self.plan, self.output, replay)

        self.assertEqual(report["results"]["codex"]["format"]["decision"], "candidate")
        self.assertEqual(report["results"]["antigravity"]["format"]["decision"], "retain")
        self.assertNotIn("format", report["patches"])
        self.assertIn("names", report["patches"])

    def test_shared_change_is_withheld_when_only_codex_runs(self):
        """Covers: HARNESS-01#AC2."""
        del self.plan["models"]["antigravity"]
        del self.plan["targets"]["a-docs"]
        self.plan["cases"][0]["covers"].remove("a-docs")

        report = audit.run(self.fixture, self.plan, self.output, lambda *args: {"result": 1})

        self.assertEqual(set(report["patches"]), {"c-docs"})

    def test_failed_baseline_and_missing_coverage_block_patches(self):
        """Covers: HARNESS-01#AC3."""
        self.plan["cases"][0]["covers"].remove("names")

        report = audit.run(self.fixture, self.plan, self.output,
                           lambda agent, *args: {"result": int(agent == "codex")})

        self.assertEqual(set(report["patches"]), {"c-docs"})
        self.assertEqual(report["results"]["codex"]["names"]["decision"], "inconclusive")
        self.assertEqual(report["results"]["antigravity"]["format"]["decision"], "inconclusive")

    def test_duplicate_skill_blocks_trial_when_another_copy_can_shadow(self):
        """Covers: HARNESS-01#AC3."""
        alternate = self.home / ".agents/skills/format"
        alternate.mkdir(parents=True)
        (alternate / "SKILL.md").write_bytes((self.skill / "SKILL.md").read_bytes())

        with self.assertRaisesRegex(ValueError, "duplicate skill"):
            audit.run(self.fixture, self.plan, self.output, lambda *args: {"result": 1})

    def test_fixture_rejects_aliases_and_escaping_paths(self):
        """Covers: HARNESS-01#AC4."""
        for path in ["../AGENTS.md", str(self.workspace / "AGENTS.md")]:
            self.plan["targets"]["names"]["path"] = path
            with self.assertRaises(ValueError):
                audit.run(self.fixture, self.plan, self.output, lambda *args: {"result": 1})
        self.plan["targets"]["names"]["path"] = "workspace/AGENTS.md"
        (self.workspace / "alias").symlink_to(self.skill, target_is_directory=True)
        with self.assertRaises(ValueError):
            audit.run(self.fixture, self.plan, self.output, lambda *args: {"result": 1})

    def test_preflight_rejects_invalid_ranges_before_replay(self):
        """Covers: HARNESS-01#AC4."""
        self.plan["targets"]["names"]["lines"] = [1, 100]
        with self.assertRaisesRegex(ValueError, "invalid line range"):
            audit.run(self.fixture, self.plan, self.output, self.fail)
        self.assertFalse(self.output.exists())

    def test_preflight_rejects_disabled_or_overridden_targets(self):
        """Covers: HARNESS-01#AC3."""
        self.codex.write_text('[mcp_servers.docs]\nenabled = false\ncommand = "docs"\n')
        with self.assertRaisesRegex(ValueError, "unknown target"):
            audit.run(self.fixture, self.plan, self.output, self.fail)
        (self.workspace / "AGENTS.override.md").write_text("Override")
        with self.assertRaisesRegex(ValueError, "precedence"):
            audit.run(self.fixture, self.plan, self.output, self.fail)

    def test_timeout_is_inconclusive_when_a_trial_cannot_finish(self):
        """Covers: HARNESS-01#AC3."""
        def replay(agent, model, prompt, workspace, home):
            if not (workspace / ".agents/skills/format").exists():
                raise subprocess.TimeoutExpired("agent", 1)
            return {"result": 1}

        report = audit.run(self.fixture, self.plan, self.output, replay)
        self.assertEqual(report["results"]["codex"]["format"]["decision"], "inconclusive")
        self.assertNotIn("format", report["patches"])

    def test_failed_baseline_stops_replays_for_that_client(self):
        """Covers: HARNESS-01#AC3."""
        calls = []

        def replay(agent, *args):
            calls.append(agent)
            return {"result": 0}

        report = audit.run(self.fixture, self.plan, self.output, replay)
        self.assertEqual(calls.count("codex"), 2)
        self.assertEqual(calls.count("antigravity"), 2)
        self.assertFalse(report["patches"])

    def test_reserved_baseline_id_cannot_overwrite_evidence(self):
        """Covers: HARNESS-01#AC4."""
        self.plan["targets"]["baseline"] = self.plan["targets"].pop("names")
        self.plan["cases"][0]["covers"][1] = "baseline"
        with self.assertRaisesRegex(ValueError, "target id"):
            audit.run(self.fixture, self.plan, self.output, self.fail)

    def test_preflight_checks_effective_servers_when_cli_hides_workspace_mcp(self):
        """Covers: HARNESS-01#AC3."""
        self.agy.rename(self.workspace / ".agents/mcp_config.json")
        self.plan["targets"]["a-docs"]["path"] = "workspace/.agents/mcp_config.json"
        with patch.object(audit, "enabled_servers", return_value=set()):
            with self.assertRaisesRegex(ValueError, "MCP discovery"):
                audit.check_runtime(self.fixture, self.plan)

    def test_preflight_detects_server_fallback_after_ablation(self):
        """Covers: HARNESS-01#AC3."""
        with patch.object(audit, "enabled_servers", return_value={"docs", "other"}):
            with self.assertRaisesRegex(ValueError, "MCP discovery"):
                audit.check_runtime(self.fixture, self.plan)

    def test_cli_rejects_wrong_plan_shapes_without_a_traceback(self):
        """Covers: HARNESS-01#AC4."""
        path = self.root / "plan.json"
        for change in ({"models": ["codex"]}, {"targets": {"rule": []}}, {"cases": [None]},
                       {"cases": [{**self.plan["cases"][0], "covers": [[]]}]}):
            with self.subTest(change=change):
                path.write_text(json.dumps({**self.plan, **change}))
                result = subprocess.run([sys.executable, audit.__file__, str(self.fixture),
                                         "--plan", str(path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("Audit stopped:", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_server_removal_preserves_comments_for_the_next_table(self):
        """Covers: HARNESS-01#AC1."""
        self.codex.write_text(self.codex.read_text().replace(
            "[mcp_servers.other]", "# Keep the other server for reporting.\n[mcp_servers.other]"))
        audit.ablate(self.fixture, self.plan["targets"]["c-docs"])
        self.assertIn("# Keep the other server for reporting.", self.codex.read_text())
        self.assertEqual(set(audit.read_servers(self.codex)), {"other"})

    def test_preflight_rejects_session_fanout_before_replay(self):
        """Covers: HARNESS-01#AC4."""
        self.plan["cases"] = [{**self.plan["cases"][0], "id": str(i)} for i in range(33)]
        with self.assertRaisesRegex(ValueError, "session limit"):
            audit.run(self.fixture, self.plan, self.output, self.fail)
        self.assertFalse(self.output.exists())

    def test_failed_patch_check_leaves_no_partial_output(self):
        """Covers: HARNESS-01#AC4."""
        def failed_check(snapshot, target, destination):
            destination.write_text("partial patch")
            raise subprocess.CalledProcessError(1, "git apply --check")

        with patch.object(audit, "make_patch", side_effect=failed_check):
            with self.assertRaises(subprocess.CalledProcessError):
                audit.run(self.fixture, self.plan, self.output, lambda *args: {"result": 1})
        self.assertFalse(self.output.exists())

    def test_fixture_rejects_environment_variants_before_replay(self):
        """Covers: HARNESS-01#AC4."""
        (self.workspace / ".env.local").write_text("EXAMPLE=placeholder")
        with self.assertRaisesRegex(ValueError, "unsupported fixture entry"):
            audit.run(self.fixture, self.plan, self.output, self.fail)

    def test_preflight_rejects_oversized_fixture_before_copy(self):
        """Covers: HARNESS-01#AC4."""
        with patch.object(audit, "MAX_FIXTURE_BYTES", 1, create=True):
            with self.assertRaisesRegex(ValueError, "fixture size"):
                audit.run(self.fixture, self.plan, self.output, self.fail)
        self.assertFalse(self.output.exists())

    def test_inventory_rejects_malformed_server_maps(self):
        """Covers: HARNESS-01#AC4."""
        for config in ({"mcpServers": []}, {"mcpServers": {"docs": None}},
                       {"mcpServers": {"docs": {"disabled": "false"}}}):
            with self.subTest(config=config):
                self.agy.write_text(json.dumps(config))
                with self.assertRaisesRegex(ValueError, "invalid MCP"):
                    audit.inventory(self.fixture)

    def test_preflight_reads_baseline_once_per_client_for_multiple_servers(self):
        """Covers: HARNESS-01#AC3."""
        self.plan["targets"]["c-other"] = {"path": "home/.codex/config.toml", "server": "other"}
        with patch.object(audit, "client_info", return_value="test-cli"), \
                patch.object(audit, "enabled_servers", side_effect=[
                    {"docs", "other"}, {"other"}, {"docs", "other"}, {"other"}, {"docs"}
                ]) as listing:
            audit.check_runtime(self.fixture, self.plan)
        self.assertEqual(listing.call_count, 5)

    def test_cli_replays_both_clients_and_publishes_the_checked_patch(self):
        """Covers: HARNESS-01#AC5."""
        tools = self.root / "bin"
        tools.mkdir()
        for name in ("codex", "agy"):
            binary = tools / name
            binary.write_text(f"#!{sys.executable}\n" + """
import json, pathlib, sys
if "--version" in sys.argv:
    print("offline client")
else:
    result = json.dumps({"result": 1})
    if "-o" in sys.argv:
        pathlib.Path(sys.argv[sys.argv.index("-o") + 1]).write_text(result)
    else:
        print(result)
""")
            binary.chmod(0o700)
        self.plan["targets"] = {"names": self.plan["targets"]["names"]}
        self.plan["cases"][0]["covers"] = ["names"]
        plan = self.root / "plan.json"
        plan.write_text(json.dumps(self.plan))
        env = {"PATH": str(tools) + os.pathsep + os.environ["PATH"], "HOME": str(self.root)}

        subprocess.run([sys.executable, audit.__file__, str(self.fixture), "--plan", str(plan),
                        "--run", str(self.output)], check=True, env=env, capture_output=True)

        report = json.loads((self.output / "report.json").read_text())
        for agent in self.plan["models"]:
            self.assertEqual(len(report["results"][agent]["names"]["trials"]), 2)
            self.assertEqual(report["cli_versions"][agent], "offline client")
        subprocess.run(["git", "apply", "--check", "-p3", str(self.output / "names.patch")],
                       cwd=self.workspace, check=True)

    def test_client_uses_isolated_home_and_reads_final_json(self):
        """Covers: HARNESS-01#AC5."""
        def client(command, **options):
            self.assertEqual(options["cwd"], self.workspace)
            self.assertEqual(options["env"]["HOME"], str(self.home))
            self.assertEqual(options["env"]["CODEX_HOME"], str(self.home / ".codex"))
            self.assertNotIn("UNRELATED_KEY", options["env"])
            self.assertIn("model", command)
            if command[0] == "codex":
                self.assertEqual(options["env"].get("CODEX_API_KEY"), "example")
                self.assertNotIn("GEMINI_API_KEY", options["env"])
                self.assertIn("read-only", command)
                Path(command[command.index("-o") + 1]).write_text('{"result":1}')
            else:
                self.assertEqual(options["env"].get("GEMINI_API_KEY"), "example")
                self.assertNotIn("CODEX_API_KEY", options["env"])
                self.assertIn("--no-server", command)
                self.assertIn("--sandbox", command)
            return subprocess.CompletedProcess(command, 0, stdout='{"result":1}')

        keys = {"CODEX_API_KEY": "example", "GEMINI_API_KEY": "example", "UNRELATED_KEY": "example"}
        with patch.dict(os.environ, keys), patch("subprocess.run", side_effect=client):
            for agent in self.plan["models"]:
                self.assertEqual(audit.invoke(agent, "model", "prompt", self.workspace, self.home),
                                 {"result": 1})


if __name__ == "__main__":
    unittest.main()
