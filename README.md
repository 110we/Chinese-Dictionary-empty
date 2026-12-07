# Chinese-Dictionary（中文词典与语料资料库）

结构化中文词典、成语库、基础语料与零依赖 Python 检索/统计命令行工具集（UTF-8 无 BOM）。

## 目录结构

```text
data/
├── chars.jsonl        常用汉字（100 条，含拼音、部首、笔画、释义、例词）
├── words.jsonl        现代汉语与计算机工程常用词（68 条）
└── idioms.jsonl       常用四字成语（45 条，含出处、释义、例句）
corpus/
└── samples.txt        中文工程与通用示例语料
tools/
└── dict_cli.py        零依赖 CLI：精确查询、模糊/拼音/前缀/正则检索、统计、导出、字频分析
scripts/
└── validate_entries.py UTF-8 无 BOM、Schema 与全库去重校验脚本
tests/
└── test_dictionary.py 自动化单元测试套件
docs/
├── FORMAT.md          目录与字段格式说明
└── SCHEMA.md          JSONL 字段速查
```

## 快速开始（Python 3.10+，零第三方依赖）

```bash
# 校验全部词典与语料
python3 scripts/validate_entries.py

# 运行单元测试
python3 -m unittest discover -s tests -v

# 精确查词
python3 tools/dict_cli.py lookup 内核

# 拼音 / 释义 / 前缀 / 正则检索
python3 tools/dict_cli.py search "nei4 he2" --field pinyin
python3 tools/dict_cli.py search 操作 --field word --prefix
python3 tools/dict_cli.py search "^[\u4e00-\u9fff]{4}$" --field word --regex --limit 10

# 查看词典统计与语料字频
python3 tools/dict_cli.py stats
python3 tools/dict_cli.py corpus-freq --top 10

# 导出为 JSON / CSV / Markdown
python3 tools/dict_cli.py export --format md -o build/dictionary.md
```

## 贡献方式

1. 遵循 [docs/FORMAT.md](docs/FORMAT.md) 与 [docs/SCHEMA.md](docs/SCHEMA.md) 字段规范
2. 分批提交词条 / 语料，单次提交不超过 5000 条
3. 提交前确保 `python3 scripts/validate_entries.py` 与单元测试全部通过（UTF-8、无 BOM、无重复词条）

## 发行版

- 最新正式发行版：[`v1.1.0`](https://github.com/110we/Chinese-Dictionary-empty/releases/tag/v1.1.0)（含 213 条结构化词典数据、语料、CLI 工具、单测 CI 与 `SHA256SUMS.txt` 校验清单）。
