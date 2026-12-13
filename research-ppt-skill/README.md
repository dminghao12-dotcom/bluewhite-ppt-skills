# 科研 PPT

**给材料就能开始。** 一份技能共用 73 页学术蓝原模板。助手逐页判断要讲什么、有哪些图和数据，再选合适的原页。无需选择类型或页序。

[下载完整技能](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.1.0/research-ppt-skill-v3.1.0.zip) · [打开 8 页可编辑样稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.1.0/bluewhite-example.pptx) · [下载原模板](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.1.0/academic-blue-73.pptx)

## 直接使用

将本文件夹交给能读写文件、运行命令的助手，附上材料，告诉它汇报时长。可以直接这样说。

```text
请按科研 PPT 技能处理附件。我要讲 10 分钟，重点讲清研究问题、关键图表和局限，附逐页讲稿。
```

助手按 [技能说明](SKILL.md) 操作。文字、表格、图表和备注在 PowerPoint 里都可以继续编辑。图表数据与内嵌 Excel 工作簿同步更新。新稿默认移除原母版校徽。

## 挑选版式

想自己指定部分页面时，双击 [73页版式选择器.html](73页版式选择器.html)。可搜索“三图对照”“技术路线”“原生表格”，按每页配图数筛选。选好后导出清单交给助手。直接告诉助手“第 3 页用模板第 31 页”也可以。

版式可以任意组合。只用一页讲三种状态时选 31。需要解释方法时接 15。有九项分类数据和原始记录，再考虑 48 和 69。对应图文见 [教室采光示例](assets/shading-defense.json)。示例采用 AI 插图和教学假设值。

[安装与排错](INSTALL.md) · [选页指南](references/blueprint-pages.md) · [图文填写规则](references/blueprint-input.md)

<details>
<summary>命令行与其他示例</summary>

在本目录安装依赖后即可运行。下面的示例先按素材筛选原页，再从已有内容生成成稿。输出文件请使用新名字。

```bash
python scripts/blueprint.py list 对照 --images 3 --width 150
python scripts/blueprint.py build assets/shading-defense.json -o out/defense.pptx --report out/density.json
python scripts/blueprint_check.py assets/shading-defense.json out/defense.pptx
python scripts/notes_docx.py --input out/defense.pptx --output out/讲稿.docx
```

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
