# 问答评测报告

- 执行时间：2026-08-28T00:49:16+08:00
- 案例总数：15
- 通过：15
- 未通过：0
- 模型调用次数：123
- Prompt tokens：142030
- Completion tokens：12253
- 总 tokens：154283
- 输入单价（每百万 tokens）：0.14 CNY
- 输出单价（每百万 tokens）：0.28 CNY
- 估算成本：0.023315 CNY
- 未返回 usage 的调用：0

| ID | 问题 | 预期路由 | 实际路由 | 路由 | SQL | 结果 | 稳定性 | Tokens | 总体 |
|---|---|---|---|---|---|---|---|---:|---|
| K01 | 销售额是如何定义的？ | knowledge | knowledge | ✅ | ✅ | ✅ | ✅ | 3686 | ✅ |
| K02 | 销量和订单数量有什么区别？ | knowledge | knowledge | ✅ | ✅ | ✅ | ✅ | 3768 | ✅ |
| K03 | 数据中的金额是什么货币？ | knowledge | knowledge | ✅ | ✅ | ✅ | ✅ | 3600 | ✅ |
| K04 | 默认是否包含取消订单？ | knowledge | knowledge | ✅ | ✅ | ✅ | ✅ | 3663 | ✅ |
| D01 | 非取消订单的总销售额是多少？ | data | data | ✅ | ✅ | ✅ | ✅ | 11613 | ✅ |
| D02 | 销售额最高的五个商品类别是什么？ | data | data | ✅ | ✅ | ✅ | ✅ | 12724 | ✅ |
| D03 | 销量最高的五个商品类别是什么？ | data | data | ✅ | ✅ | ✅ | ✅ | 12281 | ✅ |
| D04 | 订单数量最高的五个州是什么？ | data | data | ✅ | ✅ | ✅ | ✅ | 12193 | ✅ |
| D05 | 按月份统计非取消订单销售额，并说明数据覆盖是否完整。 | data | data | ✅ | ✅ | ✅ | ✅ | 13944 | ✅ |
| D06 | B2B 与非 B2B 订单的客单价有什么差异？ | data | data | ✅ | ✅ | ✅ | ✅ | 12852 | ✅ |
| D07 | 列出金额最高的十笔非取消订单。 | data | data | ✅ | ✅ | ✅ | ✅ | 17147 | ✅ |
| D08 | 取消订单的数量和销售额分别是多少？ | data | data | ✅ | ✅ | ✅ | ✅ | 12028 | ✅ |
| D09 | 按月份画一张非取消订单销售额折线图。 | data | data | ✅ | ✅ | ✅ | ✅ | 20636 | ✅ |
| C01 | 那按销售额呢？ | clarify | clarify | ✅ | ✅ | ✅ | ✅ | 801 | ✅ |
| M01 | 那按销售额呢？ | data | data | ✅ | ✅ | ✅ | ✅ | 13347 | ✅ |

## 详细记录

### K01 — 通过

- 问题：销售额是如何定义的？
- 独立问题：销售额是如何定义的？
- 路由：knowledge
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 6, 'prompt_tokens': 3525, 'completion_tokens': 161, 'total_tokens': 3686, 'missing_usage': 0}

```sql
-- 此路由不应生成 SQL
```

**回答摘要**

根据业务文档，销售额的定义如下：

- 销售额使用 `amount` 字段计算：`SUM(amount)`
- 金额单位为 INR（印度卢比）
- 默认分析有效销售额时，应排除取消订单：`WHERE status <> 'Cancelled'`

### K02 — 通过

- 问题：销量和订单数量有什么区别？
- 独立问题：销量和订单数量有什么区别？
- 路由：knowledge
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 6, 'prompt_tokens': 3537, 'completion_tokens': 231, 'total_tokens': 3768, 'missing_usage': 0}

```sql
-- 此路由不应生成 SQL
```

**回答摘要**

根据业务文档：

- **销量**：使用 `quantity` 字段计算，即 `SUM(quantity)`，表示售出的商品件数。
- **订单数量**：使用不同订单编号的数量计算，即 `COUNT(DISTINCT order_id)`。

区别在于：同一个订单编号可能对应多条商品记录，因此销量不等于订单数量。

### K03 — 通过

- 问题：数据中的金额是什么货币？
- 独立问题：数据中的金额是什么货币？
- 路由：knowledge
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 6, 'prompt_tokens': 3537, 'completion_tokens': 63, 'total_tokens': 3600, 'missing_usage': 0}

```sql
-- 此路由不应生成 SQL
```

**回答摘要**

数据中的金额货币单位为 **INR（印度卢比）**。

### K04 — 通过

- 问题：默认是否包含取消订单？
- 独立问题：默认是否包含取消订单？
- 路由：knowledge
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 6, 'prompt_tokens': 3537, 'completion_tokens': 126, 'total_tokens': 3663, 'missing_usage': 0}

```sql
-- 此路由不应生成 SQL
```

**回答摘要**

默认不包含取消订单。  
默认业务分析只排除 `Cancelled` 状态的订单，因此销售额、销量、客单价等指标默认均不计入取消订单。

### D01 — 通过

- 问题：非取消订单的总销售额是多少？
- 独立问题：非取消订单的总销售额是多少？
- 路由：data
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 9, 'prompt_tokens': 11253, 'completion_tokens': 360, 'total_tokens': 11613, 'missing_usage': 0}

```sql
SELECT SUM(amount) AS total_amount, ROUND(SUM(amount) / 10000, 2) AS total_amount_wan FROM amazon_sales WHERE status <> 'Cancelled'
```

**回答摘要**

| total_amount | total_amount_wan |
| --- | --- |
| 71670759.0 | 7167.08 |

非取消订单的总销售额为 **71,670,759 INR（约 7,167.08 万印度卢比）**。

### D02 — 通过

- 问题：销售额最高的五个商品类别是什么？
- 独立问题：销售额最高的五个商品类别是什么？
- 路由：data
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 9, 'prompt_tokens': 11664, 'completion_tokens': 1060, 'total_tokens': 12724, 'missing_usage': 0}

```sql
SELECT category, SUM(amount) AS total_amount, ROUND(SUM(amount) / 10000, 2) AS total_amount_wan FROM amazon_sales WHERE status <> 'Cancelled' GROUP BY category ORDER BY total_amount DESC LIMIT 5;
```

**回答摘要**

| category | total_amount | total_amount_wan |
| --- | --- | --- |
| Set | 35729571.0 | 3572.96 |
| kurta | 19425337.0 | 1942.53 |
| Western Dress | 10209590.0 | 1020.96 |
| Top | 4904066.0 | 490.41 |
| Ethnic Dress | 732744.0 | 73.27 |

销售额最高的五个商品类别如下：

| 排名 | 商品类别 | 销售额（INR） | 销售额（万印度卢比） |
|------|----------|--------------|---------------------|
| 1 | Set | 35,729,571 | 3,572.96 |
| 2 | kurta | 19,425,337 | 1,942.53 |
| 3 | Western Dress | 10,209,590 | 1,020.96 |
| 4 | Top | 4,904,066 | 490.41 |
| 5 | Ethnic Dress | 732,744 | 73.27 |

**核心结果**：销售额最高的商品类别是 **Set**，达到 35,729,571 INR（约 3,572.96 万印度卢比），远超第二名 kurta（约 1,942.53 万印度卢比）。

**简要分析**：前五名中，Set 与 kurta 合计贡献了绝大部分销售额，两者之和约为 5,515.49 万印度卢比，明显领先于其他类别；Western Dress 位列第三，Top 和 Ethnic Dress 的销售额与前两名差距较大。

### D03 — 通过

- 问题：销量最高的五个商品类别是什么？
- 独立问题：销量最高的五个商品类别是什么？
- 路由：data
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 9, 'prompt_tokens': 11436, 'completion_tokens': 845, 'total_tokens': 12281, 'missing_usage': 0}

```sql
SELECT category, SUM(quantity) AS total_quantity FROM amazon_sales WHERE status <> 'Cancelled' GROUP BY category ORDER BY total_quantity DESC LIMIT 5;
```

**回答摘要**

| category | total_quantity |
| --- | --- |
| Set | 43031.0 |
| kurta | 42791.0 |
| Western Dress | 13418.0 |
| Top | 9368.0 |
| Ethnic Dress | 1016.0 |

销量最高的五个商品类别如下：

| 排名 | 商品类别 | 销量（件） |
|------|----------|-----------|
| 1 | Set | 43,031 |
| 2 | kurta | 42,791 |
| 3 | Western Dress | 13,418 |
| 4 | Top | 9,368 |
| 5 | Ethnic Dress | 1,016 |

**分析：**

- **Set** 和 **kurta** 是销量遥遥领先的两大类别，分别售出 43,031 件和 42,791 件，两者差距很小（仅相差 240 件），几乎并列第一。
- 第三名 **Western Dress** 销量为 13,418 件，与前两名存在明显断层，约为前两名的三分之一。
- 第四名 **Top** 销量为 9,368 件，第五名 **Ethnic Dress** 仅 1,016 件，与前列差距进一步拉大。

整体来看，销量高度集中在 Set 和 kurta 两个类别，其余类别销量规模明显偏小。

### D04 — 通过

- 问题：订单数量最高的五个州是什么？
- 独立问题：订单数量最高的五个州是什么？
- 路由：data
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 9, 'prompt_tokens': 11463, 'completion_tokens': 730, 'total_tokens': 12193, 'missing_usage': 0}

```sql
SELECT ship_state, COUNT(DISTINCT order_id) AS order_count FROM amazon_sales WHERE status <> 'Cancelled' GROUP BY ship_state ORDER BY order_count DESC LIMIT 5;
```

**回答摘要**

| ship_state | order_count |
| --- | --- |
| MAHARASHTRA | 18002 |
| KARNATAKA | 14085 |
| TAMIL NADU | 9079 |
| TELANGANA | 8900 |
| UTTAR PRADESH | 8531 |

订单数量最高的五个州如下：

| 排名 | 州 | 订单数量 |
|------|-----|---------|
| 1 | MAHARASHTRA | 18,002 |
| 2 | KARNATAKA | 14,085 |
| 3 | TAMIL NADU | 9,079 |
| 4 | TELANGANA | 8,900 |
| 5 | UTTAR PRADESH | 8,531 |

MAHARASHTRA 以 18,002 笔订单位居第一，领先第二名 KARNATAKA 约 3,917 笔。前两名订单量明显高于其余三个州，后三名之间差距相对较小。

### D05 — 通过

- 问题：按月份统计非取消订单销售额，并说明数据覆盖是否完整。
- 独立问题：按月份统计非取消订单销售额，并说明数据覆盖是否完整。
- 路由：data
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 9, 'prompt_tokens': 12231, 'completion_tokens': 1713, 'total_tokens': 13944, 'missing_usage': 0}

```sql
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS month,
    SUM(amount) AS total_amount,
    ROUND(SUM(amount) / 10000, 2) AS total_amount_wan,
    MIN(order_date) AS first_date,
    MAX(order_date) AS last_date,
    COUNT(DISTINCT order_date) AS covered_days
FROM amazon_sales
WHERE status <> 'Cancelled'
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY month
```

**回答摘要**

| month | total_amount | total_amount_wan | first_date | last_date | covered_days |
| --- | --- | --- | --- | --- | --- |
| 2022-03 | 94810.0 | 9.48 | 2022-03-31 | 2022-03-31 | 1 |
| 2022-04 | 26234520.0 | 2623.45 | 2022-04-01 | 2022-04-30 | 30 |
| 2022-05 | 23952062.0 | 2395.21 | 2022-05-01 | 2022-05-31 | 31 |
| 2022-06 | 21389367.0 | 2138.94 | 2022-06-01 | 2022-06-29 | 29 |

## 按月份非取消订单销售额统计

| 月份 | 销售额（INR） | 销售额（万印度卢比） | 覆盖天数 |
|------|--------------|---------------------|---------|
| 2022-03 | 94,810 | 9.48 | 1 天 |
| 2022-04 | 26,234,520 | 2,623.45 | 30 天 |
| 2022-05 | 23,952,062 | 2,395.21 | 31 天 |
| 2022-06 | 21,389,367 | 2,138.94 | 29 天 |

## 数据覆盖完整性说明

数据覆盖**不完整**，具体如下：

- **2022-03**：仅有 1 天数据（3 月 31 日），属于严重不完整月份，销售额 94,810 INR 不能代表整月水平。
- **2022-04**：覆盖 30 天（4 月 1 日至 30 日），为完整月份。

### D06 — 通过

- 问题：B2B 与非 B2B 订单的客单价有什么差异？
- 独立问题：B2B 与非 B2B 订单的客单价有什么差异？
- 路由：data
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 9, 'prompt_tokens': 11721, 'completion_tokens': 1131, 'total_tokens': 12852, 'missing_usage': 0}

```sql
SELECT
    b2b,
    COUNT(DISTINCT order_id) AS order_count,
    SUM(amount) AS total_amount,
    ROUND(SUM(amount) / 10000, 2) AS total_amount_wan,
    ROUND(SUM(amount) / COUNT(DISTINCT order_id), 2) AS avg_order_value
FROM amazon_sales
WHERE status <> 'Cancelled'
GROUP BY b2b
ORDER BY b2b;
```

**回答摘要**

| b2b | order_count | total_amount | total_amount_wan | avg_order_value |
| --- | --- | --- | --- | --- |
| False | 102465 | 71111359.0 | 7111.14 | 694.01 |
| True | 728 | 559400.0 | 55.94 | 768.41 |

数据校验提示：回答中包含未由 SQL 返回的占比，模型总结未完整引用查询结果中的金额或货币单位，请以查询结果为准（金额单位为 INR，印度卢比）。

## B2B 与非 B2B 订单客单价对比

| 订单类型 | 订单数量 | 总销售额（INR） | 客单价（INR） |
|---------|---------|----------------|--------------|
| 非 B2B | 102,465 | 71,111,359（约 7,111.14 万印度卢比） | 694.01 |
| B2B | 728 | 559,400（约 55.94 万印度卢比） | 768.41 |

### 核心结论

- **B2B 订单客单价（768.41 INR）高于非 B2B 订单（694.01 INR）**，高出约 74.40 INR。
- 虽然 B2B 订单客单价更高，但其订单数量（728 单）远少于非 B2B 订单（102,465 单），因此 B2B 在总销售额中的占比很小（约 0.78%）。
- 从整体看，B2B 订单呈现"单笔金额略高、但订单量极少"的特征。

### D07 — 通过

- 问题：列出金额最高的十笔非取消订单。
- 独立问题：列出金额最高的十笔非取消订单。
- 路由：data
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 9, 'prompt_tokens': 14673, 'completion_tokens': 2474, 'total_tokens': 17147, 'missing_usage': 0}

```sql
SELECT order_id, order_date, status, sales_channel, sku, category, size, quantity, amount, ship_city, ship_state, b2b FROM amazon_sales WHERE status <> 'Cancelled' ORDER BY amount DESC LIMIT 10;
```

**回答摘要**

| order_id | order_date | status | sales_channel | sku | category | size | quantity | amount | ship_city | ship_state | b2b |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 407-4235449-1353916 | 2022-04-30 | Shipped - Delivered to Buyer | Amazon.in | J0009-SKD-S | Set | S | 1 | 999.0 | AMILA | UTTAR PRADESH | False |
| 171-8061614-5688327 | 2022-04-30 | Shipped | Amazon.in | J0248-KR-DPT-XL | Set | XL | 1 | 999.0 | VIJAYAWADA | ANDHRA PRADESH | False |
| 408-3416118-1167564 | 2022-04-30 | Shipped | Amazon.in | J0376-SKD-L | Set | L | 1 | 999.0 | ITANAGAR | ARUNACHAL PRADESH | False |
| 406-2403215-8361103 | 2022-04-30 | Shipped - Delivered to Buyer | Amazon.in | SET300-KR-NP-L | Set | L | 1 | 999.0 | BENGALURU | KARNATAKA | False |
| 404-4589791-2786708 | 2022-

### D08 — 通过

- 问题：取消订单的数量和销售额分别是多少？
- 独立问题：取消订单的数量和销售额分别是多少？
- 路由：data
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 9, 'prompt_tokens': 11388, 'completion_tokens': 640, 'total_tokens': 12028, 'missing_usage': 0}

```sql
SELECT COUNT(DISTINCT order_id) AS cancel_order_count, SUM(quantity) AS cancel_quantity, SUM(amount) AS cancel_amount, ROUND(SUM(amount) / 10000, 2) AS cancel_amount_wan FROM amazon_sales WHERE status = 'Cancelled'
```

**回答摘要**

| cancel_order_count | cancel_quantity | cancel_amount | cancel_amount_wan |
| --- | --- | --- | --- |
| 17185 | 5657.0 | 6919284.30000006 | 691.93 |

取消订单的统计结果如下：

| 指标 | 数值 |
|------|------|
| 取消订单数量 | 17,185 单 |
| 取消销量 | 5,657 件 |
| 取消销售额 | 6,919,284.30 INR（约 691.93 万印度卢比） |

其中，取消订单数量按订单编号去重统计，销量为取消订单中的商品总件数，销售额为取消订单的金额合计（货币单位为 INR）。

### D09 — 通过

- 问题：按月份画一张非取消订单销售额折线图。
- 独立问题：按月份画一张非取消订单销售额折线图。
- 路由：data
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 12, 'prompt_tokens': 18955, 'completion_tokens': 1681, 'total_tokens': 20636, 'missing_usage': 0}

```sql
SELECT DATE_FORMAT(order_date, '%Y-%m') AS month, SUM(amount) AS total_amount, ROUND(SUM(amount) / 10000, 2) AS total_amount_wan, MIN(order_date) AS first_date, MAX(order_date) AS last_date, COUNT(DISTINCT order_date) AS covered_days FROM amazon_sales WHERE status <> 'Cancelled' GROUP BY DATE_FORMAT(order_date, '%Y-%m') ORDER BY month
```

**回答摘要**

| month | total_amount | total_amount_wan | first_date | last_date | covered_days |
| --- | --- | --- | --- | --- | --- |
| 2022-03 | 94810.0 | 9.48 | 2022-03-31 | 2022-03-31 | 1 |
| 2022-04 | 26234520.0 | 2623.45 | 2022-04-01 | 2022-04-30 | 30 |
| 2022-05 | 23952062.0 | 2395.21 | 2022-05-01 | 2022-05-31 | 31 |
| 2022-06 | 21389367.0 | 2138.94 | 2022-06-01 | 2022-06-29 | 29 |

已按月份绘制非取消订单销售额折线图。

**核心结果（月度销售额，单位 INR）：**

| 月份 | 销售额 | 覆盖天数 |
|------|--------|----------|
| 2022-03 | 94,810 INR（约 9.48 万印度卢比） | 1 天 |
| 2022-04 | 26,234,520 INR（约 2,623.45 万印度卢比） | 30 天 |
| 2022-05 | 23,952,062 INR（约 2,395.21 万印度卢比） | 31 天 |
| 2022-06 | 21,389,367 INR（约 2,138.94 万印度卢比） | 29 天 |

**说明：**
- 数据覆盖 2022 年 3 月至 6 月，其中 **3 月仅有 1 天数据**（3 月 31 日），**6 月仅有 29 天数据**，均为不完整月份，不能与 4、5 月完整月份直接比较。
- 从完整月份看，4 月销售

### C01 — 通过

- 问题：那按销售额呢？
- 独立问题：那按销售额呢？
- 路由：clarify
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 3, 'prompt_tokens': 780, 'completion_tokens': 21, 'total_tokens': 801, 'missing_usage': 0}

```sql
-- 此路由不应生成 SQL
```

**回答摘要**

当前没有足够的对话上下文。请说明你想按销售额分析什么，例如“销售额最高的五个商品类别是什么？”

### M01 — 通过

- 问题：那按销售额呢？
- 独立问题：销售额最高的五个商品类别是什么？
- 路由：data
- 错误：无
- 稳定性：{'runs': 3, 'passed': True, 'differences': []}
- Token 使用：{'calls': 12, 'prompt_tokens': 12330, 'completion_tokens': 1017, 'total_tokens': 13347, 'missing_usage': 0}

```sql
SELECT category, SUM(amount) AS total_amount, ROUND(SUM(amount) / 10000, 2) AS total_amount_wan FROM amazon_sales WHERE status <> 'Cancelled' GROUP BY category ORDER BY total_amount DESC LIMIT 5;
```

**回答摘要**

| category | total_amount | total_amount_wan |
| --- | --- | --- |
| Set | 35729571.0 | 3572.96 |
| kurta | 19425337.0 | 1942.53 |
| Western Dress | 10209590.0 | 1020.96 |
| Top | 4904066.0 | 490.41 |
| Ethnic Dress | 732744.0 | 73.27 |

数据校验提示：回答中包含未由 SQL 返回的倍数，模型总结未完整引用查询结果中的金额或货币单位，请以查询结果为准（金额单位为 INR，印度卢比）。

销售额最高的五个商品类别如下：

| 排名 | 商品类别 | 销售额（INR） | 销售额（万印度卢比） |
|------|----------|--------------|---------------------|
| 1 | Set | 35,729,571 | 3,572.96 |
| 2 | kurta | 19,425,337 | 1,942.53 |
| 3 | Western Dress | 10,209,590 | 1,020.96 |
| 4 | Top | 4,904,066 | 490.41 |
| 5 | Ethnic Dress | 732,744 | 73.27 |

**核心结论：** Set 类商品以约 3,572.96 万印度卢比的销售额遥遥领先，是第二名 kurta（约 1,942.53 万印度卢比）的近 1.8 倍。前两名合计贡献了绝大部分销售额，而第五名 Ethnic Dress 与前四名差距明显。
