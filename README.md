# daily-portfolio-update

每日收盘后自动扫描 workspace 中的持仓文件，获取 A 股/ETF/基金最新行情，计算盈亏并原地更新持仓表格，生成收盘简报和异常告警。

## 功能简介

- **自动定位持仓文件**：通过内容特征（6 位代码 + 关键词）扫描 workspace，无需写死文件名
- **多数据源支持**：A 股/ETF 优先使用 cn-stock-query skill，不可用时自动降级到搜索；QDII/场外基金查询净值并标注延迟日期
- **盈亏计算**：市值、浮动盈亏、盈亏率、仓位占比，汇总总资产和日涨跌
- **原地更新**：只更新持仓文件的行情盈亏表和汇总部分，不影响成本表和操作记录
- **异常告警**：单只涨跌超 ±3%、总资产变动超 ±2%、仓位集中度超 30%、现金占比低于 15%（阈值可自定义）
- **交易日判断**：休市日（周末 + 法定节假日）自动跳过

## 安装

```bash
clawhub install daily-portfolio-update
```

安装 Python 依赖（用于 A 股交易日判断，数据来源为中国政府官方放假通知，由第三方维护）：

```bash
pip install chinesecalendar
```

推荐同时安装 cn-stock-query 以获得更快更稳定的行情数据：

```bash
clawhub install cn-stock-query
```

## 使用方式

在 Claude 对话中说：

- `更新持仓`
- `收盘更新`
- `portfolio update`

skill 将自动：
1. 判断今天是否为交易日
2. 扫描 workspace 找到持仓文件
3. 获取最新行情并计算盈亏
4. 更新持仓文件
5. 输出收盘简报

## 持仓文件格式

持仓文件需为 workspace 根目录下的 `.md` 文件，包含：

- Markdown 表格
- 6 位股票/基金代码（如 `600519`、`510300`）
- 关键词：`持仓`、`成本`、`盈亏` 等

可参考 `assets/portfolio-template.md` 作为起点。

## 自定义告警阈值

在持仓文件的任意位置添加配置块：

```markdown
<!-- portfolio-config
alert_single_change: 5        # 单只涨跌幅阈值（%），默认 3
alert_total_change: 3         # 总资产日变动阈值（%），默认 2
alert_concentration: 40       # 仓位集中度阈值（%），默认 30
alert_cash_min: 10            # 最低现金占比（%），默认 15
-->
```

## Cron 自动化配置

每个交易日 15:05（A 股收盘后 5 分钟）自动执行，结果推送到 Telegram：

```yaml
# OpenClaw cron 配置示例
crons:
  - name: daily-portfolio-update
    schedule: "5 15 * * 1-5"        # 周一至周五 15:05
    timezone: Asia/Shanghai
    skill: daily-portfolio-update
    session: isolated                 # 使用独立 session，不污染对话上下文
    announce:
      - telegram                      # 推送到 Telegram
    # 也可推送到微信：
    # announce:
    #   - wechat
```

> **提示**：`schedule` 使用标准 cron 语法（分 时 日 月 周）。`1-5` 表示周一至周五，但 skill 内部仍会检查节假日，节假日当天会输出跳过原因而非静默退出。

## 搭配 cn-stock-query

安装 cn-stock-query 后，skill 将优先使用它获取 A 股和 ETF 行情，速度更快、更稳定。未安装时自动降级到搜索，功能不受影响，但速度较慢。

详见 [references/data-sources.md](references/data-sources.md)。

## 隐私说明

- skill 本身不包含任何个人持仓数据
- 持仓文件由用户自行管理，不会上传到任何服务器
- 建议将持仓文件加入 `.gitignore`，避免意外提交到公开仓库

## 许可证

MIT-0 — 详见 [LICENSE](LICENSE)
