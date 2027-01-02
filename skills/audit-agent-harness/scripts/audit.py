"""Compare isolated Codex and Antigravity CLI runs against explicit JSON oracles."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import tomllib

CODEX = "codex"
AGY = "antigravity"
BOTH = frozenset({CODEX, AGY})
MAX_SESSIONS = 512
MAX_FIXTURE_ENTRIES = 4096
MAX_FIXTURE_BYTES = 64 * 1024 * 1024
EXCLUDED_NAMES = {".git", ".env", "auth.json", "oauth_creds.json", "skills.json",
                  "plugins", "hooks", "hooks.json", "sessions", "conversations"}
SKILLS = {
    "workspace/.agents/skills": BOTH,
    "home/.agents/skills": BOTH,
    "home/.codex/skills": {CODEX},
    "workspace/.agent/skills": {AGY},
    "home/.gemini/config/skills": {AGY},
    "home/.gemini/skills": {AGY},
    "home/.gemini/antigravity-cli/skills": {AGY},
}
INSTRUCTIONS = {
    "workspace/AGENTS.md": BOTH,
    "workspace/AGENTS.override.md": {CODEX},
    "home/.codex/AGENTS.md": {CODEX},
    "home/.codex/AGENTS.override.md": {CODEX},
    "workspace/GEMINI.md": {AGY},
    "home/.gemini/AGENTS.md": {AGY},
    "home/.gemini/GEMINI.md": {AGY},
}
MCP = {
    "home/.codex/config.toml": CODEX,
    "home/.gemini/config/mcp_config.json": AGY,
    "workspace/.agents/mcp_config.json": AGY,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_keys(pairs):
    parsed = {}
    for key, value in pairs:
        require(key not in parsed, "duplicate JSON key")
        parsed[key] = value
    return parsed


def parse_json(text):
    return json.loads(text, object_pairs_hook=unique_keys)


def raise_error(error):
    raise error


def validate_tree(root):
    require((root / "workspace").is_dir() and (root / "home").is_dir(),
            "fixture requires workspace/ and home/")
    require({p.name for p in root.iterdir()} == {"workspace", "home"}, "unexpected fixture root entry")
    entries = total_bytes = 0
    for directory, folders, files in os.walk(root, onerror=raise_error):
        entries += len(folders) + len(files)
        require(entries <= MAX_FIXTURE_ENTRIES, "fixture entry limit exceeded")
        for name in folders + files:
            path = Path(directory) / name
            require(not path.is_symlink() and (path.is_dir() or path.is_file()),
                    f"materialize regular files only: {path.relative_to(root)}")
            require(not name.startswith(".env.") and name not in EXCLUDED_NAMES,
                    f"unsupported fixture entry: {path.relative_to(root)}")
            if path.is_file():
                total_bytes += path.stat().st_size
                require(total_bytes <= MAX_FIXTURE_BYTES, "fixture size exceeds 64 MiB")
    for path in ("home/.codex", "workspace"):
        require(not all((root / path / name).exists() for name in ("AGENTS.md", "AGENTS.override.md")),
                "resolve AGENTS.override.md precedence first")


def read_servers(path):
    if path.suffix == ".toml":
        servers = tomllib.loads(path.read_text()).get("mcp_servers", {})
    else:
        config = parse_json(path.read_text())
        require(isinstance(config, dict), "invalid MCP configuration")
        servers = config.get("mcpServers")
    require(isinstance(servers, dict), "invalid MCP server map")
    for name, settings in servers.items():
        require(name.strip() and isinstance(settings, dict), "invalid MCP server entry")
        require(all(isinstance(settings.get(flag, False), bool) for flag in ("enabled", "disabled")),
                "invalid MCP server status")
    return servers


def inventory(root):
    """Discover candidates in a sanitized snapshot. Consumers are potential, not observed."""
    validate_tree(root)
    items = []
    seen_skills = set()
    seen_servers = set()
    for directory, clients in SKILLS.items():
        for entry in sorted((root / directory).glob("*/SKILL.md")):
            match = re.match(r"---\r?\n([\s\S]*?)\r?\n---", entry.read_text())
            name = re.search(r"^name:\s*([a-z0-9-]+)\s*$", match[1], re.M) if match else None
            require(name and name[1] == entry.parent.name, f"unsupported skill name: {entry.parent.name}")
            for agent in clients:
                require((agent, name[1]) not in seen_skills, f"duplicate skill: {name[1]}")
                seen_skills.add((agent, name[1]))
            items.append({"path": str(entry.parent.relative_to(root)), "agents": sorted(clients)})
    for path, clients in INSTRUCTIONS.items():
        if (root / path).is_file():
            items.append({"path": path, "agents": sorted(clients)})
    for path, agent in MCP.items():
        if not (root / path).is_file():
            continue
        for server, settings in read_servers(root / path).items():
            require((agent, server) not in seen_servers, f"duplicate MCP server: {server}")
            seen_servers.add((agent, server))
            if settings.get("enabled", True) and not settings.get("disabled", False):
                items.append({"path": path, "server": server, "agents": [agent]})
    return items


def remove_server(path, name):
    original = path.read_bytes().decode()
    if path.suffix == ".json":
        config = parse_json(original)
        del config["mcpServers"][name]
        return json.dumps(config, indent=2, ensure_ascii=False) + "\n"
    # Preserve all unrelated TOML bytes. Reparse to reject ambiguous tables or multiline strings.
    require(re.fullmatch(r"[A-Za-z0-9_-]+", name), "unsupported TOML server name")
    headers = list(re.finditer(r"(?m)^[ \t]*\[([^\n\]]+)\]", original))
    sections = []
    for index, header in enumerate(headers):
        key = header[1].strip()
        if key == f"mcp_servers.{name}" or key.startswith(f"mcp_servers.{name}."):
            end = headers[index + 1].start() if index + 1 < len(headers) else len(original)
            # A comment above the next table may describe that table. Keep it in place.
            section = original[header.start():end]
            trailing = re.search(r"(?:^[ \t]*(?:#[^\n]*)?\r?\n)+\Z", section, re.M)
            sections.append((header.start(), end - (len(trailing[0]) if trailing else 0)))
    updated = original
    for start, end in reversed(sections):
        updated = updated[:start] + updated[end:]
    expected = tomllib.loads(original)
    del expected["mcp_servers"][name]
    require(tomllib.loads(updated) == expected, "unsupported TOML layout")
    return updated


def replacement(path, target):
    """Compute the single-file edit and validate it before starting any model."""
    if "server" in target:
        return remove_server(path, target["server"]).encode()
    lines = path.read_bytes().splitlines(keepends=True)
    start, end = target["lines"]
    require(type(start) is type(end) is int and 1 <= start <= end <= len(lines), "invalid line range")
    require(b"".join(lines[start - 1:end]).strip(), "empty instruction")
    return b"".join(lines[:start - 1] + lines[end:])


def ablate(root, target):
    path = root / target["path"]
    if "server" in target or "lines" in target:
        path.write_bytes(replacement(path, target))
    elif path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink()


def validate_targets(root, targets, models):
    items = inventory(root)
    consumers = {}
    for name, target in targets.items():
        require(name != "baseline" and re.fullmatch(r"[a-z0-9][a-z0-9-]*", name), "invalid target id")
        require(isinstance(target, dict) and target.keys() <= {"path", "server", "lines"},
                f"invalid target: {name}")
        item = next((entry for entry in items if entry["path"] == target["path"]
                     and entry.get("server") == target.get("server")), None)
        require(item and ("server" in target) == ("server" in item), f"unknown target: {name}")
        if "lines" in target:
            require(target["path"] in INSTRUCTIONS, "line ranges require an instruction file")
        if "lines" in target or "server" in target:
            replacement(root / target["path"], target)
        consumers[name] = set(item["agents"])
        require(consumers[name] & models.keys(), f"no model for {name}")
    return consumers


def session_count(plan, consumers):
    conditions = sum(1 + sum(agent in group for group in consumers.values()) for agent in plan["models"])
    return conditions * len(plan["cases"]) * plan.get("repetitions", 2)


def validate_plan(root, plan):
    require(isinstance(plan, dict) and plan.keys() <= {"models", "targets", "cases", "repetitions"},
            "expected a plan object with models, targets and cases")
    models, targets, cases = (plan[key] for key in ("models", "targets", "cases"))
    require(isinstance(models, dict) and models and models.keys() <= BOTH and
            all(isinstance(m, str) and m.strip() for m in models.values()), "invalid models")
    require(isinstance(targets, dict) and isinstance(cases, list) and targets and cases,
            "supply targets and cases")
    repetitions = plan.get("repetitions", 2)
    require(type(repetitions) is int and 2 <= repetitions <= 10, "repetitions must be between 2 and 10")
    consumers = validate_targets(root, targets, models)
    require(session_count(plan, consumers) <= MAX_SESSIONS,
            f"session limit of {MAX_SESSIONS} exceeded. Split the plan into smaller runs")
    case_ids = set()
    for case in cases:
        require(isinstance(case, dict) and case.keys() == {"id", "prompt", "expected", "covers"},
                "invalid case fields")
        require(isinstance(case["id"], str) and case["id"] and case["id"] not in case_ids,
                "missing or duplicate case id")
        case_ids.add(case["id"])
        require(isinstance(case["prompt"], str) and case["prompt"].strip(), "missing prompt")
        require(isinstance(case["expected"], dict) and case["expected"], "expected a nonempty JSON object")
        require(isinstance(case["covers"], list) and all(isinstance(key, str) and key in targets
                                                        for key in case["covers"]),
                "unknown coverage target")
    return consumers


def client_environment(home):
    return {"PATH": os.environ["PATH"], "HOME": str(home), "CODEX_HOME": str(home / ".codex")}


def client_info(command, root):
    result = subprocess.run(command, cwd=root / "workspace", env=client_environment(root / "home"),
                            capture_output=True, text=True, timeout=20, check=True)
    return result.stdout.strip()


def enabled_servers(agent, root):
    if agent == CODEX:
        rows = parse_json(client_info(["codex", "mcp", "list", "--json"], root))
        return {entry["name"] for entry in rows if entry["enabled"]}
    output = client_info(["agy", "--no-server", "mcp", "list"], root)
    rows = [line.split() for line in output.splitlines()]
    if not rows or rows[0][:3] != ["NAME", "TYPE", "STATUS"]:
        require(output.lower().startswith("no mcp servers"), "unrecognized agy MCP listing")
        return set()
    return {row[0] for row in rows[1:] if len(row) >= 3 and row[2] == "enabled"}


def check_runtime(snapshot, plan):
    """Check CLI versions and effective server sets without asking a model."""
    versions = {}
    baseline_servers = {}
    with tempfile.TemporaryDirectory() as directory:
        baseline = shutil.copytree(snapshot, Path(directory) / "baseline")
        client_info(["git", "--version"], baseline)
        for agent in plan["models"]:
            binary = "codex" if agent == CODEX else "agy"
            versions[agent] = client_info([binary, "--version"], baseline)
        for name, target in plan["targets"].items():
            if "server" not in target:
                continue
            agent = MCP[target["path"]]
            if agent not in baseline_servers:
                baseline_servers[agent] = enabled_servers(agent, baseline)
            before = baseline_servers[agent]
            trial = shutil.copytree(snapshot, Path(directory) / name)
            ablate(trial, target)
            after = enabled_servers(agent, trial)
            require(target["server"] in before and after == before - {target["server"]},
                    f"MCP discovery mismatch for {agent}/{name}")
    return versions


def invoke(agent, model, prompt, workspace, home):
    """Start a new noninteractive session with only the selected client's credential."""
    env = client_environment(home)
    secret = "CODEX_API_KEY" if agent == CODEX else "GEMINI_API_KEY"
    if secret in os.environ:
        env[secret] = os.environ[secret]
    response = home / "final.json"
    if agent == CODEX:
        command = ["codex", "exec", "--ephemeral", "--skip-git-repo-check", "--no-read-memories",
                   "--sandbox", "read-only", "--web-search", "disabled", "-m", model, "-o", str(response), "-"]
        stdin = prompt
    else:
        command = ["agy", "--no-server", "--sandbox", "--mode", "plan", "--model", model,
                   "--output-format", "text", "-p", prompt]
        stdin = ""
    completed = subprocess.run(command, cwd=workspace, env=env, input=stdin, capture_output=True,
                               text=True, timeout=180, check=True)
    return parse_json(response.read_text() if agent == CODEX else completed.stdout)


def evaluate(snapshot, agent, plan, target, replay):
    outcomes = []
    for trial in range(plan.get("repetitions", 2)):
        for case in plan["cases"]:
            with tempfile.TemporaryDirectory() as directory:
                root = shutil.copytree(snapshot, Path(directory) / "trial")
                if target:
                    ablate(root, target)
                try:
                    answer = replay(agent, plan["models"][agent], case["prompt"],
                                    root / "workspace", root / "home")
                    passed = json.dumps(answer, sort_keys=True) == json.dumps(case["expected"], sort_keys=True)
                    status = "pass" if passed else "mismatch"
                except (OSError, subprocess.SubprocessError, ValueError) as error:
                    status = type(error).__name__
                outcomes.append({"case": case["id"], "trial": trial + 1, "status": status})
    return outcomes


def decide(baseline, trials, covered):
    if not covered or not trials or any(row["status"] != "pass" for row in baseline):
        return "inconclusive"
    if any(row["status"] not in ("pass", "mismatch") for row in trials):
        return "inconclusive"
    if any(row["status"] == "mismatch" for row in trials):
        return "retain"
    return "candidate"


def make_patch(snapshot, target, destination):
    """Diff only the affected files, preserving modes and binary skill resources."""
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for side in ("before", "after"):
            source = snapshot / target["path"]
            copy = root / side / target["path"]
            copy.parent.mkdir(parents=True)
            if source.is_dir():
                shutil.copytree(source, copy)
            else:
                shutil.copy2(source, copy)
        ablate(root / "after", target)
        result = subprocess.run(["git", "diff", "--no-index", "--binary", "--no-ext-diff",
                                 "--no-textconv", "--no-renames", "--", "before", "after"],
                                cwd=root, capture_output=True)
        require(result.returncode == 1 and result.stdout, "could not generate patch")
        destination.write_bytes(result.stdout)
        subprocess.run(["git", "apply", "--check", "-p2", str(destination)],
                       cwd=snapshot, capture_output=True, check=True)


def compare(snapshot, agent, plan, consumers, replay):
    baseline = evaluate(snapshot, agent, plan, None, replay)
    results = {"baseline": baseline}
    covered = {key for case in plan["cases"] for key in case["covers"]}
    for name, target in plan["targets"].items():
        if agent not in consumers[name]:
            continue
        trials = []
        if all(row["status"] == "pass" for row in baseline):
            trials = evaluate(snapshot, agent, plan, target, replay)
        results[name] = {"trials": trials, "decision": decide(baseline, trials, name in covered)}
    return results


def publish_report(snapshot, report, consumers, output):
    # Publish the directory only after all patches pass git apply --check.
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        staging = Path(directory) / "report"
        staging.mkdir(mode=0o700)
        for name, clients in consumers.items():
            if all(report["results"].get(agent, {}).get(name, {}).get("decision") == "candidate"
                   for agent in clients):
                make_patch(snapshot, report["targets"][name], staging / f"{name}.patch")
                report["patches"][name] = f"{name}.patch"
        (staging / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        require(not output.exists(), "choose a new report directory")
        staging.rename(output)


def run(fixture, plan, output, replay=invoke):
    fixture, output = fixture.resolve(), output.resolve()
    require(not output.is_relative_to(fixture), "output must be outside the fixture")
    require(output.parent.is_dir() and not output.exists(), "choose a new report directory")
    consumers = validate_plan(fixture, plan)
    report = {"models": plan["models"], "targets": plan["targets"], "results": {},
              "plan_sha256": hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest(),
              "coverage": {case["id"]: case["covers"] for case in plan["cases"]},
              "consumers": {name: sorted(clients) for name, clients in consumers.items()}, "patches": {}}
    with tempfile.TemporaryDirectory() as directory:
        snapshot = shutil.copytree(fixture, Path(directory) / "snapshot")
        if replay is invoke:
            report["cli_versions"] = check_runtime(snapshot, plan)
        for agent in plan["models"]:
            report["results"][agent] = compare(snapshot, agent, plan, consumers, replay)
        publish_report(snapshot, report, consumers, output)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture", type=Path)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--run", type=Path, metavar="NEW_OUTPUT_DIRECTORY")
    args = parser.parse_args()
    try:
        if args.run:
            require(args.plan, "--run requires --plan")
            plan = parse_json(args.plan.read_text())
            run(args.fixture, plan, args.run)
            print(args.run / "report.json")
        elif args.plan:
            plan = parse_json(args.plan.read_text())
            clients = validate_plan(args.fixture, plan)
            print(json.dumps(check_runtime(args.fixture, plan)))
            print(f"Planned sessions: {session_count(plan, clients)}")
        else:
            print(json.dumps(inventory(args.fixture), indent=2))
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        parser.exit(2, f"Audit stopped: {error}\n")


if __name__ == "__main__":
    main()
