# Summary Template

Codex should use this structure for `summary.md`:

```markdown
# 视频总结

## 核心主题
- 1-3 句概括视频主要内容

## 关键要点
- 按主题整理的要点列表

## 重要细节
- 关键例子、定义、步骤、结论或限制条件

## 术语/名词
- 术语：简短解释
```

`artifacts/summary.json` should mirror the same structure:

```json
{
  "title": "视频标题",
  "core_theme": "1-3 句中文概括",
  "key_points": [
    "要点 1",
    "要点 2"
  ],
  "important_details": [
    "细节 1",
    "细节 2"
  ],
  "terminology": [
    {
      "term": "术语",
      "description": "简短解释"
    }
  ]
}
```

Rules:

- Always write Chinese
- Only summarize what the transcript supports
- If a section is unsupported, write a conservative statement instead of guessing
