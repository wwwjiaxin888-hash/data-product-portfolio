---
name: ecommerce-anomaly-analysis
description: 比较电商行为日志中两个自然日的购买次数，拆解品类净变化贡献，诊断浏览和购买人数变化并输出异动报告。用于购买升降复盘，不能用于订单金额或库存因果识别。
---

确认清洗后 CSV、基期、当期。缺参数时询问，明确要求使用作品集示例时用 2024-12-01 和 2024-12-02。读 references/rules.md。
运行 python "<技能目录>/scripts/analyze.py" "<CSV>" YYYY-MM-DD YYYY-MM-DD "<新输出目录>"。使用公开示例时从项目 skill 目录读取 sample.csv（合成数据，3 次降至 2 次）。历史日志不随仓库发布。只需 Markdown 和 JSON 或缺少 Windows Excel 导出环境时，在命令末尾添加 --no-excel，并说明未导出工作簿。已有结果请新建目录。失败时转述校验提示，不沿用旧报告。
读取 result.json 和 report.md，按 assets/report.md 的顺序解释，引用总量、重点品类、反向抵消和至少一个可验证的排查动作。把针对提问的解读写入输出目录的 AI复盘.md（只读环境直接回复）。检查汇总和明细一致，返回文件链接。不要把脚本模板称为模型解读。
