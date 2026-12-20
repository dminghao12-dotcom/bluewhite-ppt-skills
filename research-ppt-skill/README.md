# 科研 PPT

同一个技能有四种科研风格。可以直接说“用组会蓝精读这篇论文”“用结题蓝对照任务书”或“用学者红讲代表作”。未指定时由助手结合材料和听众选择。原学术蓝清单可以继续用。

[轻量包 · 6.1 MB](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/research-ppt-skill-lite-v3.3.1.zip) · [完整包 · 133 MB](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/research-ppt-skill-v3.3.1.zip) · [安装帮助](INSTALL.md) · [查看全部成稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/tag/v3.3.1)

## 四种风格

两个包均有 169 个可选版式。日常制稿推荐 [轻量包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/research-ppt-skill-lite-v3.3.1.zip)，保留离线缩略图、四份短例、可编辑图表和原生排版。仓库与完整包另含高清预览和整套样稿素材。解压后双击 `四种风格版式选择器.html`，选中一种风格，点“看样稿”查看整套内容。可以使用键盘左右键翻页、单独加入某一页，或点“沿用整套页序”。已有选择时会追加，导出的是待填清单。四种风格各有自己的清单。

切换风格后可点“对比同题单页”，对照四种版式如何呈现同一份室温数据。

| 风格 | 原页号 | 适合的内容 | 可运行的教学示例 |
| --- | --- | --- | --- |
| 结题蓝 | 1–20 | 任务与考核、经费表、成果证明 | [核对表](assets/room-project.json) |
| 学者红 | 1–17 | 个人贡献、项目经历、团队计划 | [验证计划](assets/room-scholar.json) |
| 组会蓝 | 2–60 | 论文摘要、双图精读、方法与局限 | [全程和局部](assets/room-journal.json) |
| 学术蓝 | 1–73 | 研究进展、技术路线、数据分析 | [原版曲线](assets/room-curve.json) |

[风格与组件](references/style-guide.md) 列出了各套版式的常用字体、字号、字色、信息量和图文组合。三个新增模板使用已移除个人示例资料的版本。学术蓝沿用 73 页原版式。

## 四份完整样稿

点击题目查看生成清单。每份清单所在目录包含配套图件和数据，具体适用范围见 [样稿来源](references/sample-sources.md)。

| 风格与题目 | 篇幅 | 下载 |
| --- | --- | --- |
| [结题蓝 · 园区光伏与储能调度](assets/showcase/project/content.json) | 15 页 | [PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-project.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-project.pdf) · [逐页讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-project.docx) |
| [学者红 · 月球撞击坑形态与成因](assets/showcase/scholar/content.json) | 14 页 | [PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-scholar.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-scholar.pdf) · [逐页讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-scholar.docx) |
| [组会蓝 · 自注意力如何处理序列](assets/showcase/journal/content.json) | 16 页 | [PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-journal.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-journal.pdf) · [逐页讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-journal.docx) |
| [学术蓝 · 城市热浪下的住宅降温策略](assets/showcase/academic/content.json) | 15 页 | [PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-academic.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-academic.pdf) · [逐页讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-academic.docx) |

## 直接使用

将本文件夹交给能读写文件、运行命令的助手，附上材料，告诉它汇报时长。可以直接这样说。

```text
请按科研 PPT 技能处理附件。我要讲 10 分钟，重点讲清研究问题、关键图表和局限，附逐页讲稿。
```

助手按 [技能说明](SKILL.md) 操作。文字、表格、图表和备注在 PowerPoint 里都可以继续编辑。图表数据与内嵌 Excel 工作簿同步更新。新稿默认移除原母版校徽。

## 看清实验曲线中的局部变化

把 CSV、Excel 或带有原生图表的 PPTX 交给助手。告诉它要核对的时段或异常。四套风格共 42 个图位支持可编辑折线图、散点图和柱图。全程图和放大图在生成时共用数据源，成稿中各有独立工作簿。后续改数据时应从源文件重新生成，确保两图同步。

[下载两页可编辑示例](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/research-charts.pptx) · [查看填表示例](assets/room-curve.json) · [图表和原始数据](references/research-plots.md)

## 原版学术蓝选页

使用轻量包时，在四种风格选择器内切换到学术蓝。完整包也可以双击 [73页版式选择器.html](73页版式选择器.html)。可搜索“三图对照”“技术路线”“原生表格”，按每页配图数筛选。选好后导出清单交给助手。直接告诉助手“第 3 页用模板第 31 页”也可以。

版式可以任意组合。只用一页讲三种状态时选 31。需要解释方法时接 15。有九项分类数据和原始记录，再考虑 48 和 69。对应图文见 [教室采光示例](assets/shading-defense.json)。示例采用 AI 插图和教学假设值。

[安装与排错](INSTALL.md) · [选页指南](references/blueprint-pages.md) · [图文填写规则](references/blueprint-input.md)

<details>
<summary>命令行与其他示例</summary>

以下命令适用于完整包与源码，轻量包请参考 [轻量包说明](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/blob/v3.3.1/research-ppt-skill/LITE.md)。下面的示例先按素材筛选原页，再从已有内容生成成稿。输出文件请使用新名字。

```bash
python scripts/check_install.py --render
python scripts/blueprint.py styles
python scripts/blueprint.py list --style 组会蓝 --plots 2
python scripts/finish.py assets/showcase/project/content.json -o out/project.pptx --notes
```

查看 `out/project-review/compare.html`，逐页核对原模板、渲染结果和脚本提示。缺少渲染器时可追加 `--no-render` 只检查结构。检查其他已做好的稿件用 `python scripts/review_deck.py 旧稿.pptx --pdf 预览.pdf`。

[森林水文示例](assets/forest-study.json) 展示如何说明假设、观测与限制。[读图练习](assets/reading-practice.json) 演示如何核对原始读数和图上的降幅。所有示例共用同一套规则。

四风格选择器的重建办法见 [安装说明](INSTALL.md)。单独重建学术蓝选择器时，把学术蓝原件导出为完整的 `原模板.pdf` 后运行 `python scripts/blueprint_gallery.py 原模板.pdf -o out/版式选择器.html`。

## 无需原件的试用稿

仅维护经典信息图时使用。下列 7 页示例带有两张示例图和四个预留图位，配图说明在 `out/images/`。

```bash
python scripts/prep_figs.py assets/starter-minimal.json out/ready.json
python scripts/dense_deck.py --content out/ready.json --output out/starter.pptx
python scripts/lint.py --input out/starter.pptx
```

</details>

## 旧工程

旧版信息图 JSON 和脚本可继续使用，参阅 [原说明](references/legacy-readme.md) 和 [原版式接口](references/legacy-info.md)。
