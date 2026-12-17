# 电商购买异动分析 Skill

[返回电商项目](../) · [阅读实测复盘](example/AI复盘.md) · [下载四页 Excel](example/result.xlsx) · [查看技能指令](ecommerce-anomaly-analysis/SKILL.md)

**运营问题**　12 月 2 日购买行为比前一天少了 52 次，应先查流量还是库存？

| 证据 | 排查动作 |
| --- | --- |
| 1004 少了 19 次，占净降幅 36.54% | 先查商品曝光与可售状态 |
| 1006 增加 1 次，抵消部分下降 | 保留负贡献，核对所有品类合计 |
| 3 件商品浏览、加购人数未降，购买降至零 | 对照库存快照与结算失败记录，暂不能认定缺货 |

## 哪些步骤可以复用

过去需要改 Notebook 日期、汇总品类、复制数字写报告。现在指定文件和两个日期即可运行。沿用原项目口径，每行 buy 计一次购买行为，用户人数分别去重。品类贡献等于品类变化除以全站变化，持平时留空。

1. [Python 脚本](ecommerce-anomaly-analysis/scripts/analyze.py)校验日期与字段，计算指标，写出[结构化结果](example/result.json)和[统计摘要](example/report.md)。
2. [Excel 导出器](ecommerce-anomaly-analysis/scripts/excel.mjs)生成购买行为和口径两页。
3. 模型按[分析规则](ecommerce-anomaly-analysis/references/rules.md)解释结果。本次实测额外分析了 51 件商品和 10 天趋势，示例 Excel 的后两页属于本次扩展。

## 如何试用

复制 ecommerce-anomaly-analysis 文件夹到个人技能目录，开启新会话。可这样提问：

> 用 $ecommerce-anomaly-analysis 读取 sample.csv，比较 2024-12-01 和 2024-12-02，解释品类变化并生成报表。能确定是缺货吗？

[合成样例](sample.csv)用于验证流程，预期购买次数从 3 降至 2。1004 减少 2 次，1006 增加 1 次。原始用户日志未公开，历史结果见上方实测复盘。

在本目录运行脚本也可生成基础报告。已验证环境为 Windows、Python 3.7 和 Codex 自带 Node 及 @oai/artifact-tool。换机请先核对 analyze.py 中 excel 函数的运行时路径。输出目录须未创建。

```powershell
python ecommerce-anomaly-analysis/scripts/analyze.py sample.csv 2024-12-01 2024-12-02 demo-output
```

## 如何验收

[12 项验收记录](tests.xlsx)覆盖历史升降、替换文件、零基期、净变化为零、缺字段和日期越界等场景。用 SQLite 独立核对两日全站及 8 个品类。T11 另行阅读模型回答，确认其说明缺少库存证据并给出核查办法。该项只验证单个案例。

**为什么购览比不能当漏斗转化率？** 浏览和购买分别按用户去重，两组人可能不同。  
**为什么单项贡献可超过 100%？** 当其他品类反向增长时，某品类减少量可以超过全站净减少量。
