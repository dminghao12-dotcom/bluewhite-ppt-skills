# AGENTS.md

本目录仅维护旧稿，保留原有的**文献汇报 PPT 生成工具**（中文，蓝白学术风，16:9）。

## 开工前

1. 先完整读 `references/legacy-js.md` —— 流程、版式字段、内容规则、已知坑都在里面，别跳着读。
2. 确认依赖：`bash install.sh`（或确认 `node -e "require('pptxgenjs');require('jszip')"` 和 `python -c "import pptx, PIL, pymupdf"` 能过）。
3. 代码在 `bluedeck/`，直接 `require("./bluedeck/paper")` 即可，**不要**自己重写一份引擎。

## 四条最容易踩的

- **先定图位，再取图**：版式里图位的尺寸比例先固定，再按这个比例裁图/生图。反过来会压扁图或切掉坐标轴。
- **只对开放获取论文裁原文图**：动手前查许可（`references/legacy-js.md` 第 2 节），每张图标来源。
- **必须跑自动体检再看渲染图**：`node build.js` → `python bluedeck/audit.py out.pptx` → `bash bluedeck/render.sh out.pptx`，然后把 `qa/p-*.png` 一页页看过，重点查断行、文字压图、元素重叠。控制台的「⚠ 版面警告」和 `audit.py` 报错不要无视。
- **示意图按环境降级**：有生图工具且用户允许时直接按图位比例生成并回填；否则留空图位并运行 `bluedeck/make_hermes_md.py` 出配图任务清单，不拿形状硬拼丑图。

## 改代码

直接修改 `bluedeck/` 下的源文件，然后跑 `node examples/smoke_test.js` 与 `python bluedeck/audit.py examples/smoke_out.pptx` 验证。
