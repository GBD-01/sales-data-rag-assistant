# 销售数据智能助手

一个结合 RAG、Memory、Function Calling、SQLTool 和 PythonTool 的销售数据分析智能助手。

用户可以通过自然语言查询销售数据、了解业务指标口径，并生成销售趋势图表。

## 功能特性

- 自动判断知识类问题和数据分析类问题
- 使用 RAG 检索业务规则文档
- 使用 DeepSeek Function Calling 调用工具
- 将自然语言问题转换为只读 SQL
- 查询 MySQL 销售数据库
- 使用 Pandas 和 Matplotlib 生成图表
- 支持会话内 Memory 和上下文追问
- 对缺少上下文的问题主动要求澄清
- 使用 Streamlit 提供网页聊天界面
- 使用只读数据库账户保护业务数据

## 前端页面展示

![销售数据智能助手前端页面](Image/%E5%89%8D%E7%AB%AF%E9%A1%B5%E9%9D%A2%E5%B1%95%E7%A4%BA.png)

## 系统流程

```text
用户问题
   ↓
Memory 上下文补全
   ↓
RouterAgent
   ├─ knowledge
   │    ↓
   │  KnowledgeAgent
   │    ↓
   │  RAG 检索业务文档
   │
   ├─ data
   │    ↓
   │  DataAgent
   │    ├─ SQLTool → MySQL
   │    └─ PythonTool → Pandas / Matplotlib
   │
   └─ clarify
        ↓
      请求用户补充上下文
```

## 项目结构

```text
.
├─ agent/
│  ├─ data_agent.py
│  ├─ knowledge_agent.py
│  └─ router_agent.py
├─ data/
│  ├─ archive/
│  └─ business_rules.md
├─ rag/
│  └─ retriever.py
├─ tools/
│  ├─ sql_tool.py
│  └─ chart_tool.py
├─ tests/
│  ├─ test_sql_tool.py
│  ├─ test_retriever.py
│  └─ test_chart_tool.py
├─ output/
│  └─ charts/
├─ app.py
├─ .env.example
├─ .gitignore
├─ requirements.txt
└─ README.md
```

## 环境要求

- Python 3.10+
- MySQL 8.0+
- DeepSeek API Key

## 安装依赖

创建并激活虚拟环境：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

使用清华 PyPI 镜像安装依赖：

```powershell
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 配置环境变量

复制 `.env.example` 为 `.env`：

```powershell
Copy-Item .env.example .env
```

填写 DeepSeek API Key 和 MySQL 连接信息：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key
DEEPSEEK_MODEL=deepseek-v4-pro

MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=rag_reader
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=sales_analysis
```

不要提交 `.env` 文件。

## 数据库权限

建议为智能助手创建只读 MySQL 账户，并且只授权正式业务表：

```sql
CREATE USER 'rag_reader'@'127.0.0.1'
IDENTIFIED BY 'your_strong_password';

GRANT SELECT
ON sales_analysis.amazon_sales
TO 'rag_reader'@'127.0.0.1';
```

SQLTool 只允许执行单条 `SELECT` 查询，数据库账户也没有写入权限。

## 启动应用

```powershell
python -m streamlit run app.py
```

浏览器访问：

```text
http://localhost:8501
```

## 示例问题

知识类问题：

```text
销售额是如何定义的？
```

```text
销量和订单数量有什么区别？
```

数据分析类问题：

```text
销量最高的五个商品类别是什么？
```

上下文追问：

```text
那按销售额呢？
```

图表问题：

```text
按月份统计非取消订单的销售额，并画一张折线图。
```

## 运行测试

```powershell
python -m pytest -v
```

当前测试覆盖：

- 禁止 UPDATE
- 禁止 DELETE
- 禁止多条 SQL
- 业务规则检索
- 货币规则检索
- Matplotlib 图表生成

## 数据口径

- 销售额使用 `SUM(amount)` 计算
- 销量使用 `SUM(quantity)` 计算
- 订单数量使用 `COUNT(DISTINCT order_id)` 计算
- 默认排除 `Cancelled` 订单
- 金额单位为 INR（印度卢比）
- 不完整月份不能与完整月份直接比较

详细规则参见 `data/business_rules.md`。

## 安全说明

- `.env` 不应提交到代码仓库
- DeepSeek API Key 不应写入源代码
- MySQL 使用只读专用账户
- SQLTool 只允许单条 `SELECT`
- 图表工具不执行模型生成的任意 Python 代码
- 所有业务结论应基于数据库结果或业务文档
