# ![BlueWhite PPT Skills · 蓝白 PPT 技能包](docs/images/bluewhite.svg)

<p align="center">
  <strong>用一份科研技能，把材料做成可编辑的蓝白 PPT</strong>
</p>
<p align="center">
  <a href="https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/research-ppt-skill-v3.2.0.zip"><strong>科研包下载</strong></a> ·
  <a href="https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/academic-blue-73.pptx">73 页模板</a> ·
  <a href="#快速开始">AI 制作</a> ·
  <a href="#工作汇报">工作汇报</a>
</p>

[![三种状态的图文对照、测量方法、照度降幅与逐点核算。](docs/images/blueprint-preview.jpg)](docs/images/blueprint-preview.jpg)

<p align="center">
  <a href="https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/bluewhite-example.pptx"><strong>下载上图的 8 页可编辑样稿</strong></a><br>
  <sub>西向教室的外遮阳设计 · AI 插图与教学假设数据</sub>
</p>

## 快速开始

**让 AI 制作**　把材料发给能读写本地文件、运行命令的助手，再复制下面这句话。科研技能自带 73 页原模板，助手会逐页选择合适的版式。

```text
请从 https://github.com/dminghao12-dotcom/bluewhite-ppt-skills
安装或更新 research-ppt-skill，配好依赖，按附件内容选用内置版式，直接生成可编辑的 PPT。
```

装好后，只需发材料。想控制时长或重点，可以补一句“讲 10 分钟，重点解释图 2 和图 3，最后说明结论的适用范围”。

**自己改稿**　[下载原模板](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/academic-blue-73.pptx) 或 [打开样稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/bluewhite-example.pptx)，用 PowerPoint 另存后修改。无需安装技能。

## 长曲线里的局部变化

[![同一组室温数据的 72 小时全程与前 6 小时放大图](docs/images/room-curve.png)](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/research-charts.pptx)

左图保留全部 865 个采样点，右图直接取自同一组数据。放大后可以看清，初始偏差为 2.40 ℃，到第 6 小时只剩 0.06 ℃。两张图都能在 PowerPoint 中编辑。

[下载两页科研图表示例](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/research-charts.pptx) · [教学模拟数据](research-ppt-skill/assets/room-trace.csv) · [图表用法](research-ppt-skill/references/research-plots.md)

## 怎样选版式

同一份汇报可以自由组合 73 个原页。先看这一页要表达什么，再对照图位、数据维度和原文字量。原来的字体、字号、字色、图框和分组关系都保留。

以首页的教室外遮阳样稿为例，百叶展开后，哪个座位的照度降幅最大？

| 这一页要讲什么 | 选用的原页 | 为什么适合 |
| --- | --- | --- |
| 教室西晒和百叶的不同状态 | 31 · 三图对照 | 三个图框各自换图，解释和图片一一对应。 |
| 怎样在相同条件下比较座位 | 15 · 技术路线 | 每列放一个问题、对照思路和操作步骤，保留原有箭头。 |
| 九个测点中谁的降幅最大 | 48 · 原生柱状图 | 九根柱子并排比较，A2 降幅为 56%。图表内的 Excel 数据可以继续修改。 |
| 56% 是怎样算出来的 | 69 · 逐项核对表 | 九行数据与测点逐一对应，A2 从 1,250 lx 降至 550 lx。 |

如果只有一张主图，就选适合解释这张图的页面。需要看局部细节时，可以把完整图和放大图排在一起。没有对应数据的页可以直接跳过。

[浏览 73 页版式索引](research-ppt-skill/references/blueprint-pages.md) · [查看样稿源文件](research-ppt-skill/assets/shading-defense.json)

<details>
<summary>想自己指定版式或手动安装</summary>

[下载完整科研包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/research-ppt-skill-v3.2.0.zip)，解压后双击 `73页版式选择器.html`。按图片数量、数据图位或关键词筛选，点选页面后把清单交给助手。也可以直接告诉它“把方法页换成原模板第 15 页”。

手动安装时，将解压出的 `research-ppt-skill` 整个目录放进助手的技能目录即可。更多说明见 [安装与排错](research-ppt-skill/INSTALL.md)。

</details>

<details>
<summary>用命令行复现样稿</summary>

### 先试跑一份样稿

使用 Python 3.9 或以上版本。解压科研包后在解压目录运行。

```bash
cd research-ppt-skill
python -m pip install -r requirements.txt
python scripts/finish.py assets/shading-defense.json -o out/defense.pptx --notes
```

输出包括可编辑 PPTX、预览 PDF 和逐页讲稿。检查目录内的 `compare.html` 可对照原页与成稿。导出预览需 LibreOffice 或 Windows PowerPoint。仅作结构检查时追加 `--no-render`。

### 换成自己的材料

可用原页号和内容关键词混合选页，任意调整顺序或重复使用。下面的命令先找有三个图位的对照页，再生成供填写的清单。

```bash
python scripts/blueprint.py list 对照 --images 3 --width 150
python scripts/blueprint.py plan 3,三图对照,技术路线,柱状图,表格,72 -o out/content.json
```

按 [图文规则](research-ppt-skill/references/blueprint-input.md) 填写 `out/content.json`，将上方 `finish.py` 命令中的内容文件换为此清单，输出另取新名。原生图表和表格要核对维度。预览时再检查断行、图例和裁切。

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

<details>
<summary>从旧版更新时，原来的稿件还能用吗？</summary>

已有学术蓝清单按原页号继续生成，不必改写。原有 JS 和 Python 源稿维护工具集中在 [历史工程](legacy/README.md)。新装只需科研技能。以前单独安装过旧技能时，直接点名使用 `research-ppt-skill` 即可。旧工作汇报不受影响。

</details>

<details>
<summary>如何更换校徽或恢复模板？</summary>

生成新稿时默认移除原母版校徽。把自己的标识发给助手，或通过 [内容清单](research-ppt-skill/references/blueprint-input.md) 的 `logo` 字段指定图片。请将手工编辑的版本另存。如遇指纹不匹配，参阅 [恢复说明](research-ppt-skill/INSTALL.md)。

</details>

遇到排版问题，可在 [Issues](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/issues) 附上原页号和脱敏截图。请勿公开未发表的论文或个人信息。

---

项目代码采用 [MIT 许可](LICENSE)。机构标识、第三方模板和论文配图按各自的授权条件使用。计划每月 1 日更新，具体变更见 [更新日志](CHANGELOG.md) 和 [发布记录](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases)。
