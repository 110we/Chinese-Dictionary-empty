#!/usr/bin/env python3
"""Zero-dependency Chinese Dictionary & Corpus CLI and library."""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_DIR = REPO_ROOT / "data"
DEFAULT_CORPUS_DIR = REPO_ROOT / "corpus"

HAN_RE = re.compile(r"[\u4e00-\u9fff]")


def load_entries(data_dir: Path = DEFAULT_DATA_DIR) -> list[dict]:
    entries: list[dict] = []
    if not data_dir.is_dir():
        return entries
    for path in sorted(data_dir.glob("*.jsonl")):
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            raise ValueError(f"UTF-8 BOM detected in {path}")
        for lineno, line in enumerate(raw.decode("utf-8").splitlines(), 1):
            stripped = line.strip()
            if not stripped:
                continue
            obj = json.loads(stripped)
            if not isinstance(obj, dict) or not obj.get("word") or not obj.get("definition"):
                raise ValueError(f"{path.name}:{lineno}: missing required 'word' or 'definition'")
            obj.setdefault("_file", path.name)
            entries.append(obj)
    return entries


def lookup_exact(entries: Iterable[dict], word: str) -> list[dict]:
    target = word.strip()
    return [e for e in entries if e.get("word") == target]


def search_entries(
    entries: Iterable[dict],
    query: str,
    *,
    field: str = "all",
    prefix: bool = False,
    use_regex: bool = False,
    category: str | None = None,
    limit: int = 50,
) -> list[dict]:
    q = query.strip()
    if not q:
        return []
    pattern = re.compile(q, re.IGNORECASE) if use_regex else None
    q_lower = q.lower()
    results: list[dict] = []

    for e in entries:
        if category and e.get("category") != category:
            continue
        fields_to_check: list[str]
        if field == "word":
            fields_to_check = [str(e.get("word", ""))]
        elif field == "pinyin":
            fields_to_check = [str(e.get("pinyin", ""))]
        elif field == "definition":
            fields_to_check = [str(e.get("definition", ""))]
        else:
            fields_to_check = [
                str(e.get("word", "")),
                str(e.get("pinyin", "")),
                str(e.get("definition", "")),
                str(e.get("origin", "")),
                " ".join(str(x) for x in e.get("examples", []) if isinstance(x, str)),
            ]

        matched = False
        for text in fields_to_check:
            if use_regex and pattern is not None:
                if pattern.search(text):
                    matched = True
                    break
            elif prefix:
                if text.lower().startswith(q_lower):
                    matched = True
                    break
            else:
                if q_lower in text.lower():
                    matched = True
                    break
        if matched:
            results.append(e)
            if len(results) >= limit:
                break
    return results


def compute_stats(entries: list[dict]) -> dict:
    by_file = Counter(e.get("_file", "unknown") for e in entries)
    by_pos = Counter(e.get("pos", "unspecified") for e in entries)
    by_category = Counter(e.get("category", "uncategorized") for e in entries)
    unique_words = len({e["word"] for e in entries})
    return {
        "total_entries": len(entries),
        "unique_words": unique_words,
        "duplicates": len(entries) - unique_words,
        "by_file": dict(sorted(by_file.items())),
        "by_pos": dict(sorted(by_pos.items())),
        "by_category": dict(sorted(by_category.items())),
    }


def deduplicate_entries(entries: Iterable[dict]) -> list[dict]:
    seen: set[str] = set()
    out: list[dict] = []
    for e in entries:
        w = e["word"]
        if w not in seen:
            seen.add(w)
            clean = {k: v for k, v in e.items() if not k.startswith("_")}
            out.append(clean)
    return out


def export_entries(entries: Iterable[dict], fmt: str) -> str:
    clean = [{k: v for k, v in e.items() if not k.startswith("_")} for e in entries]
    if fmt == "json":
        return json.dumps(clean, ensure_ascii=False, indent=2) + "\n"
    if fmt == "jsonl":
        return "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in clean)
    if fmt == "csv":
        buf = io.StringIO()
        writer = csv.DictWriter(
            buf,
            fieldnames=["word", "pinyin", "pos", "category", "definition", "origin", "examples"],
            extrasaction="ignore",
        )
        writer.writeheader()
        for e in clean:
            row = dict(e)
            if isinstance(row.get("examples"), list):
                row["examples"] = " | ".join(str(x) for x in row["examples"])
            writer.writerow(row)
        return buf.getvalue()
    if fmt == "md":
        lines = ["| 词条 | 拼音 | 词性 | 释义 |", "|---|---|---|---|"]
        for e in clean:
            word = str(e.get("word", "")).replace("|", "\\|")
            pinyin = str(e.get("pinyin", "")).replace("|", "\\|")
            pos = str(e.get("pos", "")).replace("|", "\\|")
            defn = str(e.get("definition", "")).replace("|", "\\|")
            lines.append(f"| {word} | {pinyin} | {pos} | {defn} |")
        return "\n".join(lines) + "\n"
    raise ValueError(f"Unsupported export format: {fmt}")


def corpus_char_frequency(corpus_dir: Path = DEFAULT_CORPUS_DIR, top_n: int = 20) -> list[tuple[str, int]]:
    counter: Counter[str] = Counter()
    if not corpus_dir.is_dir():
        return []
    for path in sorted(corpus_dir.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        counter.update(HAN_RE.findall(text))
    return counter.most_common(top_n)


def format_entry_human(e: dict) -> str:
    parts = [f"【{e['word']}】"]
    if e.get("pinyin"):
        parts.append(f"[{e['pinyin']}]")
    if e.get("pos"):
        parts.append(f"({e['pos']})")
    line = " ".join(parts) + f" {e['definition']}"
    if e.get("origin"):
        line += f"\n  出处：{e['origin']}"
    if e.get("examples"):
        line += f"\n  例：{'；'.join(e['examples'])}"
    return line


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="中文词典与语料命令行工具")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR, help="词典 JSONL 目录")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_lookup = sub.add_parser("lookup", help="按词条精确查询")
    p_lookup.add_argument("word", help="待查询汉字、词语或成语")
    p_lookup.add_argument("--json", action="store_true", dest="as_json", help="输出 JSON")

    p_search = sub.add_parser("search", help="模糊/前缀/正则检索词条")
    p_search.add_argument("query", help="检索关键词或正则表达式")
    p_search.add_argument("--field", choices=["all", "word", "pinyin", "definition"], default="all")
    p_search.add_argument("--prefix", action="store_true", help="前缀匹配")
    p_search.add_argument("--regex", action="store_true", help="正则表达式匹配")
    p_search.add_argument("--category", help="按分类筛选")
    p_search.add_argument("--limit", type=int, default=20, help="最多返回条数")
    p_search.add_argument("--json", action="store_true", dest="as_json", help="输出 JSON")

    sub.add_parser("stats", help="输出词典统计信息")

    p_export = sub.add_parser("export", help="导出词典为 json/jsonl/csv/md")
    p_export.add_argument("--format", choices=["json", "jsonl", "csv", "md"], default="json")
    p_export.add_argument("-o", "--output", type=Path, help="输出文件路径（默认标准输出）")

    p_corpus = sub.add_parser("corpus-freq", help="统计语料高频汉字")
    p_corpus.add_argument("--corpus-dir", type=Path, default=DEFAULT_CORPUS_DIR)
    p_corpus.add_argument("--top", type=int, default=20)

    args = parser.parse_args(argv)
    entries = load_entries(args.data_dir)

    if args.cmd == "lookup":
        hits = lookup_exact(entries, args.word)
        if args.as_json:
            print(json.dumps([{k: v for k, v in h.items() if not k.startswith("_")} for h in hits], ensure_ascii=False, indent=2))
        elif not hits:
            print(f"未找到词条：{args.word}", file=sys.stderr)
            return 1
        else:
            for h in hits:
                print(format_entry_human(h))
        return 0

    if args.cmd == "search":
        hits = search_entries(
            entries,
            args.query,
            field=args.field,
            prefix=args.prefix,
            use_regex=args.regex,
            category=args.category,
            limit=args.limit,
        )
        if args.as_json:
            print(json.dumps([{k: v for k, v in h.items() if not k.startswith("_")} for h in hits], ensure_ascii=False, indent=2))
        elif not hits:
            print(f"无匹配结果：{args.query}")
        else:
            for h in hits:
                print(format_entry_human(h))
        return 0

    if args.cmd == "stats":
        print(json.dumps(compute_stats(entries), ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "export":
        rendered = export_entries(deduplicate_entries(entries), args.format)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8")
            print(f"已导出到 {args.output}")
        else:
            sys.stdout.write(rendered)
        return 0

    if args.cmd == "corpus-freq":
        top = corpus_char_frequency(args.corpus_dir, top_n=args.top)
        for ch, cnt in top:
            print(f"{ch}\t{cnt}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
