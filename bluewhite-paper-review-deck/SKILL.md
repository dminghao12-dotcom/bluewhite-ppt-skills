---
name: "bluewhite-paper-review-deck"
description: "开源蓝白文献汇报 PPT：把开放获取论文做成蓝白学术风文献汇报（Journal Club）PPT；支持单篇深读与多篇各自独立，内置 12 套默认学术版式（背景对比/英中精读/步骤拆解/双图对照/因果闭环/全链路模型/批判评述等），支持跨平台论文原图直裁、自动体检、配图清单与无损回填。"
---

# 开源蓝白文献汇报 PPT

把**一篇或多篇开放获取论文**做成 13.333 × 7.5 in（16:9）蓝白学术风 `.pptx`：深蓝通栏标题 + 白→浅蓝渐变底 + 原文英文句与中文拆解对照 + **原文图表直接裁入**。

本技能只管**文献汇报 / Journal Club**，不放个人简介页（开题/答辩请用 `research-ppt-skill`）。

> **`$S` = 本技能目录，`bluedeck/` 下已有全部现成脚本与组件库，直接 `require` / 调用即可，不要把库代码重新抄写一份。**

## 0. 工作流程（按顺序走完，不跳自检）

1. **确认环境**：在工作目录写 `build.js`，通过 `require("<$S>/bluedeck/bd")` 和 `require("<$S>/bluedeck/paper")`（或把 `bluedeck/` 拷到工作目录）调用。首次使用先跑 `bash $S/install.sh` 或确认 `node`（含 `pptxgenjs` / `jszip`）、`python`（含 `python-pptx` / `Pillow` / `pymupdf`）。
2. **读论文 + 查许可**（第 2 节）：检查 CC BY 开放获取声明；用 `paperfig.py pages 论文.pdf` 列出各页图注，用 `paperfig.py cover 论文.pdf figs/cover.png` 导出原文首页。
3. **列页序并确认**：给出逐页大纲（页码 / 选用版式 / 原文图表来源 / 核心结论），确认后再做全稿（也可先做 1 页样张）。
4. **写 `build.js` → 生成 → 体检 → 渲染看图**：
   ```bash
   node build.js                              # 生成 out.pptx（控制台有「⚠ 版面警告」必须处理）
   python bluedeck/audit.py out.pptx          # 自动体检：越界 / 残留标记 / 溢出风险 / 待补图位
   bash bluedeck/render.sh out.pptx           # 导出 out.pdf + qa/p-*.png（Windows 无 LibreOffice 自动走 PowerPoint/WPS COM）
   ```
   **必须逐页查看 `qa/p-*.png`**，重点修单字换行、文字压图、大块留白和裁图混边；只改有问题的页再重渲。
5. **配图与回填**：先定图位比例再取图（第 5 节）。原文图直接 `paperfig.py` 裁入；示意图优先按可用通道补齐，仍缺的导出任务清单，回图后一键回填。
6. **交付**：`.pptx` + 预览 `.pdf`（若有待补图位则附 `配图任务清单.md`）。回复里列出页面结构、自己提炼的概括句（请用户核对）和待补图位说明。

## 1. 篇幅组织与默认多版式节奏

### 单篇深读（默认，适合 8–16 页组会汇报）

只给一篇论文（或未指定多篇）时，**默认讲透这一篇**，不要硬塞多篇导致走马观花。

推荐骨架：`cover` → `toc`（按 3–4 个逻辑章节排竖卡）→ `brief`（文献速览）→ **多版式精读页** → `review`（评述与启发）→ `ending`。

**默认多版式轮换原则**：不要把所有精读页都套成同一个 `closeread` 模板！**相邻两页尽量不重复同一版式**，按论证环节选用 `bluedeck/paper.js` 内置的 12 套版式：

| 论证环节 | 默认选用版式 | 视觉结构 |
|---|---|---|
| 科学背景 / 空白 | `bgCompare` | 顶部判断句 + 虚线科学问题框 + 左右「已知 vs 空白」对比 + 底部深蓝通栏 |
| 关键原文拆解 | `closeread` | 2–3 组「原文英文整句 + 中文拆解」+ 原文图表 + 读图提示（可 `figFirst` 左右互换） |
| 机理 / 步骤拆解 | `stepsFig` | 顶部引导条 + 2–4 组编号机理卡片 + 侧边大图（可 `figFirst`） |
| 双实验对照验证 | `dualFig` | 顶部核心结论 + 上方左右双图并排 + 下方 2–3 栏要点卡片 |
| 因果 / 对照闭环 | `ctrlFig` | 左侧 2–3 组深蓝头对照卡 + 右侧定量/轨迹大图 + 底部深蓝总结条 |
| 全链路模型总结 | `modelFlow` | 上方全宽模型大图 + 下方 3–4 步带渐变箭头的横向流程卡片 |
| 评价 / 局限 / 启发 | `review` | 顶部总评 + 三列高卡片（亮点 / 局限 / 启发）+ 底部「一句话带走」引导行 |

### 多篇文献汇报（用户提供多篇论文时）

一个 PPT 可含多篇文献，**每篇完全独立**：不做跨文献对比、不互相引用、不设统一结论页。每篇自成一章，编号 `1.x` / `2.x` / `3.x`。

每篇 = **分隔页（`divider`）→ 文献速览（`brief`，1 页）→ 精读页（1–4 页，按需混用 `closeread` / `stepsFig` / `dualFig` / `modelFlow` 等）**。全稿外壳：`cover` → `toc`（每篇一张竖卡）→ 各篇 → `ending`。

## 2. 开放获取核查 —— 决定能不能裁原文图

**动手裁图前必须先查许可，并把结论写进分隔页的许可标签。**

- **CC BY / CC BY-SA / CC BY-NC**（PLOS、Nature Communications、Scientific Reports、eLife、MDPI、Frontiers 等）→ 明确允许转载与改编，**只要注明出处**。直接裁图，每张标来源，分隔页打许可标签。
- **无 CC 声明**（订阅制期刊，© Elsevier / Springer / Wiley / ACS 等）→ **不整页批量提取**。改为：图位按原图比例留好、图注与来源写好，交用户自行插入；或生成同义示意图。明确告诉用户原因，别默默跳过。
- 预印本（bioRxiv / arXiv）看具体 licence，多为 CC BY 或 CC BY-NC-ND；ND（禁改编）下只整张引用、不裁切重组。

**来源标注**：每张原文图所在页左下角加一行 9pt 灰字
`图片来源：<一作> et al., <期刊> <年>;<卷>:<页>, Fig. X（CC BY 4.0）`，末页给完整引文。写法见 `examples/build.example.js`。

## 3. 版式一览（详见 `bluedeck/paper.js` 与 `examples/smoke_test.js`）

**基础外壳与经典精读（6 套）**
| 函数 | 用途 | 主要字段 |
|---|---|---|
| `cover(d,o)` | 封面 | `tag, title, info[], img, footer` |
| `toc(d,parts,o)` | 目录，2–4 张竖卡 | `[{title,pages,items[]}]`, `{key}` |
| `divider(d,o)` | 篇分隔页 | `part, tag, title, en, meta[]` |
| `brief(d,o)` | 文献速览 | `no, title, cover, coverCap, blocks[3]{h,t}, quote{en,zh}, points[]` |
| `closeread(d,o)` | 英中对照精读；`figFirst:true` 图在左 | `no, title, lead, pairs[]{en,zh}, fig, figCap, note, figFirst` |
| `ending(d,o)` | 结束页 | `title, sub` |

**默认多样化内容版式（6 套，单篇/多篇精读直接调用）**
| 函数 | 用途 | 主要字段 |
|---|---|---|
| `bgCompare(d,o)` | 背景痛点：判断句 + 虚线问题框 + 左右双栏对比 + 底部通栏 | `no, title, key, question, left{h,items[]}, right{h,items[]}, bottom` |
| `stepsFig(d,o)` | 机理拆解：引导条 + 2–4 步编号卡片 + 侧边大图 + 读图提示 | `no, title, lead, steps[]{h,t}, fig, figCap, note, figFirst` |
| `dualFig(d,o)` | 双图对照：核心句 + 上方双图并排 + 读图提示 + 下方 2–3 栏要点卡 | `no, title, key, figs[2]{fig,cap,wRatio?}, note, cards[]{h,t}` |
| `ctrlFig(d,o)` | 因果闭环：2–3 组深蓝头对照卡 + 侧边定量图 + 读图提示 + 底部通栏 | `no, title, cards[]{h,t}, fig, figCap, note, bottom, figFirst` |
| `modelFlow(d,o)` | 全链路模型：上方全宽大图 + 读图提示 + 下方 3–4 步箭头横向流程 | `no, title, fig, figCap, note, steps[]{no?,h,t}` |
| `review(d,o)` | 批判评述：总评 + 三列高卡片 + 底部「带走结论」引导行 | `no, title, key, cols[3]{h,items[]}, takeaway{label,main?,cols[]}` |

定制单页时可调用 `bluedeck/bd.js` 构件（`titleBar / keyLine / dashNote / chevronLine / panel / navyHead / navyBlock / label / badge / sqBullets / leadRow / bottomBand / pic / ph / TF`），**不要新造配色**。网格：左右边距 0.4 in，内容区 y 1.0–7.1 in，面板间距 0.28 in。

## 4. 内容规则

- **不编造**：每句来自原文或对原文的忠实压缩。自己提炼的概括句交付时单独列出请用户核对。原文没写的数字写 `【待补】`。
- **英中对照**：`pairs[].en` 用原文**整句**（Cambria 衬线体），不要改写英文；`zh` 是拆解不是直译——点出这句在论证链里的位置。
- **逻辑按听众视角**：为什么做 → 怎么做 → 发现了什么 → 怎么证明的（含统计）→ 有何意义。
- **学术表述**：用「阐明 / 论证 / 调控 / 构效关系 / 协同」，标题写成判断句或问题句，不写口号。
- **富文本标记**（字符串内自动解析）：`[[红色关键词]]`（每块 ≤ 2–3 处）、`{{深蓝}}`、`<<斜体>>`（基因名/物种名/英文术语/统计量）、`\n` 强制换行。
- **分点符号**：要点列表默认统一使用 `➢` 箭头。
- **读图提示**：凡放了原文数据图或机理图的页面（`closeread` / `stepsFig` / `dualFig` / `ctrlFig` / `modelFlow`），**默认加一句 `note`（读图提示）**，点出横纵轴含义、先看哪一栏或关键对比组，帮听众 3 秒看懂图。
- **字号**：正文要点 **18pt 左右**；原文英文 15pt；中文拆解 16–17pt；说明 ≥ 12pt；来源行 9pt。
- **禁用**：左侧竖色条 + 大号高亮数字的 KPI 卡片（AI 味）；引文框左侧竖色条；用形状/色块硬拼流程图或机理图。

## 5. 图位与配图（先定图位，再取图）

**顺序不能反**：先在版式里定好每个图位的尺寸与比例，再按比例裁图或生图。

三类图源：

1. **原文图表（最高优先）** —— 用跨平台脚本 `bluedeck/paperfig.py`（支持 poppler，无 poppler 时自动走 PyMuPDF，Windows 同样可用）：
   ```bash
   python bluedeck/paperfig.py pages 论文.pdf                       # 列出各页图注
   python bluedeck/paperfig.py cover 论文.pdf figs/cover.png        # 导出原文首页缩略图
   python bluedeck/paperfig.py find  论文.pdf 13 velocity p=        # 按文字锚点定位面板（比目测准）
   python bluedeck/paperfig.py grid  论文.pdf 13                    # 需要目测时出百分比网格图
   python bluedeck/paperfig.py crop  论文.pdf 13 .437 .278 .600 .436 figs/fig9d.png
   python bluedeck/paperfig.py join  figs/a.png figs/b.png figs/comp.png   # 两张等高并排
   ```
   `crop` 会打印 `ratio=`，把它填进 `{ path, ratio }`。裁完**逐张打开核对**，确保没有混入相邻面板文字或切掉坐标轴。
2. **示意图 / 概念图** —— `kind: "gpt"`（默认）：
   - **默认在合适位置按净图位尺寸与友好比例留出清晰的浅蓝虚线占位框**（框内自动标明编号、推荐画幅比例与英寸尺寸），并用 `make_hermes_md.py` 导出可直接复制生图的提示词清单，**留给用户用自己偏好的工具生图后通过 `fill_images.py` 一键回填**；
   - 仅当用户明确要求由 Agent 直接代生图时，才调用生图工具生成并核对无错字乱码后回填。
   - **禁止用 PPT 形状或 matplotlib 硬拼丑示意图凑数。**
3. **用户自带图 / 缺 PDF 需检索原图** —— `kind: "real"`（按用户说明逐张对应，不挪用）或 `kind: "paper"`（写全 `source: { ref, doi, url, fig, crop }` 写入任务清单）。

**导出配图任务清单与一键回填**：
```bash
python bluedeck/make_hermes_md.py out_图片占位清单.json 配图任务.md "汇报标题"
python bluedeck/fill_figs.py   out.pptx figs/     # 原文图：完整保留，不裁切，必要时白底补边
python bluedeck/fill_images.py out.pptx generated/ # AI 生图：按图位比例无变形填满
```
图片按占位编号命名（如 `IMG_P4_a.png`）。

## 6. 版面松紧与渲染自检

- **挤**：压低顶部标题/断言条高度；再挤就精简文字，不要继续缩字号。
- **空**：适当放大字号、行距或图位。
- 控制台出现「⚠ 版面警告」或 `audit.py` 报溢出/越界 → **必须精简文字并重跑，别无视**。
- 逐页看 `qa/p-*.png`，重点查：单字断行（「…稳定\n性」）、文字压图、标签块换行、元素重叠、原文图混边。
- 常见细节：颜色不带 `#`；中英混排估算偏乐观，以渲染图为准并用 `\n` 手控断行；中英文间不手动加空格；`closeread` 的 `pairs` 超过 3 组应拆成两页；Cambria Math 根号 `√` 改用 `Cambria`。

## 7. 目录速查

- `bluedeck/bd.js`、`bluedeck/paper.js`：画布、配色与 12 套版式引擎
- `bluedeck/paperfig.py`：跨平台 PDF 原图定位与精确裁切
- `bluedeck/audit.py`：生成后自动体检（标记残留、越界、溢出、占位统计）
- `bluedeck/render.sh`、`bluedeck/render_wps.py`：出 PDF + `qa/p-*.png`（Windows 无 LibreOffice 自动退回 PowerPoint/WPS COM）
- `bluedeck/make_hermes_md.py`、`bluedeck/fill_figs.py`、`bluedeck/fill_images.py`：配图任务清单与一键回填
- `examples/build.example.js`、`examples/smoke_test.js`：最小写作模板与 14 页全版式自检示例
