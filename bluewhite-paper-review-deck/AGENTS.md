# AGENTS.md

本仓库是一套**文献汇报 PPT 生成工具**（中文，蓝白学术风，16:9）。

## 开工前

1. 先完整读 `SKILL.md` —— 流程、版式字段、内容规则、已知坑都在里面，别跳着读。
2. 确认依赖：`bash install.sh`（或确认 `node -e "require('pptxgenjs');require('jszip')"` 能过）。
3. 代码在 `bluedeck/`，直接 `require("./bluedeck/paper")` 即可，**不要**把 `SKILL.md` 里的代码块再抄一份到别处。

## 三条最容易踩的

- **先定图位，再取图**：版式里图位的尺寸比例先固定，再按这个比例裁图/生图。反过来会压扁图或切掉坐标轴。
- **只对开放获取论文裁原文图**：动手前查许可（`SKILL.md` 第 2 节），每张图标来源。
- **逐页看渲染图**：`bash bluedeck/render.sh out.pptx` 之后把 `qa/p-*.png` 一页页看过，重点查断行、文字压图、元素重叠。控制台的「⚠ 版面警告」不要无视。

## 配图任务

图位分三类，写在 `kind` 上：`gpt`（默认，Hermes 生图）、`paper`（Hermes 检索论文裁原图，须填 `source.ref/doi/fig/crop`）、`real`（本人提供）。
出任务书：`python3 bluedeck/make_hermes_md.py 清单.json 任务.md "标题"` —— 与蓝白答辩那套同格式，别另造。

## 改代码

`SKILL.md` 是真源。改它的代码块，然后 `python3 tools/sync_from_skill.py` 同步到 `bluedeck/`。
