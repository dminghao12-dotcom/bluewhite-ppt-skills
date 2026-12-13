# ![BlueWhite PPT Skills · 蓝白 PPT 技能包](docs/images/bluewhite.svg)

<p align="center">
  <strong>从论文与工作记录生成可编辑的蓝白 PPT</strong>
</p>
<p align="center">
  <a href="https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.0.1/research-ppt-skill-v3.0.1.zip"><strong>完整科研包</strong></a> ·
  <a href="https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.0.1/academic-blue-73.pptx">73 页原模板</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#工作汇报">工作汇报</a>
</p>

[![西向教室的外遮阳设计。依次展示三图对照、技术路线、九点照度图与原始读数表。](docs/images/blueprint-preview.jpg)](docs/images/blueprint-preview.jpg)

<p align="center">
  <sub>西向教室的外遮阳设计 · AI 插图与教学假设数据</sub><br>
  <a href="research-ppt-skill/assets/shading-defense.json">查看 8 页样稿源文件</a> ·
  <a href="research-ppt-skill/references/blueprint-pages.md">浏览 73 页版式索引</a>
</p>

> [!TIP]
> **v3.0.1 已内置 73 页《学术风ppt模板-蓝色》。** 下载 [完整科研包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.0.1/research-ppt-skill-v3.0.1.zip) 即可 [生成上图的 8 页答辩样稿](#先试跑一份样稿)。只想在 PowerPoint 里改稿，可以 [单独下载原模板](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.0.1/academic-blue-73.pptx)。

## 快速开始

### 交给 AI 助手

将下面这句话发给能读写本地文件、执行命令的助手。只做科研汇报时，安装 `research-ppt-skill` 即可。

```text
请从 https://github.com/dminghao12-dotcom/bluewhite-ppt-skills 安装或更新
research-ppt-skill 和 blue-report-ppt，安装依赖并在仓库根目录运行 check_env.py。
保留我已有的模板和成稿。用内置的 73 页学术蓝模板生成 8 页外遮阳答辩样稿。
```

安装后附上材料，告诉助手听众、时长和最想讲清的问题。下面四个例子可以直接改写。

| 场景 | 可以这样说 | 示例文件 |
| --- | --- | --- |
| 科研进展<br>`research` | 给课题组做一份 12 分钟的开题汇报。把研究假设和验证它所需的观测放在同一页，附讲稿。 | [森林水文开题<br>11 页](research-ppt-skill/assets/forest-study.json) |
| 文献精读<br>`paper` | 组会精读这篇论文。逐图说明比较对象、读数与局限，在备注中保留原文页码和图号。 | [课堂读图练习<br>4 页](research-ppt-skill/assets/reading-practice.json) |
| 项目答辩<br>`defense` | 依据申报书做 8 分钟答辩。重点解释方案怎么验证，区分已完成的实验和预期指标。 | [教室外遮阳<br>8 页](research-ppt-skill/assets/shading-defense.json) |
| 述职复盘<br>`blue-report-ppt` | 按季度数据重排这份工作汇报，保留演讲备注，把未达标的指标和下季度措施放在一起。 | [工作汇报配置](blue-report-ppt/examples) |

### 先试跑一份样稿

使用 Python 3.9 或以上版本。下载科研包的用户解压后，从 `cd research-ppt-skill` 开始运行。脚本会自动读取 [内置模板](research-ppt-skill/assets/学术风ppt模板-蓝色.pptx)。

```bash
git clone https://github.com/dminghao12-dotcom/bluewhite-ppt-skills.git
cd bluewhite-ppt-skills
cd research-ppt-skill
python -m pip install -r requirements.txt
python scripts/blueprint.py build assets/shading-defense.json -o out/defense.pptx --report out/density.json
python scripts/blueprint_check.py assets/shading-defense.json out/defense.pptx
```

打开 **`out/defense.pptx`**，在第 5 页点选柱状图查看数据，在第 6 页核对原始读数。`out/density.json` 记录各页与原模板的字宽差异。另有 [7 页经典信息图示例](research-ppt-skill/README.md#无需原件的试用稿) 和 [36 页工作汇报模板库](#工作汇报)。

## 学术蓝原版

科研、文献和项目答辩共用 [一份科研技能](research-ppt-skill/SKILL.md)。从原稿选择合适的页面，再按对象编号替换内容。标题字级、局部强调色、段落间距、图框与箭头分组都沿用所选页面。正文过长时，先检查具体文字框的字宽，再精简文字或另选版式。

**百叶展开后，哪个座位的照度降幅最大？** 样稿用四页把设计方案、对照方法、降幅和原始读数串起来。下表的页码对应原模板。

| 原页 | 要讲清的问题 | 在 PowerPoint 里可以修改什么 |
| --- | --- | --- |
| 31 · 三图对照 | 西晒、展开百叶、调整叶片分别是什么状态？ | 原来共用同一图片的三个图框可分别换图，保留各自裁切范围。 |
| 15 · 技术路线 | 怎样比较不同座位，又控制光照条件？ | 按列修改问题、思路与操作，保留组内箭头和标题层级。 |
| 48 · 原生图表 | 九个座位中，哪个测点照度降幅最大？ | A2 降幅为 56%。修改数据时，图表和内嵌 Excel 工作簿同步更新。 |
| 69 · 读数核对 | 56% 是怎样算出来的？ | 在原生表格里核对 A2 从 1,250 lx 降至 550 lx，再对照三幅示意图。 |

### 复现首页样稿

按 [快速开始](#先试跑一份样稿) 生成答辩稿后，在 `research-ppt-skill/` 内执行以下命令，将备注导出为逐页讲稿。

```bash
python scripts/notes_docx.py --input out/defense.pptx --output out/讲稿.docx
```

安装 LibreOffice 或在 Windows 配置 PowerPoint 与 `pywin32` 后，可以导出 PDF 和逐页预览图。检查脚本核对文字样式、形状位置、图片、图表数据、表格和备注。最后在演示设备检查换行与图注。

```bash
python scripts/render.py --input out/defense.pptx --directory out/view
python scripts/blueprint_check.py assets/shading-defense.json out/defense.pptx --pdf out/view/defense.pdf
```

<details>
<summary><strong>换成自己的课题，如何选页和填图？</strong></summary>

运行 `list` 查看 73 页文字索引，用 `inspect` 查看图位宽高比、原文长度和字号，用 `plan` 创建待填写清单。

```bash
python scripts/blueprint.py list
python scripts/blueprint.py inspect 3,5,31,15,48,69,70,72 -o out/slots.json
python scripts/blueprint.py plan 3,5,31,15,48,69,70,72 --scene defense -o out/content.json
```

按 [字段说明](research-ppt-skill/references/blueprint-input.md) 填写 `out/content.json`，再将上面 `build` 和 `blueprint_check.py` 的输入换成这份文件，输出另取新名。涉及论文图时保留坐标、图例、来源和必要的证据限定。默认移除原母版校徽，可通过 `logo` 指定本单位标识。

喜欢看图选页时，可将原件导出为完整的 73 页 PDF，按照 [离线选择器说明](research-ppt-skill/README.md#挑选版式) 生成本地页面。选中的版式可以换序和重复使用。

</details>

## 工作汇报

[`blue-report-ppt`](blue-report-ppt/README.md) 保留原版 36 页蓝色看板。你可以直接抽取整页，也可以把不同页面的指标、图表和计划区块拼到一页。已有的文字、图表和备注配置继续可用。

<p align="center">
  <a href="docs/images/blue-report/04.jpg"><img src="docs/images/blue-report/04.jpg" width="49%" alt="交付范围与数据看板"></a>
  <a href="docs/images/blue-report/11.jpg"><img src="docs/images/blue-report/11.jpg" width="49%" alt="模板验收要点"></a>
</p>

[浏览 36 页目录](blue-report-ppt/references/catalog.md) · [查看模板库](blue-report-ppt/assets/library.pptx) · [文字配置](blue-report-ppt/examples/fill.json) · [图表配置](blue-report-ppt/examples/chart.json)

<details>
<summary><strong>展开全部 15 页工作汇报样稿</strong></summary>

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

</details>

## 常见问题

**已经安装 v3.0.0，怎么补上模板？**

下载 [完整科研包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.0.1/research-ppt-skill-v3.0.1.zip) 更新技能，或 [只下载 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.0.1/academic-blue-73.pptx)，将文件改名为 `学术风ppt模板-蓝色.pptx`，放进 `research-ppt-skill/assets/`。如果此前设置过 `PPT_BLUE_TEMPLATE` 或 `BLUEWHITE_TEMPLATE`，请检查它是否仍指向旧文件。

**为什么文件名相同，仍提示原件指纹不匹配？**

原稿的对象编号决定每段文字和每张图写到哪里。另存或修改可能改变文件内容。请核对 [原件指纹与加载顺序](research-ppt-skill/INSTALL.md)，保留最初的文件，用内容清单替换校徽和署名。

**有旧版工程，如何继续修改？**

旧文件仍可使用 [科研信息图脚本](research-ppt-skill/references/legacy-info.md)、[文献 JS 工程](bluewhite-paper-review-deck/references/legacy-js.md) 或 [大创工程](dachuang-ppt/references/legacy-project.md)。新增的学术蓝清单按原页对象编号填写，两种清单格式分开使用。

**如何反馈排版问题？**

请在 [Issues](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/issues) 说明操作系统、Python 版本、渲染工具、原页号和复现命令，附上脱敏后的最小示例或局部截图。请勿公开未发表的论文、原模板或个人信息。

---

项目代码采用 [MIT 许可](LICENSE)。机构标识、第三方模板和论文配图按各自的授权条件使用。计划每月 1 日更新，具体变更见 [更新日志](CHANGELOG.md) 和 [发布记录](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases)。
