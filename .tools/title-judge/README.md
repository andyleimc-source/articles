# title-judge — 零成本标题生成 + 自评打分

> 2026-11-21 决策更新：取消付费 DeepSeek API 与 `promptfoo` 依赖，改为零额外费用的本地 `agy -p` / 当前 CLI 会话直跑。

## 用法

```bash
# 直接调 agy CLI（吃订阅额度，不花钱）
python3 .tools/title-judge/judge.py editing/<slug>/article.v2.md

# 若已在 agy/Claude 会话中，可只组装 prompt 由当前会话直接打分
python3 .tools/title-judge/judge.py editing/<slug>/article.v2.md --print-prompt
```

## 文件
- `prompt.txt` — 含爆款 DNA few-shot 的评分提示词模板
- `judge.py` — 清洗文章（剥离 H1 与图片标签）并调用 `agy -p` 评分
- `build_config.py` / `promptfooconfig.yaml` — 历史 DeepSeek/promptfoo 配置留档（已停用）
