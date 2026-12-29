#!/usr/bin/env python3
"""Fail if any workflow enables the pull_request_target trigger."""
from __future__ import annotations

import re
import sys
from pathlib import Path

PATTERNS = (
    re.compile(r"^on:\s*pull_request_target\b", re.MULTILINE),
    re.compile(r"^on:\s*\[.*\bpull_request_target\b", re.MULTILINE),
    re.compile(r"^\s+pull_request_target\s*:", re.MULTILINE),
    re.compile(r"^\s+-\s+pull_request_target\s*$", re.MULTILINE),
)


def main() -> int:
    root = Path(".github/workflows")
    offenders: list[str] = []
    for path in sorted(root.glob("*.y*ml")):
        text = path.read_text(encoding="utf-8")
        for pat in PATTERNS:
            if pat.search(text):
                offenders.append(f"{path}: matched {pat.pattern}")
                break
    if offenders:
        for line in offenders:
            print(line, file=sys.stderr)
        return 1
    print("No pull_request_target triggers found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())