# 科研 PPT · 学术蓝原版

一份技能覆盖科研汇报、文献精读和项目答辩。按《学术风ppt模板-蓝色》选页，在原有文本框和图位中换内容，保留母版、字体、图层、箭头、阴影、段落、表格与图表的原生格式。

[安装与依赖](INSTALL.md) · [技能入口](SKILL.md) · [73 页选页指南](references/blueprint-pages.md) · [JSON 字段](references/blueprint-input.md)

**已内置 [73 页学术蓝原件](assets/学术风ppt模板-蓝色.pptx)**，也可以 [单独下载 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.0.1/academic-blue-73.pptx)。首次运行可参考 [8 页外遮阳答辩样稿](INSTALL.md#第一次使用)。

## 使用学术蓝原版

把论文、申报书或课题材料交给助手，可直接说“用科研 PPT 技能做一份开题汇报，按原版学术蓝模板选页，讲清问题、研究设计与验证方法，配逐页讲稿。”

安装依赖后，下面的命令将使用内置模板生成森林水文开题稿、预览和讲稿。生成时默认移除原母版校徽，可替换为本单位标识。新建输出文件时请使用不同的文件名。

```bash
python scripts/blueprint.py build assets/forest-study.json -o out/forest.pptx --report out/density.json
python scripts/render.py --input out/forest.pptx --directory out/view
python scripts/blueprint_check.py assets/forest-study.json out/forest.pptx --pdf out/view/forest.pdf
python scripts/notes_docx.py --input out/forest.pptx --output out/讲稿.docx
```

[森林开题](assets/forest-study.json) 使用原稿已有的生态示意图，演示如何保留科学问题、假设、干旱路径、观测方案和分析图的层级。[外遮阳答辩](assets/shading-defense.json) 使用虚构教学数据和三张教室插图，演示同一图片在不同原稿图框中的独立替换，及原生图表与表格填写。[四页读图练习](assets/reading-practice.json) 用于组会教学，未引用真实论文。示例不代表实测研究。

## 挑选版式

将内置模板导出为 73 页的 `原模板.pdf`，执行下列命令。在浏览器打开生成的 HTML，点选页面并导出待填写的 JSON。同一页可以重复选择，每次填写不同的内容。

```bash
python scripts/blueprint_gallery.py 原模板.pdf -o out/版式选择器.html
```

在命令行也可以用 `list` 看全稿、`inspect` 读指定页的原文和排版、`plan` 写内容清单、`build` 生成成品。原版抽页命令 `sample` 用于比对原貌，保留模板本身的示例内容。

## 无需原件的试用稿

需要沿用经典信息图版式时，可以生成下面的 7 页试用稿。附带两张示例图，另有四个图位留待替换，配图说明在 `out/images/`。

```bash
python scripts/prep_figs.py assets/starter-minimal.json out/ready.json
python scripts/dense_deck.py --content out/ready.json --output out/starter.pptx
python scripts/lint.py --input out/starter.pptx
```

## 旧工程

旧版 JSON 与信息图脚本继续保留。需要更新已经制作的旧稿时，参阅 [原说明](references/legacy-readme.md) 和 [原版式接口](references/legacy-info.md)。新模板清单使用形状编号，与旧的 regions 布局分开。
