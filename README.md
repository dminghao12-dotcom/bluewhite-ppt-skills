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

## 安装后怎么用

把素材发给 AI 助手，在同一条消息里说明汇报场景、页数或时长。有指定模板时，可以一起发。

### 科研场景

- **组会文献精读**（`bluewhite-paper-review-deck`）
  > 用蓝白文献精读 Skill，把附件论文做成 12 页组会 PPT，重点讲清研究问题、核心图表和局限。
- **开题、中期、毕业答辩或进展汇报**（`research-ppt-skill`）
  > 用综合学术汇报 Skill，根据附件里的开题报告和学校模板，做一份 15 分钟的答辩 PPT，配逐页讲稿。
- **大创、竞赛或项目答辩**（`dachuang-ppt`）
  > 用项目答辩 Skill，依据附件里的申报书和赛事模板，做一份 10 分钟的大创中期答辩 PPT。

### 工作场景

- **根据工作材料新建 PPT**
  > 用蓝色工作汇报 Skill，把附件里的季度数据和工作记录做成约 15 页的 PPT，包含主要成果、问题复盘和下季度计划。
- **重排已有 PPT**
  > 用蓝色工作汇报 Skill，把附件里的述职 PPT 改成蓝色数据看板风格，保留原数据和演讲备注。

### 做出示例效果的 3 个关键

很多时候“效果不如示例”，通常不是技能坏了，而是缺了这三步：

1. **先做一次环境体检**：在仓库根目录运行 `python check_env.py`，确认 Python / Node 依赖与预览渲染（LibreOffice 或 Windows 下的 PowerPoint / WPS COM）都已就绪。
2. **一定要走完「体检 → 渲染看图 → 修溢出」闭环**：不看渲染图直接一次交付，最容易出现孤字换行、大块留白或文字压图；让 Agent 跑完渲染并逐页自查，观感会直接上一档。
3. **按需补齐真实原图 / 示意图，并按场景选对套**：
   - 想要**最省心、对模型宽容度最高**：工作汇报优先用模板驱动的 `blue-report-ppt`，文献汇报优先用支持原图直裁的 `bluewhite-paper-review-deck`。
   - 三套科研技能对示意图 / 架构图 / 技术路线图**默认在合适位置按推荐比例留出带尺寸标注的「预留图位」并附生图提示词**，留给用户用自己顺手的工具生图后一键回填，避免弱模型硬拼丑图；首页样稿均为补齐配图后的成稿效果。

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

#### 15 页工作汇报样稿

点击缩略图可查看大图。

<table>
  <tr>
    <td align="center"><a href="docs/images/blue-report/01.jpg"><img src="docs/images/blue-report/01.jpg" width="320" alt="01 · 封面"></a><br>01 · 封面</td>
    <td align="center"><a href="docs/images/blue-report/02.jpg"><img src="docs/images/blue-report/02.jpg" width="320" alt="02 · 目录"></a><br>02 · 目录</td>
    <td align="center"><a href="docs/images/blue-report/03.jpg"><img src="docs/images/blue-report/03.jpg" width="320" alt="03 · 交付回顾"></a><br>03 · 交付回顾</td>
  </tr>
  <tr>
    <td align="center"><a href="docs/images/blue-report/04.jpg"><img src="docs/images/blue-report/04.jpg" width="320" alt="04 · 交付范围"></a><br>04 · 交付范围</td>
    <td align="center"><a href="docs/images/blue-report/05.jpg"><img src="docs/images/blue-report/05.jpg" width="320" alt="05 · 页库构成"></a><br>05 · 页库构成</td>
    <td align="center"><a href="docs/images/blue-report/06.jpg"><img src="docs/images/blue-report/06.jpg" width="320" alt="06 · 交付清单"></a><br>06 · 交付清单</td>
  </tr>
  <tr>
    <td align="center"><a href="docs/images/blue-report/07.jpg"><img src="docs/images/blue-report/07.jpg" width="320" alt="07 · 方案亮点"></a><br>07 · 方案亮点</td>
    <td align="center"><a href="docs/images/blue-report/08.jpg"><img src="docs/images/blue-report/08.jpg" width="320" alt="08 · 制作流程"></a><br>08 · 制作流程</td>
    <td align="center"><a href="docs/images/blue-report/09.jpg"><img src="docs/images/blue-report/09.jpg" width="320" alt="09 · 区块复用方法"></a><br>09 · 区块复用方法</td>
  </tr>
  <tr>
    <td align="center"><a href="docs/images/blue-report/10.jpg"><img src="docs/images/blue-report/10.jpg" width="320" alt="10 · 问题复盘"></a><br>10 · 问题复盘</td>
    <td align="center"><a href="docs/images/blue-report/11.jpg"><img src="docs/images/blue-report/11.jpg" width="320" alt="11 · 模板验收要点"></a><br>11 · 模板验收要点</td>
    <td align="center"><a href="docs/images/blue-report/12.jpg"><img src="docs/images/blue-report/12.jpg" width="320" alt="12 · 发布计划"></a><br>12 · 发布计划</td>
  </tr>
  <tr>
    <td align="center"><a href="docs/images/blue-report/13.jpg"><img src="docs/images/blue-report/13.jpg" width="320" alt="13 · 交付安排"></a><br>13 · 交付安排</td>
    <td align="center"><a href="docs/images/blue-report/14.jpg"><img src="docs/images/blue-report/14.jpg" width="320" alt="14 · 发布检查清单"></a><br>14 · 发布检查清单</td>
    <td align="center"><a href="docs/images/blue-report/15.jpg"><img src="docs/images/blue-report/15.jpg" width="320" alt="15 · 结束页"></a><br>15 · 结束页</td>
  </tr>
</table>

- **36 页模板库**覆盖封面、目录、章节页、指标看板、成果展示、问题复盘和工作计划。
- **支持整页复用和跨页拼接**，保留模板中的形状、图标和原生图表。可以替换文字、图表数据与演讲备注。
- **图表可以继续编辑**。安装 `openpyxl` 后，图表数据和内嵌工作簿一起更新。包内附页库索引、带网格的预览图和 JSON 示例。

[工作汇报 Skill 使用说明](blue-report-ppt/README.md) · [36 页版式目录](blue-report-ppt/references/catalog.md)

---
skill更新时间：每个月1号
<div align="center">
<sub>示例页面均为技能包实际生成，内容与数据为演示用；示例中的校徽请换成你自己单位的。安装细节见各技能目录内文档，更新记录见 <a href="CHANGELOG.md">CHANGELOG.md</a>。MIT 许可。</sub>
</div>

