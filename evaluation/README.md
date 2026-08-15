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

评测会调用 DeepSeek API 和 MySQL，请先确认 `.env` 配置正确、数据库正在运行。
