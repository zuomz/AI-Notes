# 氮投入与作物响应：AI4S 数据分析项目

使用 MASS oats 公开田间试验数据分析氮投入与作物产量，作为氮循环中管理输入与作物响应的有限案例。没有氮转化或氮损失实测数据，不作相应机制推断。

## 复现

1. `python -m pip install -r requirements.txt`
2. `python analyze.py`
3. 打开 `index.html`，或 `python -m http.server 8766`。

数据来源、单位、图表和统计限制见网页。新增 `SKILL.md` 定义完整工作流；实际运行记录见 `invocation.md`。

上传时将本发布目录内的文件合并到 zuomz/AI-Notes 仓库根目录，保留原有 README、学习笔记和 soil-nitrogen-cycle Skill。GitHub Pages 选择 main 分支根目录。
