# Chinese-Dictionary-empty

中文词典与语料资料库（当前为空仓库，尚未填充）。

## 使用方法

暂无内容可运行。建议的目录约定：

```text
data/      词典条目（每行一词，或 JSON：词条 / 拼音 / 释义）
corpus/    语料原文（按来源分子目录）
tools/     导入、去重、校验脚本
```

## 贡献方式

1. 先提交目录结构与格式说明（FORMAT.md）
2. 再分批提交词条 / 语料，单次提交不超过 5000 条
3. 提交前做去重与编码校验（UTF-8、无 BOM）

## 发行版

- 最新正式发行版：[`v1.0.0`](https://github.com/110we/Chinese-Dictionary-empty/releases/tag/v1.0.0)（含完整发行包与 `SHA256SUMS.txt` 校验清单）。
