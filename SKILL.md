---
name: oats-nitrogen-response
description: Analyze the public MASS oats split-plot nitrogen experiment, preserving block structure and original units; produce auditable summaries, charts, and a Chinese static report.
---

# 燕麦施氮响应分析

本 Skill 在本仓库 soil-nitrogen-cycle 的系统边界、实验单位和质量核查原则上，增加可执行的数据分析与网页输出流程。适用于公开 oats 数据，不用于推断未测的氮转化或排放。

## 输入

`oats.csv`：MASS oats 数据的 Rdatasets 镜像，必须有 B、V、N、Y 四列。B 为区组，V 为品种，N 为原始 cwt/acre 处理水平，Y 为每个 1/80 acre 小区的 1/4 lb 产量。保留原始单位，不把未验证的 cwt 定义换成 kg N/ha。

## 执行工作流

1. 核对 R MASS 官方数据说明和数据来源，记录下载地址和 SHA-256。
2. 验证 72 条记录、6 区组、3 品种、4 施氮水平；每个 B×V×N 组合必须恰好一条记录；不得自动删除异常值或补造缺失值。
3. 执行 `python analyze.py`。先在各区组内平均三个品种，再计算各施氮量的总体均值及六区组间变异。
4. 对每个区组计算最高施氮与零施氮的产量差，使用 6 个区组差值估计平均差与 t 区间（df=5）。这是单个预设对比，不是完整裂区方差分析。
5. 输出各品种均值折线图和区组配对差异图；图表标注原始单位、重复数和区间含义。
6. 将真实结果写入 `summary.json`、CSV、PNG、`index.html`，保留调用记录与限制说明。

## 质量检查与限制

- 不把 72 个子区当成 72 个独立区组，不把品种均值称为独立重复。
- t 区间以区组相互独立和区组差近似正态为前提；仅 6 个区组，不作普遍化保证。
- 产量增加不能证明氮回收效率提高；没有植物氮含量、土壤氮、气体和水通量，不能计算完整收支、硝化、反硝化、N2O 或淋溶。
- 不将观察范围最高产量处理称为经济最优施氮量。
- 网页、JSON 和 CSV 数值必须来自同一脚本计算；所有下载链接使用仓库内相对路径。
