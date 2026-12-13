---
name: research-ppt-skill
description: 用《学术风ppt模板-蓝色》原生版式制作可编辑科研 PowerPoint。用于开题、中期、毕业答辩、组会、学术报告、论文精读及大创和项目答辩。按材料选取原模板页，保留字号、字色、图位、分组和信息密度。普通述职、工作复盘仍用 blue-report-ppt。
license: MIT
metadata:
  version: 3.0.1
---

# 科研 PPT · 学术蓝原版

使用者给了指定模板或另有格式要求时，按本次要求执行。这里的默认稿源是 **73 页《学术风ppt模板-蓝色》**。运行命令时以本目录为技能根，内容文件和所有输出存放到工作目录。

## 先看内容，再定原页

1. 根据已有材料确定听众、时长、主问题和证据。只补问影响选页或事实准确性的信息。每页先写出问题或判断，标出支持它的原图、数据、引用和讲稿要点。
2. 阅读 [选页指南](references/blueprint-pages.md) 对应章节，再从原稿预览中查看准备使用的页面。记录“成稿页、原页号、主张、各图位素材、出处”。原稿是可选版式库，可以跳页、重复、换序。正文常用不同证据结构，比较同类结果时可以重复布局。
3. 用 `inspect` 读取各框原文、段落、文字片段、字号、色值、组内换算后的图位比例与字宽。按原来的信息量写正文。长标题、段落或图注放不下，先换原页或改短文字。不能统一套用 18 磅、重排栅格、添加通用结论条、删除原有装饰，也不要把原页截成背景再盖字。
4. 用 `plan` 按选定页序创建 JSON。改好后通过 `build` 原位替换。要保留的对象逐个确认，严禁把示例校名、模板结论、作者、证书或数据当作用户事实。若材料不足，先调整选页或交代缺项。不要借用无关论文图填空。

### 三种场景

- **科研汇报**用 `research`。从科学问题讲到方法、结果和局限。开题用待验证假设和验证设计。中期区分已完成的观测、拟开展的检验和未解决的问题。模拟、观察和干预证据分别陈述。
- **文献精读**用 `paper`。核实论文身份和图像复用条件。原始面板按图号、页码配对，保留图例、轴标、比例尺和显著性标注。用现成的文字槽解释比较对象和主要结果，说明作者推断与汇报者评价各自依据。图源在图注中简写，全引文和页码写在备注。需要定位图时见 `scripts/paperfig.py`。多篇独立成章。
- **项目答辩**用 `defense`。依据申报书和用户材料组织立项依据、方案、验证、团队与风险。预期指标与已验收结果分开。竞赛指定模板优先。项目材料未提供个人照片或证书时，不选依赖这些照片的页。

## 生成

技能自带 73 页原模板 `assets/学术风ppt模板-蓝色.pptx`，默认直接使用。显式传入的 `--template` 或环境变量 `PPT_BLUE_TEMPLATE`、`BLUEWHITE_TEMPLATE` 优先于内置文件。若旧配置指向失效路径，用 `--template` 指向内置原件。若文件缺失或损坏，按 [安装说明](INSTALL.md) 恢复并核对指纹。用户明确要试跑经典版时，参阅 [7 页经典信息图试用稿](README.md#无需原件的试用稿)。

```bash
python scripts/blueprint.py list
python scripts/blueprint.py inspect 3,5,10,15,48,72 -o work/slots.json
python scripts/blueprint.py plan 3,5,10,15,48,72 --scene research -o work/content.json
```

页号从 1 开始。不填页号时，`plan --scene research|paper|defense` 各有一条候选路线。按材料调整。详见 [内容文件和图片规则](references/blueprint-input.md)。[森林开题](assets/forest-study.json) 演示原生流程、图文与局限页，[外遮阳答辩](assets/shading-defense.json) 演示换图、数据图与表格。[读图练习](assets/reading-practice.json) 以课堂自编材料演示精读中的读数核对和证据边界。示例只供理解字段。

```bash
python scripts/blueprint.py build work/content.json -o work/final.pptx --report work/density.json
python scripts/render.py --input work/final.pptx --directory work/view
python scripts/blueprint_check.py work/content.json work/final.pptx --pdf work/view/final.pdf
python scripts/notes_docx.py --input work/final.pptx --output work/讲稿.docx
```

## 交付前核对

- 比较原稿与成稿的同一页，确认标题、编号、强调词、组内箭头、细线、图例、图注、裁切边界和原有遮罩。保留模板的中文字体、拉丁字体和单独字号。替代字体可能改变换行。
- `blueprint_check.py` 检查保存后的形状树、段落与文字格式、数据和讲稿。密度报告比较原文和新内容的宽度，提示过长或明显偏空的地方。每页打开渲染图核实，图表上方的文字定位和小图清晰度尤其需要目视检查。
- 修订时另存新文件。向用户交付可编辑 PPTX 与预览 PDF，按要求提供逐页讲稿。说明实际使用的原页和未补齐的材料。
- 旧版 `dense_deck.py`、文献 JS 和大创模板脚本用于维护旧源文件和试跑经典样稿。普通工作汇报继续使用原有工作汇报技能。
