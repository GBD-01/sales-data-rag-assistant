# 问答评测

本目录包含 15 个端到端问答案例，用于检查路由、SQL 生成和回答结果。

## 执行

在项目根目录运行：

```powershell
.\.venv\Scripts\python.exe .\evaluation\run_evaluation.py
```

执行后生成：

- `results.json`：完整机器可读记录，包括实际路由、SQL、回答和各项检查。
- `report.md`：便于人工审阅的汇总报告。

如需检查同一问题的重复运行一致性，可将每个案例运行 3 次：

```powershell
.\.venv\Scripts\python.exe .\evaluation\run_evaluation.py --stability-runs 3
```

报告会比较每次运行的路由、独立问题、SQL 和回答中的关键数值。

## Token 与成本评估

评测会读取模型响应中的 `prompt_tokens`、`completion_tokens` 和 `total_tokens`，并写入
`results.json` 与 `report.md`。单价按“每百万 tokens”传入，价格仅用于估算，不会修改模型配置：

```powershell
.\.venv\Scripts\python.exe .\evaluation\run_evaluation.py --stability-runs 3 --input-price 0.14 --output-price 0.28 --currency USD
```

将 `--input-price` 和 `--output-price` 替换为你所用模型/套餐的实际单价；也可以使用环境变量
`TOKEN_INPUT_PRICE_PER_MILLION`、`TOKEN_OUTPUT_PRICE_PER_MILLION` 和 `TOKEN_PRICE_CURRENCY`。

评测会调用 DeepSeek API 和 MySQL，请先确认 `.env` 配置正确、数据库正在运行。
