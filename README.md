![BlueWhite PPT Skills](docs/images/bluewhite.svg)

<p align="center">
  <strong>把论文和工作记录做成可编辑的 PPT</strong><br>
  <a href="#快速开始">快速开始</a> · <a href="#科研汇报">科研样稿</a> · <a href="#工作汇报">工作样稿</a> · <a href="#手动安装">手动安装</a>
</p>

## 快速开始

**把下面两行一起复制给 Codex。** 它会下载、安装并试跑两个技能，你不用手动解压。

```text
https://github.com/dminghao12-dotcom/bluewhite-ppt-skills
请按根目录的 INSTALL.md 安装科研轻量包和工作汇报包，配好依赖并试跑。
```

只需一种技能时，在提示词里保留对应的包名即可。[查看安装说明](INSTALL.md)

<table>
  <tr>
    <td align="center" width="25%"><a href="#scholar"><img src="docs/images/sample-scholar.jpg" alt="学者红《月球撞击坑形态与成因》内页"><br><strong>学者红</strong></a><br><sub>答辩</sub></td>
    <td align="center" width="25%"><a href="#journal"><img src="docs/images/sample-journal.jpg" alt="组会蓝《自注意力如何处理序列》内页"><br><strong>组会蓝</strong></a><br><sub>精读</sub></td>
    <td align="center" width="25%"><a href="#academic"><img src="docs/images/sample-academic.jpg" alt="学术蓝《城市热浪下的住宅降温策略》内页"><br><strong>学术蓝</strong></a><br><sub>研究</sub></td>
    <td align="center" width="25%"><a href="#project"><img src="docs/images/sample-project.jpg" alt="结题蓝《园区光伏与储能调度》内页"><br><strong>结题蓝</strong></a><br><sub>验收</sub></td>
  </tr>
</table>

**安装好后，直接附上材料，说清楚想做什么。**

- **学术答辩**　用学者红做一份 10 分钟的答辩 PPT，重点讲附件里的两项代表作和我的贡献，附逐页讲稿。
- **论文组会**　用组会蓝讲这篇论文，先解释主图，再说结论和局限，听众是刚入组的同学。
- **工作汇报**　根据周报和进度表做季度复盘，对照目标和实际进度，列出延期原因与下一步安排。

<a name="手动安装"></a>

<details>
<summary>手动安装与其他 AI 助手的用法</summary>

- **[科研汇报包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-lite-v3.3.2.zip)**（3.6 MB）　论文组会、开题答辩、项目结题。准备论文、实验图或数据表。
- **[工作汇报包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/blue-report-ppt.zip)**（22 MB）　季度复盘、年终述职。准备周报、进度表或已有 PPT。

下载并解压一个包，把材料和解压出的技能文件夹放在一起。用能读写文件、运行命令的助手打开这个目录。科研汇报请它先读 `research-ppt-skill/SKILL.md`，工作汇报请它先读 `blue-report-ppt/SKILL.md`，再发上面的制稿要求。

没有材料时，可让助手用科研包里的 `room-curve.json` 生成两页室温曲线示例。[查看示例效果](docs/images/room-curve.png) · [科研包排错](research-ppt-skill/INSTALL.md) · [工作包说明](blue-report-ppt/README.md)

</details>

## 科研汇报

四份样稿共 60 页，每份都可单独下载 PPTX、PDF 和 Word 讲稿。

助手会按材料从 **4 种风格、169 个版式** 中选页。喜欢某一页可以直接说「用学者红，像月球撞击坑样稿第 6 页那样，把对比图表和实物照片放在一起」。

[学者红](#scholar)　·　[组会蓝](#journal)　·　[学术蓝](#academic)　·　[结题蓝](#project)　·　[数据与图片来源](research-ppt-skill/references/sample-sources.md)

<a name="先试跑一份样稿"></a>

<a name="scholar"></a>

### 学者红 · 月球撞击坑形态与成因

照片里最亮的山峰比坑缘更高吗？第 6 页将 NASA 月表影像和高度测量放在一起，第 12 页把判读方法变成课堂练习。

**14 页**　[可编辑 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-scholar.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-scholar.pdf) · [Word 讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-scholar.docx) · [放大看全部页面](docs/images/bluewhite-scholar-all.jpg)

[![学者红《月球撞击坑形态与成因》完整 14 页，按从左到右、从上到下的顺序排列](docs/images/bluewhite-scholar-all.jpg)](docs/images/bluewhite-scholar-all.jpg)

<a name="journal"></a>

### 组会蓝 · 自注意力如何处理序列

读《Attention Is All You Need》时，怎么把一张复杂的模型图讲清楚？第 4 页先标明读图顺序，第 5 页再拆开讲注意力计算。

**16 页**　[可编辑 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-journal.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-journal.pdf) · [Word 讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-journal.docx) · [放大看全部页面](docs/images/bluewhite-journal-all.jpg)

[![组会蓝《自注意力如何处理序列》完整 16 页，按从左到右、从上到下的顺序排列](docs/images/bluewhite-journal-all.jpg)](docs/images/bluewhite-journal-all.jpg)

<a name="academic"></a>

### 学术蓝 · 城市热浪下的住宅降温策略

室外气温开始下降，卧室为什么还在升温？第 8 页把三天的温度曲线和第三天下午的局部放大图放在一起。数据来自教学模拟，配有 16 幅 AI 示意图。

**15 页**　[可编辑 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-academic.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-academic.pdf) · [Word 讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-academic.docx) · [放大看全部页面](docs/images/bluewhite-heat-all.jpg)

[![学术蓝《城市热浪下的住宅降温策略》完整 15 页，按从左到右、从上到下的顺序排列](docs/images/bluewhite-heat-all.jpg)](docs/images/bluewhite-heat-all.jpg)

<a name="project"></a>

### 结题蓝 · 园区光伏与储能调度

储能削掉晚高峰后，全天购电峰值去了哪里？第 8–10 页先比较两种充电策略，再用逐时数据表核对关键时段。数据来自教学模拟。

**15 页**　[可编辑 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-project.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-project.pdf) · [Word 讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/bluewhite-project.docx) · [放大看全部页面](docs/images/bluewhite-project-all.jpg)

[![结题蓝《园区光伏与储能调度》完整 15 页，按从左到右、从上到下的顺序排列](docs/images/bluewhite-project-all.jpg)](docs/images/bluewhite-project-all.jpg)

[返回快速开始](#快速开始) · [科研使用指南](research-ppt-skill/README.md) · [字体与版式](research-ppt-skill/references/style-guide.md) · [复现四套样稿的完整包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-v3.3.2.zip)

<details>
<summary>更多学术蓝示例</summary>

- 西向教室的外遮阳设计　[看精选页](docs/images/blueprint-preview.jpg) · [下载 8 页 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/bluewhite-example.pptx)
- 室温曲线与局部放大　[看图表](docs/images/room-curve.png) · [下载 2 页 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/research-charts.pptx)

</details>

## 工作汇报

### 模板交付汇报 · 15 页

第 6 页列出交付清单，第 11 页把验收风险和检查办法左右对照，第 13 页拆解交付任务。工作汇报包包含 36 个版式，也可以用来重排已有 PPT。点击下方任一页可放大。

[下载工作汇报包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/blue-report-ppt.zip) · [36 页可编辑模板](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/raw/refs/heads/main/blue-report-ppt/assets/library.pptx) · [工作汇报指南](blue-report-ppt/README.md) · [返回快速开始](#快速开始)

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

---

[更新记录](CHANGELOG.md) · [历史版本](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases) · [反馈问题](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/issues)

**共同作者**　[@d2dmh](https://github.com/d2dmh) · [@YifanWang-AI](https://github.com/YifanWang-AI) · [@hust-changge](https://github.com/hust-changge)

代码采用 [MIT 许可](LICENSE)。模板、标识和图片按各自的授权条件使用。公开反馈问题时，请隐去个人信息和未发表的数据。
