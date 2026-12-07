#!/usr/bin/env python3
"""Validate UTF-8 JSONL dictionary files under data/ (zero external deps)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def main() -> int:
    files = sorted(DATA_DIR.glob("*.jsonl")) if DATA_DIR.is_dir() else []
    total = 0
    for path in files:
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if not stripped:
                continue
            obj = json.loads(stripped)
            if not isinstance(obj, dict) or not obj.get("word") or not obj.get("definition"):
                print(f"[FAIL] {path.name}:{lineno}: missing required fields 'word'/'definition'", file=sys.stderr)
                return 1
            total += 1
    print(f"[OK] Validated {len(files)} JSONL file(s), {total} entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
