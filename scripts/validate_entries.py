#!/usr/bin/env python3
"""Validate UTF-8 no-BOM JSONL dictionary files under data/ and corpus files under corpus/."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
CORPUS_DIR = ROOT / "corpus"


def validate_data(data_dir: Path = DATA_DIR) -> tuple[int, int]:
    files = sorted(data_dir.glob("*.jsonl")) if data_dir.is_dir() else []
    if not files:
        raise ValueError("data/ contains no .jsonl dictionary files")
    total = 0
    seen_words: dict[str, str] = {}
    for path in files:
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            raise ValueError(f"{path.name}: UTF-8 BOM is forbidden")
        text = raw.decode("utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if not stripped:
                continue
            obj = json.loads(stripped)
            if not isinstance(obj, dict):
                raise ValueError(f"{path.name}:{lineno}: entry must be a JSON object")
            word = obj.get("word")
            defn = obj.get("definition")
            if not isinstance(word, str) or not word.strip():
                raise ValueError(f"{path.name}:{lineno}: missing or empty 'word'")
            if not isinstance(defn, str) or not defn.strip():
                raise ValueError(f"{path.name}:{lineno}: missing or empty 'definition'")
            if "strokes" in obj and (not isinstance(obj["strokes"], int) or obj["strokes"] <= 0):
                raise ValueError(f"{path.name}:{lineno}: 'strokes' must be a positive integer")
            if "examples" in obj and (
                not isinstance(obj["examples"], list)
                or any(not isinstance(x, str) or not x.strip() for x in obj["examples"])
            ):
                raise ValueError(f"{path.name}:{lineno}: 'examples' must be a list of non-empty strings")
            loc = f"{path.name}:{lineno}"
            if word in seen_words:
                raise ValueError(f"duplicate word {word!r} at {loc} (first seen at {seen_words[word]})")
            seen_words[word] = loc
            total += 1
    return len(files), total


def validate_corpus(corpus_dir: Path = CORPUS_DIR) -> tuple[int, int]:
    files = sorted(corpus_dir.glob("*.txt")) if corpus_dir.is_dir() else []
    lines_total = 0
    for path in files:
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            raise ValueError(f"{path.name}: UTF-8 BOM is forbidden")
        text = raw.decode("utf-8")
        non_empty = [ln for ln in text.splitlines() if ln.strip()]
        if not non_empty:
            raise ValueError(f"{path.name}: corpus file is empty")
        lines_total += len(non_empty)
    return len(files), lines_total


def main() -> int:
    try:
        n_files, n_entries = validate_data()
        c_files, c_lines = validate_corpus()
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    print(f"[OK] Validated {n_files} JSONL file(s) ({n_entries} unique entries) and {c_files} corpus file(s) ({c_lines} lines).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
