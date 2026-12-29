#!/usr/bin/env python3
"""Compute CI change scope for NMS-652 (Mintlify customer docs repo)."""
from __future__ import annotations

import os
import subprocess
import sys
from fnmatch import fnmatch
from pathlib import PurePosixPath

GITLINK_MODE = "160000"
SYMLINK_MODE = "120000"
ZERO_MODE = "000000"


def run_git(args: list[str]) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def run_git_bytes(args: list[str]) -> bytes:
    return subprocess.check_output(["git", *args])


def try_merge_base(base: str, head: str) -> str | None:
    if not base or not head:
        return None
    try:
        return run_git(["merge-base", base, head])
    except subprocess.CalledProcessError:
        return None


def mode_is_regular(mode: str) -> bool:
    if mode == ZERO_MODE:
        return True
    return mode not in (SYMLINK_MODE, GITLINK_MODE)


def list_changed_paths(merge_base: str, head: str) -> tuple[list[str], bool] | None:
    try:
        out = run_git_bytes(["diff", "--raw", "-z", "--no-renames", merge_base, head])
    except subprocess.CalledProcessError:
        return None

    paths: list[str] = []
    all_regular = True
    i = 0
    length = len(out)
    while i < length:
        if out[i : i + 1] != b":":
            i += 1
            continue
        header_end = out.find(b"\0", i)
        if header_end == -1:
            break
        header = out[i + 1 : header_end].decode("utf-8", errors="surrogateescape")
        parts = header.split()
        if len(parts) >= 2:
            old_mode, new_mode = parts[0], parts[1]
            if not mode_is_regular(old_mode) or not mode_is_regular(new_mode):
                all_regular = False
        path_start = header_end + 1
        path_end = out.find(b"\0", path_start)
        if path_end == -1:
            break
        path = out[path_start:path_end].decode("utf-8", errors="surrogateescape")
        paths.append(path)
        i = path_end + 1

    return paths, all_regular


def is_docs_allowlist(path: str) -> bool:
    name = PurePosixPath(path).name
    if name == "AGENTS.md":
        return False
    if path.startswith("docs/") or path.startswith("documents/"):
        return path.endswith((".md", ".mdx"))
    if path.endswith(".mdx"):
        return True
    if "/" not in path and path.endswith(".md"):
        return True
    return False


def matches_full_run(path: str) -> bool:
    name = PurePosixPath(path).name
    if fnmatch(name, "Dockerfile*"):
        return True
    if name in ("Makefile", "go.mod", "go.sum", "compose.yaml", "compose.yml", "docs.json"):
        return True
    if fnmatch(name, "package.json") or fnmatch(name, "package-lock.json"):
        return True
    if name.endswith((".yml", ".yaml", ".json", ".toml")):
        return True
    if "lock" in name.lower() and name.endswith((".json", ".yaml", ".yml")):
        return True
    if path.startswith(".github/") or path.startswith("scripts/"):
        return True
    if path in (".mintignore", "AGENTS.md"):
        return True
    if "/testdata/" in path or path.startswith("testdata/"):
        return True
    if "migration" in path.lower():
        return True
    return False


def compute_docs_only(paths: list[str], *, all_regular_files: bool) -> bool:
    if not paths or not all_regular_files:
        return False
    if any(matches_full_run(p) for p in paths):
        return False
    return all(is_docs_allowlist(p) for p in paths)


def set_output(name: str, value: str) -> None:
    out_file = os.environ.get("GITHUB_OUTPUT")
    if out_file:
        with open(out_file, "a", encoding="utf-8") as fh:
            fh.write(f"{name}={value}\n")
    else:
        print(f"{name}={value}")


def emit_fail_closed() -> int:
    set_output("docs_only", "false")
    set_output("full_ci", "false")
    return 0


def run_self_tests() -> int:
    cases: list[tuple[str, list[str], bool, bool]] = [
        ("README-only", ["README.md"], True, True),
        ("first-scan mdx", ["first-scan/overview.mdx"], True, True),
        ("docs.json config", ["docs.json"], True, False),
        ("delete ts + README", ["README.md", "apps/cloud/lib/foo.ts"], True, False),
        ("rename ts to docs md", ["lib/foo.ts", "docs/x.md"], True, False),
        ("rename docs to src", ["docs/a.md", "src/a.md"], True, False),
        ("AGENTS.md", ["AGENTS.md"], True, False),
        ("workflow edit", [".github/workflows/ci.yml"], True, False),
        ("symlink breaks docs_only", ["README.md"], False, False),
    ]
    errors: list[str] = []
    for label, paths, all_regular, want_docs_only in cases:
        got = compute_docs_only(paths, all_regular_files=all_regular)
        if got != want_docs_only:
            errors.append(f"{label}: docs_only want {want_docs_only} got {got}")

    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    print("ci-change-scope self-tests: ok")
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        return run_self_tests()

    event = os.environ.get("GITHUB_EVENT_NAME", "")
    actor = os.environ.get("GITHUB_ACTOR", "")
    base = os.environ.get("SCOPE_BASE_SHA", "")
    head = os.environ.get("SCOPE_HEAD_SHA", "") or os.environ.get("GITHUB_SHA", "")
    merge_base = os.environ.get("SCOPE_MERGE_BASE_SHA", "")

    dependabot = actor == "dependabot[bot]" or actor.startswith("dependabot")
    full_ci = event in ("push", "merge_group", "workflow_dispatch") or dependabot
    if full_ci:
        set_output("docs_only", "false")
        set_output("full_ci", "true")
        return 0

    if not merge_base:
        merge_base = try_merge_base(base, head) or ""
    if not merge_base:
        return emit_fail_closed()

    listed = list_changed_paths(merge_base, head)
    if listed is None:
        return emit_fail_closed()
    paths, all_regular = listed

    if not paths:
        return emit_fail_closed()

    docs_only = compute_docs_only(paths, all_regular_files=all_regular)
    set_output("docs_only", "true" if docs_only else "false")
    set_output("full_ci", "false")
    return 0


if __name__ == "__main__":
    sys.exit(main())