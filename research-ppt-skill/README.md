# 科研 PPT

把论文、实验数据或项目材料交给能运行命令的 AI 助手，告诉它**讲给谁听、讲多久、重点讲什么**。助手从 169 个版式里选页，输出可编辑的 PowerPoint，按需附 PDF 和逐页讲稿。

[下载轻量包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-lite-v3.3.2.zip) · [预览 60 页科研样稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills#科研汇报) · [安装与排错](INSTALL.md)

## 第一次使用

解压后，把整个 `research-ppt-skill` 文件夹和论文放进同一工作目录。用 Codex 等助手打开这个目录，附上论文，发出下面这段话。

```text
请先读 research-ppt-skill/SKILL.md，配置依赖，用附件做一份 10 分钟的组会汇报。
重点解释论文中最重要的一张图，说明对照组、主要发现和研究局限。
请把可编辑的 PPTX 和逐页讲稿放进成稿文件夹。
```

还没准备材料时，把任务改成“用包内的 room-curve.json 生成两页室温曲线示例，附逐页讲稿”。第 1 页对照全程和局部，第 2 页并列比较三个指标。打开 PPTX，选中图表即可编辑数据。

## 四种风格

可以让助手自动选，也可以直接说出风格名。下面的页码指各套模板中的原始编号。

| 风格 | 原页号 | 适合的材料 | 一句示例 |
| --- | --- | --- | --- |
| 组会蓝 | 2–60 | 论文原图、实验对照、方法与局限 | “原图放右边，左边按阅读顺序讲清每一步。” |
| 学术蓝 | 1–73 | 研究进展、技术路线、时间序列 | “用一张全程图和一张放大图解释峰值。” |
| 结题蓝 | 1–20 | 任务书、考核指标、经费表 | “把目标、完成值和验收证据放在一起。” |
| 学者红 | 1–17 | 个人贡献、代表作、教学答辩 | “每项贡献先讲问题，再放图和证据。” |

[字体、色彩和信息密度](references/style-guide.md) · [图文填写规则](references/blueprint-input.md) · [可编辑图表](references/research-plots.md)

## 四份完整样稿

在 [完整包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-v3.3.2.zip) 或仓库中点击题目可看内容清单。每套的配图和数据都在对应目录，展示时请保留实际引用的 [资料来源](references/sample-sources.md)。

| 风格与题目 | 篇幅 | 下载 |
| --- | --- | --- |
| [结题蓝 · 园区光伏与储能调度](assets/showcase/project/content.json) | 15 页 | [PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-project.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-project.pdf) · [逐页讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-project.docx) |
| [学者红 · 月球撞击坑形态与成因](assets/showcase/scholar/content.json) | 14 页 | [PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-scholar.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-scholar.pdf) · [逐页讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-scholar.docx) |
| [组会蓝 · 自注意力如何处理序列](assets/showcase/journal/content.json) | 16 页 | [PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-journal.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-journal.pdf) · [逐页讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-journal.docx) |
| [学术蓝 · 城市热浪下的住宅降温策略](assets/showcase/academic/content.json) | 15 页 | [PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-academic.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-academic.pdf) · [逐页讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-academic.docx) |

## 看清实验曲线中的局部变化

把 CSV、Excel 或带有原生图表的 PPTX 交给助手。告诉它要核对的时段或异常。四套风格共 42 个图位支持可编辑折线图、散点图和柱图。全程图和放大图在生成时共用数据源，成稿中各有独立工作簿。后续改数据时应从源文件重新生成，确保两图同步。

[下载两页可编辑示例](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/research-charts.pptx) · [查看填表示例](assets/room-curve.json) · [图表和原始数据](references/research-plots.md)

## 指定某一页的排版

例如“学术蓝第 31 页用来对照三种状态”。需要解释方法时可以接第 15 页。指定版式时仍要检查内容与图位是否匹配。[学术蓝页号索引](references/blueprint-pages.md) 和 [教室采光示例](assets/shading-defense.json) 可供参考。

<details>
<summary>命令行与其他示例</summary>

以下命令适用于完整包与源码，轻量包请参考 [轻量包说明](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/blob/v3.3.2/research-ppt-skill/LITE.md)。下面的示例先按素材筛选原页，再从已有内容生成成稿。输出文件请使用新名字。

```bash
python scripts/check_install.py --render
python scripts/blueprint.py styles
python scripts/blueprint.py list --style 组会蓝 --plots 2
python scripts/finish.py assets/showcase/project/content.json -o out/project.pptx --notes
```

查看 `out/project-review/compare.html`，逐页核对原模板、渲染结果和脚本提示。缺少渲染器时可追加 `--no-render` 只检查结构。检查其他已做好的稿件用 `python scripts/review_deck.py 旧稿.pptx --pdf 预览.pdf`。

[森林水文示例](assets/forest-study.json) 展示如何说明假设、观测与限制。[读图练习](assets/reading-practice.json) 演示如何核对原始读数和图上的降幅。所有示例共用同一套规则。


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
