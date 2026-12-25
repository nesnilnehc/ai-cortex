---
name: integrate-branches
description: From the main repo on the main branch, scan all linked worktrees and local branches, triage merged vs unmerged entries, let the user multi-select, then merge --no-ff + push sequentially and clean up succeeded worktrees together.
version: 2.2.0
license: MIT
---

# Skill: Integrate Branches

## Purpose

Wrap up feature branches in bulk from the main repository: verify context and cleanliness, discover linked worktrees and standalone local branches, separate already-merged or patch-equivalent branches from unmerged ones, merge and push selected unmerged branches sequentially, then remove succeeded worktrees in one pass.

---

## Core Objective

Leave `<main-repo>` on `<main-branch>` clean and synced with `origin/<main-branch>`, with one `--no-ff` merge commit per newly merged branch, only failed or skipped worktrees still attached, and a complete per-branch summary.

**Acceptance check**: `git log --oneline <main-branch>` holds one merge commit per newly merged branch; `git worktree list` holds only `<main-repo>` plus failed or skipped worktrees; `git ls-remote origin <main-branch>` matches local `HEAD`.

---

## Hard Boundaries

- **Main repo, main branch, clean tree**: run only from `<main-repo>` on `<main-branch>` with a clean `<main-repo>` working tree.
- **No auto-stash**: report dirty trees and let the user commit, stash, or discard them.
- **Pre-flight before merge**: finish Step 4 for every selected entry before starting Step 5.
- **Safe git operations**: merge with `--no-ff` only (no rebase, squash, or conflict auto-resolution), push without `--force` or `--force-with-lease`, and delete local branches with `-d` only unless the user explicitly authorizes `-D` after verifying tree equivalence.
- **No cleanup on failure**: remove a worktree only when both its merge and push succeeded; skip worktree removal for `type: branch` entries.
- **Sequential execution**: process one branch at a time (`pull` → `merge --no-ff` → `push`).

**Out of scope / handoff**:

- Inside a single linked worktree → use `deliver-feature`
- Uncommitted edits to save → use `commit-work` first
- Code review / PR creation / rebase / squash → handle before invoking this skill

---

## Workflow

### Step 1 — Verify invocation context

```bash
git rev-parse --git-dir              # main repo: .git ; linked worktree: <main-root>/.git/worktrees/<name>
git rev-parse --git-common-dir       # same value in both: <main-root>/.git
git rev-parse --abbrev-ref HEAD      # current branch
git rev-parse --show-toplevel        # record as <main-repo>
git status --porcelain               # main repo cleanliness check
```

Stop if:

- `git-dir != git-common-dir` → *"Run this skill from the main repository root, not from inside a linked worktree (`<cwd>`). Use `deliver-feature` to deliver this worktree."*
- `HEAD != <main-branch>` (Step 2) → *"Current branch is `<current-branch>`, not `<main-branch>`. Switch first: `git checkout <main-branch>`."*
- `git status --porcelain` in `<main-repo>` is non-empty → *"The main repository has uncommitted changes (`<files>`). Commit, stash, or clean them before merging."* Do not proceed to Step 5 while `<main-repo>` is dirty.

Keep CWD at `<main-repo>` for all remaining steps.

### Step 2 — Determine the main branch

```bash
git remote show origin | grep 'HEAD branch'
```

- Unambiguous result (e.g. `HEAD branch: main`) → use it.
- Otherwise check `origin/main`, then `origin/master` in `git branch -r`.
- Still ambiguous → ask the user for `<main-branch>`.

### Step 3 — Scan and triage candidates

```bash
git worktree list --porcelain
git branch --format='%(refname:short)'
git branch --merged <main-branch> --format='%(refname:short)'
```

- Skip the first worktree record (`<main-repo>` itself) and detached entries (mark unavailable). Record remaining worktrees as `type: worktree`.
- From `git branch`, exclude `<main-branch>` and branches already covered by a worktree entry (deduplicate by branch name). Record the rest as `type: branch`.
- Mark each candidate's merge state:
  - Present in `git branch --merged <main-branch>` → `merged` (skip pull/merge/push; eligible directly for Step 6/7).
  - Not in `--merged` → run **count-only** patch check first (avoid `git cherry -v` on unknown large branches):

    ```bash
    git cherry <main-branch> <branch> | grep -c '^+' || true
    ```

    - `0` unique patches → mark `patch-equivalent (0 unique; verify tree vs main ancestor before deleting)`. Do not run `merge --no-ff`.
    - `> 0` unique patches → mark `unmerged`.

If no candidates exist, stop and report nothing to integrate. Otherwise present one indexed list with type, path (or `—`), branch name, last commit age, and merge state:

```text
Available branches to integrate:
  [1]  worktree  /repos/myapp-auth  feat/user-auth    (2 days ago — unmerged)
  [2]  branch    —                  feat/dashboard    (14 days ago — merged)
  [3]  branch    —                  fix/old-rewrite   (9 weeks ago — patch-equivalent, 0 unique)
```

If the user already specified branch names or `all`, use that selection; otherwise ask for comma-separated indexes or `all`.

### Step 4 — Pre-flight dirty check (worktrees)

For each selected entry `E`:

- `E.type == worktree` → run `git -C <E.path> status --porcelain`.
- `E.type == branch` → no working tree; treat as clean.

If any selected worktrees are dirty, report them together before any merge starts and ask `[continue / halt]`:

- `halt` → stop; run no merges.
- `continue` → proceed with `<clean-list>` only (stop if empty).

### Step 5 — Sequential merge + push (`unmerged` entries only)

Skip `pull`/`merge`/`push` for `merged` and `patch-equivalent` entries (record `merged` entries as `succeeded (already merged)` so they proceed to cleanup/deletion).

For each `unmerged` entry `E` in `<clean-list>`:

```bash
git pull origin <main-branch>
git merge --no-ff <E.branch> -m "Merge branch '<E.branch>' into <main-branch>"
git push origin <main-branch>
```

Mark `E` as `succeeded` only after `git push` exits `0`.

On failure, mark `E` as `failed`, report the remedy, and ask `[continue / abort]`:

- Merge conflict → *"Resolve the conflict in `<main-repo>`, finish the merge manually, then push and remove the worktree if applicable."*
- Push rejected → *"Run `git reset --hard HEAD~1` in `<main-repo>` to undo the merge, then pull, merge again, and push."*

`abort` stops all remaining entries; `continue` moves to the next.

### Step 6 — Remove succeeded worktrees in one pass

Verify `pwd` equals `<main-repo>`. For each entry in `<succeeded-list>` where `E.type == worktree`:

```bash
git worktree remove <E.path>
```

If a removal fails, record the error and continue to the next. Skip `type: branch` and failed entries.

### Step 7 — Offer local branch deletion

List all `succeeded` entries together and ask which indexes (`all`, comma-separated indexes, or `none`) to delete:

```bash
git branch -d <E.branch>
```

If `-d` fails, report the error and stop deleting that branch.

For `patch-equivalent` entries (whose SHA is not a direct ancestor of `<main-branch>`), do **not** run `-D` automatically: first verify exact tree equivalence (`git diff --stat <branch> <matching-main-ancestor>` = 0 lines), present the proof, and only delete if the user explicitly confirms.

### Step 8 — Summary report

```text
integrate-branches summary
──────────────────────────────────────────────────────────────────────────
Type      Branch            Merge                Push   Cleanup  Branch-Del
worktree  feat/user-auth    ✓                    ✓      ✓        deleted
branch    feat/dashboard    ✓(already merged)    —      —        deleted
branch    fix/old-rewrite   —(patch-equivalent)  —      —        kept
worktree  feat/api-v2       ✗(conflict)          —      —        —
──────────────────────────────────────────────────────────────────────────
Main repo: /repos/myapp · Main branch: main · Remote: origin
```

Status codes: `✓` succeeded · `✗(reason)` failed · `skipped(dirty)` pre-flight failed · `—` not applicable (`Cleanup` is always `—` for `type: branch`).

---

## Examples

Consult [worked examples](references/examples.md) for mixed worktrees, dirty trees, and wrong invocation context.

---

## Self-Check

- [ ] **Context and cleanliness verified**: `git-dir == git-common-dir`, `HEAD == <main-branch>`, and `<main-repo>` working tree is clean before any merge.
- [ ] **Main branch confirmed**: auto-detected from remote or supplied by the user.
- [ ] **Triage completed**: worktrees and branches deduplicated; `merged` and `patch-equivalent` (count-only `git cherry` first) separated from `unmerged` before Step 5.
- [ ] **Pre-flight finished before merge**: every selected worktree checked and all dirty entries reported together before `[continue / halt]`.
- [ ] **Sequential `--no-ff` flow**: `pull` → `merge --no-ff` → `push` ran only for `unmerged` entries; `succeeded` set only after push returned `0`; no force-push used.
- [ ] **Cleanup scoped**: `pwd == <main-repo>`; `git worktree remove` touched only `succeeded` `type: worktree` entries.
- [ ] **Safe deletion**: user confirmed each branch; `-d` used for merged branches; any `-D` required prior tree-equivalence proof and explicit user confirmation.
- [ ] **Summary emitted**: every candidate's merge, push, cleanup, and branch-deletion status reported.
