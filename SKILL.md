---
name: daily-portfolio-update
description: 每日收盘后自动扫描 workspace 中的持仓文件，获取 A 股/ETF/基金最新行情，计算盈亏并原地更新持仓表格，生成收盘简报和异常告警。当用户说"更新持仓""收盘更新""portfolio update"时触发。
version: 1.0.0
metadata:
  openclaw:
    requires:
      bins:
        - python3
      pip:
        - chinesecalendar
---

# 每日持仓更新

## 触发词
"更新持仓"、"收盘更新"、"portfolio update"

## 停止条件
- 非交易日：运行交易日判断脚本，输出原因后停止
- 找不到持仓文件：说明检测失败原因，请用户手动指定文件路径后停止
- 所有持仓价格获取均失败：报告错误，不更新文件，停止

## 工作流

### 第一步：判断交易日
运行 `python3 <skill_dir>/scripts/trading-calendar.py`，解析 JSON 输出。
若 `is_trading_day` 为 false，输出 reason 后停止。

### 第二步：定位持仓文件
按 `references/portfolio-detection.md` 的规则扫描 workspace。
找到多个候选时列出并询问用户选择；找不到时停止并提示。

### 第三步：解析持仓数据
从持仓文件中提取：
- 各标的代码、名称、持仓数量、成本价（来自成本表）
- 上次行情数据（来自行情盈亏表，用于变动校验）
- 现金金额

### 第四步：获取最新行情
按 `references/data-sources.md` 的策略逐只获取：
- A 股/ETF：优先 cn-stock-query skill，降级搜索
- QDII/场外基金：搜索净值，标注净值日期
- 单只获取失败：标记"获取失败"，保留上次值，继续处理其他标的
- 价格变动超 ±15%：标记"⚠️ 可疑"，二次确认后再写入

### 第五步：计算盈亏
按 `references/calculation-rules.md` 逐只计算市值、浮动盈亏、盈亏率、仓位占比，
再汇总总资产、总浮动盈亏、日涨跌。

### 第六步：更新持仓文件
**原地更新**行情盈亏表和汇总部分，不修改成本表和其他内容。
更新前在文件末尾记录更新时间戳。

### 第七步：触发告警检查
按 `references/alert-rules.md` 检查各告警条件，生成告警列表。

### 第八步：生成并输出简报
输出格式：

```
📊 [日期] 收盘更新

总资产：¥XX,XXX（日涨跌 +/-¥XXX / +/-X.XX%）

持仓表现：
· [标的名] 现价X.XX（+/-X.XX%）市值¥X,XXX
· [标的名] 现价X.XX（+/-X.XX%）市值¥X,XXX

现金：¥XX,XXX（占比XX%）
总浮动盈亏：+/-¥X,XXX（+/-X.XX%）
```

若有告警，在简报后附加告警块。

## 错误处理原则
- 绝不编造价格；获取失败必须明确标记
- 所有错误必须报告，不静默跳过
- 文件写入前先备份原内容（内存中），写入失败时回滚并报告
