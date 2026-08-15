# 问答评测报告

- 执行时间：2026-08-15T22:15:14+08:00
- 案例总数：15
- 通过：14
- 未通过：1

| ID | 问题 | 预期路由 | 实际路由 | 路由 | SQL | 结果 | 总体 |
|---|---|---|---|---|---|---|---|
| K01 | 销售额是如何定义的？ | knowledge | knowledge | ✅ | ✅ | ✅ | ✅ |
| K02 | 销量和订单数量有什么区别？ | knowledge | knowledge | ✅ | ✅ | ✅ | ✅ |
| K03 | 数据中的金额是什么货币？ | knowledge | knowledge | ✅ | ✅ | ✅ | ✅ |
| K04 | 默认是否包含取消订单？ | knowledge | knowledge | ✅ | ✅ | ✅ | ✅ |
| D01 | 非取消订单的总销售额是多少？ | data | data | ✅ | ✅ | ✅ | ✅ |
| D02 | 销售额最高的五个商品类别是什么？ | data | data | ✅ | ✅ | ✅ | ✅ |
| D03 | 销量最高的五个商品类别是什么？ | data | data | ✅ | ✅ | ✅ | ✅ |
| D04 | 订单数量最高的五个州是什么？ | data | data | ✅ | ✅ | ✅ | ✅ |
| D05 | 按月份统计非取消订单销售额，并说明数据覆盖是否完整。 | data | data | ✅ | ❌ | ✅ | ❌ |
| D06 | B2B 与非 B2B 订单的客单价有什么差异？ | data | data | ✅ | ✅ | ✅ | ✅ |
| D07 | 列出金额最高的十笔非取消订单。 | data | data | ✅ | ✅ | ✅ | ✅ |
| D08 | 取消订单的数量和销售额分别是多少？ | data | data | ✅ | ✅ | ✅ | ✅ |
| D09 | 按月份画一张非取消订单销售额折线图。 | data | data | ✅ | ✅ | ✅ | ✅ |
| C01 | 那按销售额呢？ | clarify | clarify | ✅ | ✅ | ✅ | ✅ |
| M01 | 那按销售额呢？ | data | data | ✅ | ✅ | ✅ | ✅ |

## 详细记录

### K01 — 通过

- 问题：销售额是如何定义的？
- 独立问题：销售额是如何定义的？
- 路由：knowledge
- 错误：无

```sql
-- 此路由不应生成 SQL
```

**回答摘要**

销售额使用 `amount` 字段计算，口径为：

`SUM(amount)`

金额单位为 INR（印度卢比）。

默认分析有效销售额时，应排除取消订单：

`WHERE status <> 'Cancelled'`

### K02 — 通过

- 问题：销量和订单数量有什么区别？
- 独立问题：销量和订单数量有什么区别？
- 路由：knowledge
- 错误：无

```sql
-- 此路由不应生成 SQL
```

**回答摘要**

根据业务文档：

- **销量**使用 `quantity` 字段计算，即 `SUM(quantity)`，表示售出的商品件数。
- **订单数量**一般使用不同订单编号的数量计算，即 `COUNT(DISTINCT order_id)`。

区别在于：同一个订单编号可能对应多条商品记录，因此销量不等于订单数量，订单数量不能直接使用总行数表示。

### K03 — 通过

- 问题：数据中的金额是什么货币？
- 独立问题：数据中的金额是什么货币？
- 路由：knowledge
- 错误：无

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

```sql
-- 此路由不应生成 SQL
```

**回答摘要**

默认不包含取消订单。  
默认销售额、销量和客单价分析时，应排除 `status = 'Cancelled'` 的订单。

### D01 — 通过

- 问题：非取消订单的总销售额是多少？
- 独立问题：非取消订单的总销售额是多少？
- 路由：data
- 错误：无

```sql
SELECT SUM(amount) AS total_amount, ROUND(SUM(amount) / 10000, 2) AS total_amount_wan FROM amazon_sales WHERE status <> 'Cancelled'
```

**回答摘要**

非取消订单的总销售额为 **71,673,394 INR（约 7,167.34 万印度卢比）**。

### D02 — 通过

- 问题：销售额最高的五个商品类别是什么？
- 独立问题：销售额最高的五个商品类别是什么？
- 路由：data
- 错误：无

```sql
SELECT category, SUM(amount) AS total_amount, ROUND(SUM(amount) / 10000, 2) AS total_amount_wan FROM amazon_sales WHERE status <> 'Cancelled' GROUP BY category ORDER BY total_amount DESC LIMIT 5;
```

**回答摘要**

销售额最高的五个商品类别如下：

| 排名 | 商品类别 | 销售额（INR） | 销售额（万印度卢比） |
|------|----------|--------------|---------------------|
| 1 | Set | 35,731,673 | 3,573.17 |
| 2 | kurta | 19,425,870 | 1,942.59 |
| 3 | Western Dress | 10,209,590 | 1,020.96 |
| 4 | Top | 4,904,066 | 490.41 |
| 5 | Ethnic Dress | 732,744 | 73.27 |

**核心结果**：Set 类别以约 3,573.17 万印度卢比的销售额遥遥领先，远超第二名的 kurta（约 1,942.59 万印度卢比）。

**简短分析**：前五名类别中，Set 与 kurta 合计占比突出，两者销售额之和明显高于其余类别；第五名 Ethnic Dress 与前四名差距显著，呈现出较为集中的头部格局。

### D03 — 通过

- 问题：销量最高的五个商品类别是什么？
- 独立问题：销量最高的五个商品类别是什么？
- 路由：data
- 错误：无

```sql
SELECT category, SUM(quantity) AS total_quantity FROM amazon_sales WHERE status <> 'Cancelled' GROUP BY category ORDER BY total_quantity DESC LIMIT 5;
```

**回答摘要**

销量最高的五个商品类别如下：

| 排名 | 商品类别 | 销量（件） |
|------|----------|-----------|
| 1 | Set | 43,033 |
| 2 | kurta | 42,792 |
| 3 | Western Dress | 13,418 |
| 4 | Top | 9,368 |
| 5 | Ethnic Dress | 1,016 |

核心结论：**Set** 以 43,033 件位居榜首，**kurta** 以 42,792 件紧随其后，两者差距很小（仅差 241 件）。前两类与第三名 **Western Dress**（13,418 件）之间出现了明显的销量断层，说明 Set 和 kurta 是该业务中最畅销的两大商品类别。

### D04 — 通过

- 问题：订单数量最高的五个州是什么？
- 独立问题：订单数量最高的五个州是什么？
- 路由：data
- 错误：无

```sql
SELECT ship_state, COUNT(DISTINCT order_id) AS order_count FROM amazon_sales WHERE status <> 'Cancelled' GROUP BY ship_state ORDER BY order_count DESC LIMIT 5
```

**回答摘要**

订单数量最高的五个州如下：

| 排名 | 州 | 订单数量 |
|------|-----|----------|
| 1 | MAHARASHTRA | 18,002 |
| 2 | KARNATAKA | 14,085 |
| 3 | TAMIL NADU | 9,079 |
| 4 | TELANGANA | 8,900 |
| 5 | UTTAR PRADESH | 8,531 |

**核心结果：** 订单数量最高的州是 **MAHARASHTRA**，达 18,002 笔订单，领先第二名 KARNATAKA（14,085 笔）约 3,917 笔。

从排名看，前两名的订单量明显高于其余各州，而第三至五名之间的订单量较为接近，差距在数百笔以内。

### D05 — 未通过

- 问题：按月份统计非取消订单销售额，并说明数据覆盖是否完整。
- 独立问题：按月份统计非取消订单销售额，并说明数据覆盖是否完整。
- 路由：data
- 错误：无

```sql
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS order_month,
    SUM(amount) AS total_amount,
    ROUND(SUM(amount) / 10000, 2) AS total_amount_wan,
    COUNT(DISTINCT order_date) AS covered_days
FROM amazon_sales
WHERE status <> 'Cancelled'
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY order_month;
```

**回答摘要**

## 按月份非取消订单销售额统计

| 月份 | 销售额（INR） | 万印度卢比 | 覆盖天数 |
|------|--------------|-----------|---------|
| 2022-03 | 94,810 | 9.48 | 1 |
| 2022-04 | 26,234,520 | 2,623.45 | 30 |
| 2022-05 | 23,953,534 | 2,395.35 | 31 |
| 2022-06 | 21,390,530 | 2,139.05 | 29 |

### 数据覆盖完整性说明

**数据整体不完整**，整体范围从 2022-03-31 至 2022-06-29，共覆盖 91 个不同的日期。

- **2022-03**：仅覆盖 1 天（03-31），是数据起始的**不完整月份**。
- **2022-04**：覆盖 30 天，为完整月份。
- **2022-05**：覆盖 31 天，为完整月份。
- **2022-06**：仅覆盖 29 天（截至 06-29），是数据结束的**不完整月份**。

因此，**首月（3 月）和末月（6 月）数据均不完整**，不宜将这两个月的销售额与中间完整月份（4 月、5 月）直接进行趋势对比。仅就完整月份来看：4 月销售额约 2,623.45 万印度卢比，5 月约 2,395.35 万印度卢比，呈下降态势；但 6 月的下降主要受覆盖天数不足影响，不能据此判断为实际业务下降。

### D06 — 通过

- 问题：B2B 与非 B2B 订单的客单价有什么差异？
- 独立问题：B2B 与非 B2B 订单的客单价有什么差异？
- 路由：data
- 错误：无

```sql
SELECT
    b2b,
    SUM(amount) AS total_amount,
    ROUND(SUM(amount) / 10000, 2) AS total_amount_wan,
    COUNT(DISTINCT order_id) AS order_count,
    ROUND(SUM(amount) / COUNT(DISTINCT order_id), 2) AS avg_order_value
FROM amazon_sales
WHERE status <> 'Cancelled'
GROUP BY b2b
ORDER BY b2b;
```

**回答摘要**

## B2B 与非 B2B 客单价对比

| 订单类型 | 订单数 | 总销售额 | 客单价 |
|---------|--------|---------|--------|
| 非 B2B | 102,465 | 71,113,994 INR（约 7,111.40 万印度卢比） | 694.03 INR |
| B2B | 728 | 559,400 INR（约 55.94 万印度卢比） | **768.41 INR** |

### 核心结论

- **B2B 订单客单价（768.41 INR）高于非 B2B 订单（694.03 INR）**，高出约 74.38 INR。
- 但从整体体量看，非 B2B 订单占据绝对主导地位：非 B2B 订单数为 102,465 单，而 B2B 订单仅 728 单；非 B2B 销售额占总销售额的 99% 以上。

简言之，B2B 订单单笔金额略高，但订单规模远小于非 B2B 订单，对整体销售额贡献有限。

### D07 — 通过

- 问题：列出金额最高的十笔非取消订单。
- 独立问题：列出金额最高的十笔非取消订单。
- 路由：data
- 错误：无

```sql
SELECT order_id, order_date, status, sales_channel, sku, category, size, quantity, amount, ship_city, ship_state, b2b FROM amazon_sales WHERE status <> 'Cancelled' ORDER BY amount DESC LIMIT 10;
```

**回答摘要**

以下是金额最高的十笔非取消订单（按订单金额降序排列）：

| 排名 | 订单编号 | 订单日期 | 类别 | 数量 | 金额 (INR) | 收货城市 | 收货州 |
|---|---|---|---|---|---|---|---|
| 1 | 402-5239558-4281957 | 2022-04-05 | Set | 8 | 5,584.00 | GUNTUR | ANDHRA PRADESH |
| 2 | 403-4106553-1691525 | 2022-04-23 | Set | 5 | 5,495.00 | JALANDHAR | PUNJAB |
| 3 | 406-7195963-2374765 | 2022-05-02 | Set | 4 | 3,036.00 | LUCKNOW | UTTAR PRADESH |
| 4 | 404-4712917-7300332 | 2022-06-06 | Set | 2 | 2,894.00 | MUMBAI | MAHARASHTRA |
| 5 | 408-9885439-6698733 | 2022-04-13 | Set | 2 | 2,864.00 | BENGALURU | KARNATAKA |
| 6 | 408-3363121-6123562 | 2022-04-06 | Western Dress | 4 | 2,860.00 | KANPUR | UTTAR PRADESH |
| 7 | 405-6877720-7865168 | 2022-05-07 | kurta | 4 | 2,796.00 | MAHENDRAGARH | HARYANA |
| 8 | 408-9361250-7029128 | 2022-05-19 | Set | 2 | 2,698.00 | KOLK

### D08 — 通过

- 问题：取消订单的数量和销售额分别是多少？
- 独立问题：取消订单的数量和销售额分别是多少？
- 路由：data
- 错误：无

```sql
SELECT COUNT(DISTINCT order_id) AS cancelled_order_count, SUM(quantity) AS cancelled_quantity, SUM(amount) AS total_amount, ROUND(SUM(amount) / 10000, 2) AS total_amount_wan FROM amazon_sales WHERE status = 'Cancelled'
```

**回答摘要**

取消订单的核心数据如下：

| 指标 | 数值 |
|------|------|
| 取消订单数量 | 17,185 单 |
| 取消销量 | 5,657 件 |
| 取消销售额 | 6,919,284.30 INR（约 691.93 万印度卢比） |

**简要说明：** 数据库中所有状态为 Cancelled 的订单共 17,185 单，涉及销量 5,657 件（说明部分取消订单可能包含多件商品或部分明细未被计入），取消订单总销售额为 6,919,284.30 INR，约为 691.93 万印度卢比。

### D09 — 通过

- 问题：按月份画一张非取消订单销售额折线图。
- 独立问题：按月份画一张非取消订单销售额折线图。
- 路由：data
- 错误：无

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
ORDER BY month;
```

**回答摘要**

已完成非取消订单月度销售额折线图。

各月销售额如下（单位：INR）：

| 月份 | 销售额（INR） | 万印度卢比 | 覆盖天数 |
|------|--------------|-----------|---------|
| 2022-03 | 94,810 | 9.48 | 1 |
| 2022-04 | 26,234,520 | 2,623.45 | 30 |
| 2022-05 | 23,953,534 | 2,395.35 | 31 |
| 2022-06 | 21,390,530 | 2,139.05 | 29 |

**时间完整性提示**：
- 2022-03 仅有 1 天数据（3月31日），属于不完整月份。
- 2022-06 覆盖至 6月29日（29 天），也是不完整月份。
- 仅有 2022-04 和 2022-05 是完整月份，建议不要将不完整月份与完整月份直接做增减对比判断。

### C01 — 通过

- 问题：那按销售额呢？
- 独立问题：那按销售额呢？
- 路由：clarify
- 错误：无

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

```sql
SELECT category, SUM(amount) AS total_amount, ROUND(SUM(amount) / 10000, 2) AS total_amount_wan FROM amazon_sales WHERE status <> 'Cancelled' GROUP BY category ORDER BY total_amount DESC LIMIT 5;
```

**回答摘要**

销售额最高的五个商品类别如下：

| 排名 | 商品类别 | 销售额（INR） | 销售额（万印度卢比） |
|------|----------|--------------|---------------------|
| 1 | Set | 35,731,673 | 3,573.17 |
| 2 | kurta | 19,425,870 | 1,942.59 |
| 3 | Western Dress | 10,209,590 | 1,020.96 |
| 4 | Top | 4,904,066 | 490.41 |
| 5 | Ethnic Dress | 732,744 | 73.27 |

**简要分析：**

- **Set** 以约 3,573.17 万印度卢比位列第一，遥遥领先，约为第二名 kurta 的 1.8 倍。
- 前两名（Set、kurta）合计销售额占比突出，而第五名 Ethnic Dress 与前四名差距较大。
- 前五名类别的销售额呈现明显的阶梯式递减，市场集中度较高。
