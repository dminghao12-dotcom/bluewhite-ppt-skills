<div align="center">

# 蓝白 PPT 技能包

**四套技能，生成可编辑的 PowerPoint。**

三套用于科研汇报，覆盖文献精读、学术汇报和项目答辩。一套用于工作汇报，覆盖述职、复盘和工作计划。

</div>

> **一句话安装 / 更新（WorkBuddy、Codex、Claude Code 等通用）**
>
> 直接把下面这句话发给你的 AI 助手，首次安装和后续拉取最新版都用同一句：
>
> ```text
> 帮我安装（或更新到最新版）这个仓库里的全部 PPT 技能，并把对应依赖装好：https://github.com/dminghao12-dotcom/bluewhite-ppt-skills
> ```
>
> 如果只想装其中一套，把「全部」替换成对应技能名即可。

## 科研汇报（3 套）

| 技能 | 适用场景 | 核心特点 |
|---|---|---|
| **`bluewhite-paper-review-deck`** | 组会文献汇报（Journal Club）、单篇深读、多篇各自独立精读 | 内置 12 套默认多版式、开放获取原文图直裁、`➢` 箭头分点、局部斜体、全图配「读图提示」 |
| **`research-ppt-skill`** | 开题、中期、毕业答辩、组会进展、综合学术报告 | 17 种页型与 22 种版式自动搭配、一页一结论、配套 Word 讲稿 |
| **`dachuang-ppt`** | 大创、挑战杯、互联网+、学科竞赛、校级 / 省级项目答辩 | 直接套用你给的学校/赛事模板、以申报书为唯一事实来源、短时评审友好 |

---

### 1. 开放获取文献精读：`bluewhite-paper-review-deck`

专为**组会文献汇报（Journal Club）**打造，把开放获取论文做成结构清晰、图文并茂的蓝白学术 PPT。

![bluewhite-paper-review-deck 生成效果](docs/images/paper-review-overview.jpg)

- **单篇深读优先，也支持多篇独立**：8–16 页默认围绕一篇论文从背景、机制、实验因果到评述完整讲透；提供多篇论文时自动按「分隔页 → 文献速览 → 精读页」独立成章，互不混杂。
- **内置 12 套默认学术版式，相邻页面不重样**：除封面、目录、速览、英中对照精读外，内置**背景对比、步骤拆解、双图对照、因果闭环、全链路模型、批判评述** 6 套内容版式，按论证逻辑自动轮换。
- **原文图表精准裁入 + 读图提示**：先核查 CC BY 等开放获取许可再裁原图，每张数据图 / 机理图统一配一句「读图提示」，帮听众 3 秒抓住坐标轴与核心对比。
- **学术排版细节到位**：分点统一 `➢` 箭头，支持红字关键词、深蓝术语与局部斜体（基因名、英文术语、统计量）；配套配图任务清单与无损回填脚本。

---

### 2. 综合学术汇报：`research-ppt-skill`

适用于**开题、中期、毕业答辩、组会进展汇报与学术报告**。

![research-ppt-skill 生成效果](docs/images/research-scenes-overview.jpg)

- **一页只讲一件事**：页顶一句判断，中间是图、表和分点，页底一句结论，评委扫一眼就知道这页想说什么。
- **页型丰富不重样**：进展总表、问题拆解、论文框架、结果大图解读、对比表、时间轴计划等 17 种推荐页型、22 种版式，按内容自动搭配。
- **图文比例拿捏好**：论文原图尽量完整放大，结果图配「怎么读 / 看到什么 / 说明什么」三段解读。
- **学术语体**：标题和结论用名词化表述，拒绝口号、排比和“AI 味”套话，同步生成逐页讲稿。

---

### 3. 比赛与项目答辩：`dachuang-ppt`

适用于**大创、挑战杯、互联网+、学科竞赛、校级 / 省级项目申报与结题答辩**。

![dachuang-ppt 生成效果](docs/images/dachuang-overview.jpg)

- **直接套你的模板**：在你给的学校或赛事模板上增量修改，封面、目录、结束页原样保留风格；没有模板就用自带的蓝白模板。
- **短时评审友好**：通常 20 页以内、10 分钟左右，页数按答辩时长定，申报书是唯一事实来源，不编数据。
- **版面规整**：蓝色判断句开头、深蓝结论条收尾，分点带 `➢` 箭头和悬挂缩进，表格、卡片、指标一目了然。

---

### 科研汇报的默认规范

- **每一页都是 PowerPoint 原生元素**（文本框、表格、形状、原生图表/原图），不是整页截图，打开就能直接改。
- **投影友好字号**：正文保持 18 pt 左右，后排也看得清；内容过密时精简条目或拆页，不靠缩小字号硬塞。
- **克制的蓝白红配色**：红字只点核心关键词，不用廉价红框色块，也不用“左侧竖条 + 大号数字”的 AI 味卡片。
- **示意图不乱画**：流程图、机理图缺少合适素材时留出按比例定好的空图位，并输出生图提示词清单，生图后一键回填。
- **自检后再交付**：每份稿件都会导出 PDF 并逐页渲染检查断行、重叠与裁图边界，交齐 PPTX、PDF（及配套讲稿 / 配图清单）。

---

## 工作汇报（1 套）

### 1. 蓝色数据看板工作汇报：`blue-report-ppt`

适用于**述职、试用期总结、年中和年终总结、季度复盘、晋升汇报与年度规划**。可以从汇报素材起稿，也可以把已有 PPT 调整为蓝色数据看板风格。

![blue-report-ppt 15 页工作汇报样稿中的封面、数据看板、复盘和交付计划](docs/images/blue-report-overview.jpg)

- **36 页模板库**覆盖封面、目录、章节页、指标看板、成果展示、问题复盘和工作计划。
- **支持整页复用和跨页拼接**，保留模板中的形状、图标和原生图表。可以替换文字、图表数据与演讲备注。
- **图表可以继续编辑**。安装 `openpyxl` 后，图表数据和内嵌工作簿一起更新。包内附页库索引、带网格的预览图和 JSON 示例。

[工作汇报 Skill 使用说明](blue-report-ppt/README.md) · [36 页版式目录](blue-report-ppt/references/catalog.md)

---

## 手动安装与用法参考

如果不想用开头的「一句话安装」，也可以手动克隆并复制到对应助手的技能目录：

```bash
git clone https://github.com/dminghao12-dotcom/bluewhite-ppt-skills.git
cp -R bluewhite-ppt-skills/bluewhite-paper-review-deck ~/.claude/skills/
cp -R bluewhite-ppt-skills/research-ppt-skill          ~/.claude/skills/
cp -R bluewhite-ppt-skills/dachuang-ppt                ~/.claude/skills/
cp -R bluewhite-ppt-skills/blue-report-ppt             ~/.claude/skills/
```

| 你用的是 | 放到哪里 |
|---|---|
| WorkBuddy / Codex | 直接发开头的「一句话安装 / 更新」，或放到对应的 `skills/` 目录 |
| Claude Code | `~/.claude/skills/`（或项目里的 `.claude/skills/`） |
| Claude 网页 / 桌面应用 | 把单个技能文件夹压成 zip，在设置的技能页上传 |
| Hermes Agent | `~/.hermes/skills/productivity/` |
| 其他支持 `SKILL.md` 的助手 | 放进它的技能目录，或让它先读 `SKILL.md` |

### 依赖说明

- **`bluewhite-paper-review-deck`**：Node.js（`pptxgenjs`、`jszip`）+ Python 3（`python-pptx`、`Pillow`）+ LibreOffice + poppler，在目录内执行 `bash install.sh` 即可自动装齐并自检。
- **`research-ppt-skill` / `dachuang-ppt`**：Python 3.10+ + LibreOffice：
  ```bash
  python -m pip install python-pptx python-docx lxml Pillow pymupdf numpy matplotlib
  ```

- **`blue-report-ppt`**：Python 3 和 `lxml`。建议一起装上 `openpyxl`，以同步更新原生图表的内嵌工作簿。用 LibreOffice 和 poppler 渲染后可逐页预览。
  ```bash
  python -m pip install -r blue-report-ppt/requirements.txt
  ```

### 直接这样跟 AI 说

> 用开源蓝白文献汇报那套，把附件这篇论文做成 12 页左右的组会精读 PPT，重点讲清方法和核心图表。

> 帮我做开题答辩 PPT，讲 15 分钟，开题报告在附件里，学校模板只保留校徽。

> 帮我做大创中期答辩，模板和申报书都在附件里，控制在 10 分钟内。

> 用蓝色工作汇报那套，根据附件的季度数据和工作记录做一份 15 页左右的 PPT，包含成果、问题复盘和下季度计划。

<details>
<summary>不用 AI 助手，直接跑本地示例脚本</summary>

```bash
# 1. 文献精读：跑 14 页全版式自检
cd bluewhite-paper-review-deck
bash install.sh
bash bluedeck/render.sh examples/smoke_out.pptx

# 2. 综合学术：用自带示例生成
cd ../research-ppt-skill/assets
python ../scripts/dense_deck.py --content scenes-demo.json --output demo.pptx
python ../scripts/lint.py --input demo.pptx

# 3. 比赛答辩：7 页骨架
cd ../../dachuang-ppt/deck-starter
python -m deck.build2          # 输出 out/样张.pptx

# 4. 工作汇报：按自带示例选页、填字和更新图表
cd ../../blue-report-ppt
python -m pip install -r requirements.txt
python scripts/tpl.py pick assets/library.pptx ../work-report.pptx 1,4,6,9,11,12,18,21,25,27,33,2
python scripts/tpl.py fill ../work-report.pptx examples/fill.json
python scripts/tpl.py chart ../work-report.pptx examples/chart.json
python scripts/tpl.py check ../work-report.pptx
```

工作汇报的自带示例用于演示流程。遇到 `WIDTH WARNINGS` 时，按提示缩短相关文案并重新渲染检查。

</details>

---

<div align="center">
<sub>示例页面均为技能包实际生成，内容与数据为演示用；示例中的校徽请换成你自己单位的。安装细节见各技能目录内文档，更新记录见 <a href="CHANGELOG.md">CHANGELOG.md</a>。MIT 许可。</sub>
</div>
