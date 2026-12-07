# 词典与语料格式规范（FORMAT.md）

## 1. 目录约定

```text
data/       结构化词典条目（UTF-8 无 BOM JSONL）
├── chars.jsonl    常用汉字表（含拼音、部首、笔画、词性、释义、例词）
├── words.jsonl    现代汉语与计算机工程常用词汇
└── idioms.jsonl   常用四字成语（含出处、释义、例句）
corpus/     纯文本中文语料（UTF-8 无 BOM，每行一段）
tools/      词典查询、检索、去重、导出与语料统计工具（dict_cli.py）
scripts/    自动化校验脚本（validate_entries.py）
tests/      单元测试套件（test_dictionary.py）
```

## 2. JSONL 字段定义

每行必须是合法的单行 JSON 对象，编码为 UTF-8（禁止 BOM）：

| 字段 | 必填 | 类型 | 说明 |
|---|---|---|---|
| `word` | 是 | string | 词条本体（汉字、词组或成语），非空，不可重复 |
| `pinyin` | 推荐 | string | 拼音（带声调数字或声调符号，以空格分隔音节） |
| `pos` | 推荐 | string | 词性（`n`/`v`/`adj`/`adv`/`idiom`/`char` 等） |
| `category` | 可选 | string | 分类标签（如 `basic`、`tech`、`idiom`） |
| `definition` | 是 | string | 简体中文核心释义，非空 |
| `radical` | 可选 | string | 汉字部首（仅单字条目） |
| `strokes` | 可选 | integer | 汉字总笔画数（仅单字条目） |
| `origin` | 可选 | string | 成语或典故出处 |
| `examples` | 可选 | list[string] | 用法例词或例句 |
| `source` | 可选 | string | 条目来源标识 |

## 3. 提交校验规则

提交前运行：

```bash
python3 scripts/validate_entries.py
python3 -m unittest discover -s tests -v
```
