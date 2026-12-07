# 词典与语料条目格式规范（JSONL）

`data/` 目录下的词典文件推荐使用 UTF-8 JSONL（每行一条词条 JSON）：

```json
{"word": "示例", "pinyin": "shi4 li4", "pos": "n", "definition": "可供参考的样例"}
```

必填字段：`word`（非空字符串）、`definition`（非空字符串）；可选字段：`pinyin`、`pos`、`examples`、`source`。
