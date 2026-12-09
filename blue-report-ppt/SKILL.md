---
name: blue-report-ppt
description: 蓝色数据看板风格的中文工作汇报 PPT（述职报告、试用期/年中/年终总结、晋升述职、工作汇报、季度复盘、年度规划），支持从 36 页内置精品模板库整页复用或跨页拼装，也支持把已有 PPT 按这套风格重排。只替换文字、原生图表数据和演讲备注，完整保留模板形状、图标与字体。
---

# 蓝色数据看板式工作汇报 PPT

**核心原则**：直接复用内置 36 页精品页库（形状、图标、内嵌字体和原生图表），只替换文字、图表数据与演讲备注。**禁止**用 pptxgenjs / python-pptx / HTML 从零重画组件——页库本身就是视觉保障。

`SKILL_DIR` = 本文件所在目录：
- `assets/library.pptx`：36 页精选模板库（L01–L36）。
- `assets/overview-1..3.jpg`：36 页带编号总览图，**选页前先看**。
- `assets/pages/Lxx.jpg`：单页 1 英寸网格大图，跨页拼装选区域用。
- `references/catalog.md`：每页用途、页眉/页码段落号、图表与常用区块坐标。
- `scripts/tpl.py`：唯一全能脚本（需 Python 3 + lxml；建议装 openpyxl 同步图表底层表格）。
- `examples/`：一份 12 页成品的 `fill.json` / `chart.json` / `compose.json` 范本。

把 `scripts/tpl.py` 拷到工作目录运行，不要往 `SKILL_DIR` 里写文件。

## 命令速查

| 命令 | 作用 |
|---|---|
| `pick LIB OUT 1,4,6,…` | 按顺序从页库选页生成新稿（支持重复页，图表自动深拷贝） |
| `dump DECK [N…]` | 导出每页所有段落编号 `页:号  文本` 及图表结构（也适用于读取旧 PPT） |
| `fill DECK fill.json` | 按编号替换文字；**超宽会打印 `WIDTH WARNINGS`** |
| `chart DECK chart.json` | 改写原生图表数据并同步内嵌 Excel 工作簿 |
| `blocks DECK N` / `compose DECK LIB spec.json` | 查看形状英寸坐标 / 从页库跨页截取区块拼成新页 |
| `notes DECK notes.json` / `notes-out ANY.pptx out.json` | 写入演讲备注 / 导出已有 PPT 的演讲备注 |
| `check DECK [--lib LIB]` | 结构检查 + **自动比对模板库，揪出所有未替换的原模板文案** |
| `render DECK [OUT_DIR]` | 渲染 PDF + `page-*.png`（默认 `preview/`；Windows 无 LibreOffice 自动退回 PowerPoint/WPS COM） |

## 做好这套 PPT 的五条铁律

1. **绝不留模板残字**：`dump` 出来的每一条原模板文案，要么替换为真实业务内容，要么填 `""` 清空（只有纯编号如 `01`/`02` 可留）。`check --lib SKILL_DIR/assets/library.pptx` 必须做到 **0 结构错误 + 0 模板残字**。
2. **宁短勿长，大字/页眉严禁超宽**：新文案宽度不得超过原槽位（中文按 2、英文数字按 1 算）。页眉超宽会向左顶出画布；`fill` 报出的 **`[大字/页眉,优先检查]` 必须全部缩短清零**，正文超宽在渲染图里逐页确认。
3. **只用用户提供的事实**：绝不编造数字。无数据的大数字槽位改放短词标（`车次↓`、`4类`、`全覆盖`），或改选无数字槽位的版式。
4. **保持槽位角色与双字号**：标题槽放标题、`A./B.` 行放要点、大数字+小单位用 `"27||所"` 写入双 run，避免数字和单位字号混掉或被拆行。
5. **必须渲染看图后再交付**：跑 `python tpl.py render out.pptx` 并逐页查看 `preview/page-*.png`，查标题折行、数字单位分离、文字压图、空胶囊；改完 `fill.json` 后从 `pick` 重跑整条流水线保证幂等。

## 标准制作流程

1. **收材料**：
   - 新建稿：向用户收集事实、数据、章节与页数目标。
   - 重排旧 PPT：`dump source.pptx` 提取文字，`notes-out source.pptx notes_src.json` 提取原备注。
2. **定大纲与选页**（一页一主题：封面 → 目录 → 章节页 → 内容页 → 结尾；相邻页尽量不重样）：
   - 封面：`L01`、`L03` ｜ 目录：`L04`（5 章）、`L05`（4 章） ｜ 章节页：`L06` ｜ 结尾：`L02` ｜ 个人简介：`L36`
   - 数据总览：`L09`、`L07`、`L10`、`L11`、`L12`、`L13`、`L32`
   - 成果亮点：`L18`、`L17`、`L16`、`L19` ｜ 对比：`L15`
   - 问题复盘：`L22`、`L24`、`L25`、`L23` ｜ 计划规划：`L27`、`L31`、`L30`
   - 模型方法：`L28`、`L29`、`L35` ｜ 排期甘特：`L33`、`L34`
   - 推荐组合：12 页年度述职 `1,4,6,9,11,12,18,21,25,27,33,2`；18 页试用期重排 `1,5,6,36,32,17,22,6,15,19,18,6,25,31,30,6,24,2`。
3. **选页（及可选拼装）**：
   ```bash
   python tpl.py pick SKILL_DIR/assets/library.pptx out.pptx <页序>
   # 若需跨页拼装，在 fill 之前执行 compose（坐标见 catalog.md 与 assets/pages/Lxx.jpg，scale 保持 1，块间距 ≥0.15 in）：
   python tpl.py compose out.pptx SKILL_DIR/assets/library.pptx compose.json
   ```
4. **导出段落并写 `fill.json`**：
   - 执行 `python tpl.py dump out.pptx`，按 `{"页码": {"段落号": "新文本"}}` 全量替换。
   - 内容页统一保留左上角页眉「述职报告--页标题」（单段含 `--`）与右上角页码「章-序」（如 `1-01`、`2-01`）。
   - 执行 `python tpl.py fill out.pptx fill.json`，先把所有 `[大字/页眉]` 超宽警告压短消除。
5. **改图表与写备注**：
   - `python tpl.py chart out.pptx chart.json`：保持原有系列数与类目数，占比图表按原格式填小数。
   - `python tpl.py notes out.pptx notes.json`：重排旧稿时将原备注按新页序完整迁移（原目录备注放到对应章节页）。
6. **硬体检 + 渲染看图 + 交付**：
   ```bash
   python tpl.py check out.pptx --lib SKILL_DIR/assets/library.pptx
   python tpl.py render out.pptx
   ```
   确认 `structure: OK`、`sample copy: none left`，逐页检查 `preview/page-*.png` 无溢出重叠后再交付 `.pptx`（及可选预览 `.pdf`）。

## 风格与已知预览说明

- 配色固定：皇家蓝 `#002AD8` 主导、天蓝 `#00B0F0` 辅助、`#006DEC` 过渡，黄/红仅做少量高亮；**不要私自加色条或乱缩字号**。
- `L36` 照片位为占位圆，仅在用户提供照片时插入；用户给的 `XXX` / `XXXX.XX` 占位原样保留，不编造姓名日期。
- **LibreOffice 已知预览小问题**：`L04` 目录页的竖排文字在 LibreOffice 里偶尔会让其他页的同字出现错位（如“回款”显示成“款回”），PowerPoint 和 WPS 均正常。可用 `pick out.pptx chk.pptx <不含L04的页>` 渲染复核确认。
