"""Unit tests for Chinese-Dictionary data validation and CLI tools."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "scripts"))

import dict_cli  # noqa: E402
import validate_entries  # noqa: E402


class TestDictionary(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.entries = dict_cli.load_entries()

    def test_validate_data_and_corpus(self) -> None:
        n_files, n_entries = validate_entries.validate_data()
        self.assertGreaterEqual(n_files, 3)
        self.assertGreaterEqual(n_entries, 150)
        c_files, c_lines = validate_entries.validate_corpus()
        self.assertGreaterEqual(c_files, 1)
        self.assertGreaterEqual(c_lines, 5)

    def test_lookup_exact(self) -> None:
        hits = dict_cli.lookup_exact(self.entries, "内核")
        self.assertEqual(len(hits), 1)
        self.assertIn("操作系统", hits[0]["definition"])

    def test_search_pinyin_and_definition(self) -> None:
        pinyin_hits = dict_cli.search_entries(self.entries, "nei4 he2", field="pinyin")
        self.assertTrue(any(h["word"] == "内核" for h in pinyin_hits))

        def_hits = dict_cli.search_entries(self.entries, "操作系统", field="definition")
        self.assertGreaterEqual(len(def_hits), 2)

    def test_search_prefix_and_regex(self) -> None:
        prefix_hits = dict_cli.search_entries(self.entries, "操作", field="word", prefix=True)
        self.assertTrue(any(h["word"] == "操作系统" for h in prefix_hits))

        regex_hits = dict_cli.search_entries(self.entries, r"^[\u4e00-\u9fff]{4}$", field="word", use_regex=True, limit=100)
        self.assertGreaterEqual(len(regex_hits), 40)

    def test_stats_no_duplicates(self) -> None:
        stats = dict_cli.compute_stats(self.entries)
        self.assertEqual(stats["duplicates"], 0)
        self.assertEqual(stats["total_entries"], stats["unique_words"])

    def test_export_formats(self) -> None:
        sample = self.entries[:5]
        as_json = json.loads(dict_cli.export_entries(sample, "json"))
        self.assertEqual(len(as_json), 5)
        as_csv = dict_cli.export_entries(sample, "csv")
        self.assertIn("word,pinyin,pos,category,definition", as_csv)
        as_md = dict_cli.export_entries(sample, "md")
        self.assertIn("| 词条 | 拼音 | 词性 | 释义 |", as_md)

    def test_corpus_frequency(self) -> None:
        top = dict_cli.corpus_char_frequency(top_n=10)
        self.assertEqual(len(top), 10)
        self.assertGreater(top[0][1], 1)


if __name__ == "__main__":
    unittest.main()
