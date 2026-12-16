# 科研 PPT

**给材料就能开始。** 一份技能共用 73 页学术蓝原模板。助手逐页判断要讲什么、有哪些图和数据，再选合适的原页。无需选择类型或页序。

[下载完整技能](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/research-ppt-skill-v3.2.0.zip) · [打开 8 页可编辑样稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/bluewhite-example.pptx) · [下载原模板](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/academic-blue-73.pptx)

## 直接使用

将本文件夹交给能读写文件、运行命令的助手，附上材料，告诉它汇报时长。可以直接这样说。

```text
请按科研 PPT 技能处理附件。我要讲 10 分钟，重点讲清研究问题、关键图表和局限，附逐页讲稿。
```

助手按 [技能说明](SKILL.md) 操作。文字、表格、图表和备注在 PowerPoint 里都可以继续编辑。图表数据与内嵌 Excel 工作簿同步更新。新稿默认移除原母版校徽。

## 看清实验曲线中的局部变化

把 CSV、Excel 或带有原生图表的 PPTX 交给助手。告诉它要核对的时段或异常。7 种原版式中的 11 个位置支持可编辑折线图、散点图和柱图。全程图和放大图在生成时共用数据源，成稿中各有独立工作簿。后续改数据时应从源文件重新生成，确保两图同步。

[下载两页可编辑示例](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/research-charts.pptx) · [查看填表示例](assets/room-curve.json) · [图表和原始数据](references/research-plots.md)

## 挑选版式

想自己指定部分页面时，双击 [73页版式选择器.html](73页版式选择器.html)。可搜索“三图对照”“技术路线”“原生表格”，按每页配图数筛选。选好后导出清单交给助手。直接告诉助手“第 3 页用模板第 31 页”也可以。

版式可以任意组合。只用一页讲三种状态时选 31。需要解释方法时接 15。有九项分类数据和原始记录，再考虑 48 和 69。对应图文见 [教室采光示例](assets/shading-defense.json)。示例采用 AI 插图和教学假设值。

[安装与排错](INSTALL.md) · [选页指南](references/blueprint-pages.md) · [图文填写规则](references/blueprint-input.md)

<details>
<summary>命令行与其他示例</summary>

在本目录安装依赖后即可运行。下面的示例先按素材筛选原页，再从已有内容生成成稿。输出文件请使用新名字。

```bash
python scripts/blueprint.py list --plots 2
python scripts/finish.py assets/room-curve.json -o out/curves.pptx --notes
```

查看 `out/curves-review/compare.html`，逐页核对原模板、渲染结果和脚本提示。缺少渲染器时可追加 `--no-render` 只检查结构。检查其他已做好的稿件用 `python scripts/review_deck.py 旧稿.pptx --pdf 预览.pdf`。

[森林水文示例](assets/forest-study.json) 展示如何说明假设、观测与限制。[读图练习](assets/reading-practice.json) 演示如何核对原始读数和图上的降幅。所有示例共用同一套规则。

如需重新生成选择器，把内置原件导出为完整的 `原模板.pdf` 后运行 `python scripts/blueprint_gallery.py 原模板.pdf -o out/版式选择器.html`。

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
