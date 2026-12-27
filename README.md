![BlueWhite PPT Skills](docs/images/bluewhite.svg)

<p align="center">
  <strong>把论文、实验数据和工作记录做成可编辑的 PPT</strong><br>
  <a href="#快速开始">快速开始</a> · <a href="#scholar">学者红</a> · <a href="#academic">学术蓝</a> · <a href="#工作汇报">工作汇报</a>
</p>

## 快速开始

把下面这句话发给 Codex，或交给能运行 Python 的本地助手。

```text
请按 https://github.com/dminghao12-dotcom/bluewhite-ppt-skills 的 INSTALL.md 安装科研 PPT 技能，配好依赖，用学者红和学术蓝各做一份样稿。
```

[科研轻量包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/research-ppt-skill-lite-v4.3.0.zip) · [科研完整包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/research-ppt-skill-v4.3.0.zip) · [工作汇报包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/blue-report-ppt.zip) · [安装说明](INSTALL.md)

## 科研汇报

<a name="scholar"></a>

### 学者红

用途还没说清时，助手会先问“这次要做什么汇报？” 下面四份都能从头讲到尾，点击任意一页可放大。

[组会文献汇报](#paper)　·　[开题或中期答辩](#defense)　·　[人才竞选](#talent)　·　[科研汇报](#research)

**[打包下载四份完整稿、PDF 和讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-reports-v4.3.0.zip)**　·　[用自己的材料起稿](research-ppt-skill/README.md#用自己的内容起稿)　·　[示例材料来源](research-ppt-skill/references/sample-sources.md)

安装包内也有四份整稿、配图和数据。装好依赖后，在技能目录运行下列命令即可离线生成全部 50 页。

```bash
python scripts/reports.py demo all -o out/学者红
```

<a name="paper"></a>

#### 01　组会文献汇报 · 自注意力如何处理长句

从一个英文长句入手，对照论文里的模型图、公式和两项翻译实验，讨论注意力图能解释什么。

**10 页**　[可编辑 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-paper.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-paper.pdf) · [Word 讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-paper.docx) · [整稿清单](research-ppt-skill/assets/reports/paper.json)

<table>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/paper/01.jpg"><img src="docs/images/scholar/paper/01.jpg" width="320" alt="组会文献汇报 01　封面"></a><br><sub>01　封面</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/paper/02.jpg"><img src="docs/images/scholar/paper/02.jpg" width="320" alt="组会文献汇报 02　汇报目录"></a><br><sub>02　汇报目录</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/paper/03.jpg"><img src="docs/images/scholar/paper/03.jpg" width="320" alt="组会文献汇报 03　长句中的远距离依赖"></a><br><sub>03　长句中的远距离依赖</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/paper/04.jpg"><img src="docs/images/scholar/paper/04.jpg" width="320" alt="组会文献汇报 04　多头注意力"></a><br><sub>04　多头注意力</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/paper/05.jpg"><img src="docs/images/scholar/paper/05.jpg" width="320" alt="组会文献汇报 05　原文图 3 精读"></a><br><sub>05　原文图 3 精读</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/paper/06.jpg"><img src="docs/images/scholar/paper/06.jpg" width="320" alt="组会文献汇报 06　翻译任务对照"></a><br><sub>06　翻译任务对照</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/paper/07.jpg"><img src="docs/images/scholar/paper/07.jpg" width="320" alt="组会文献汇报 07　注意力头数"></a><br><sub>07　注意力头数</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/paper/08.jpg"><img src="docs/images/scholar/paper/08.jpg" width="320" alt="组会文献汇报 08　层数与失活率"></a><br><sub>08　层数与失活率</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/paper/09.jpg"><img src="docs/images/scholar/paper/09.jpg" width="320" alt="组会文献汇报 09　研究局限"></a><br><sub>09　研究局限</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/paper/10.jpg"><img src="docs/images/scholar/paper/10.jpg" width="320" alt="组会文献汇报 10　组会讨论"></a><br><sub>10　组会讨论</sub></td>
  </tr>
</table>

<a name="defense"></a>

#### 02　开题或中期答辩 · 西向教室的外遮阳设计

这份中期答辩从九个座位的采光差异讲到测量方案、假设读数和现场复测。用于开题时可把进展部分换成可行性与预期检验。

**11 页**　[可编辑 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-defense.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-defense.pdf) · [Word 讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-defense.docx) · [整稿清单](research-ppt-skill/assets/reports/defense.json)

<table>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/01.jpg"><img src="docs/images/scholar/defense/01.jpg" width="320" alt="开题或中期答辩 01　封面"></a><br><sub>01　封面</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/02.jpg"><img src="docs/images/scholar/defense/02.jpg" width="320" alt="开题或中期答辩 02　汇报目录"></a><br><sub>02　汇报目录</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/03.jpg"><img src="docs/images/scholar/defense/03.jpg" width="320" alt="开题或中期答辩 03　采光问题"></a><br><sub>03　采光问题</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/04.jpg"><img src="docs/images/scholar/defense/04.jpg" width="320" alt="开题或中期答辩 04　测点与编号"></a><br><sub>04　测点与编号</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/05.jpg"><img src="docs/images/scholar/defense/05.jpg" width="320" alt="开题或中期答辩 05　配对测量"></a><br><sub>05　配对测量</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/06.jpg"><img src="docs/images/scholar/defense/06.jpg" width="320" alt="开题或中期答辩 06　照度计算"></a><br><sub>06　照度计算</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/07.jpg"><img src="docs/images/scholar/defense/07.jpg" width="320" alt="开题或中期答辩 07　分区比较"></a><br><sub>07　分区比较</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/08.jpg"><img src="docs/images/scholar/defense/08.jpg" width="320" alt="开题或中期答辩 08　两种平均算法"></a><br><sub>08　两种平均算法</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/09.jpg"><img src="docs/images/scholar/defense/09.jpg" width="320" alt="开题或中期答辩 09　研究进展"></a><br><sub>09　研究进展</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/10.jpg"><img src="docs/images/scholar/defense/10.jpg" width="320" alt="开题或中期答辩 10　复测计划"></a><br><sub>10　复测计划</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/defense/11.jpg"><img src="docs/images/scholar/defense/11.jpg" width="320" alt="开题或中期答辩 11　答辩交流"></a><br><sub>11　答辩交流</sub></td>
  </tr>
</table>

<a name="talent"></a>

#### 03　人才竞选 · 长江学者候选人模拟答辩

沿用长江学者候选人答辩示例的五章顺序，完整呈现个人经历、立德树人、学术贡献、社会服务和发展计划。人物与业绩为模拟情境。

**17 页**　[可编辑 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-talent.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-talent.pdf) · [Word 讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-talent.docx) · [整稿清单](research-ppt-skill/assets/reports/talent.json)

<table>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/01.jpg"><img src="docs/images/scholar/talent/01.jpg" width="320" alt="人才竞选 01　封面"></a><br><sub>01　封面</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/02.jpg"><img src="docs/images/scholar/talent/02.jpg" width="320" alt="人才竞选 02　个人基本情况"></a><br><sub>02　个人基本情况</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/03.jpg"><img src="docs/images/scholar/talent/03.jpg" width="320" alt="人才竞选 03　教育与工作经历"></a><br><sub>03　教育与工作经历</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/04.jpg"><img src="docs/images/scholar/talent/04.jpg" width="320" alt="人才竞选 04　科研教学荣誉"></a><br><sub>04　科研教学荣誉</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/05.jpg"><img src="docs/images/scholar/talent/05.jpg" width="320" alt="人才竞选 05　立德树人成效"></a><br><sub>05　立德树人成效</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/06.jpg"><img src="docs/images/scholar/talent/06.jpg" width="320" alt="人才竞选 06　教学成果"></a><br><sub>06　教学成果</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/07.jpg"><img src="docs/images/scholar/talent/07.jpg" width="320" alt="人才竞选 07　学生培养"></a><br><sub>07　学生培养</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/08.jpg"><img src="docs/images/scholar/talent/08.jpg" width="320" alt="人才竞选 08　学术创新贡献"></a><br><sub>08　学术创新贡献</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/09.jpg"><img src="docs/images/scholar/talent/09.jpg" width="320" alt="人才竞选 09　研究背景"></a><br><sub>09　研究背景</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/10.jpg"><img src="docs/images/scholar/talent/10.jpg" width="320" alt="人才竞选 10　学术贡献"></a><br><sub>10　学术贡献</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/11.jpg"><img src="docs/images/scholar/talent/11.jpg" width="320" alt="人才竞选 11　科研项目与分工"></a><br><sub>11　科研项目与分工</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/12.jpg"><img src="docs/images/scholar/talent/12.jpg" width="320" alt="人才竞选 12　服务国家战略"></a><br><sub>12　服务国家战略</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/13.jpg"><img src="docs/images/scholar/talent/13.jpg" width="320" alt="人才竞选 13　教育资源共享"></a><br><sub>13　教育资源共享</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/14.jpg"><img src="docs/images/scholar/talent/14.jpg" width="320" alt="人才竞选 14　工作发展潜力"></a><br><sub>14　工作发展潜力</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/15.jpg"><img src="docs/images/scholar/talent/15.jpg" width="320" alt="人才竞选 15　后续工作计划"></a><br><sub>15　后续工作计划</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/16.jpg"><img src="docs/images/scholar/talent/16.jpg" width="320" alt="人才竞选 16　团队与平台"></a><br><sub>16　团队与平台</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/talent/17.jpg"><img src="docs/images/scholar/talent/17.jpg" width="320" alt="人才竞选 17　致谢"></a><br><sub>17　致谢</sub></td>
  </tr>
</table>

<a name="research"></a>

#### 04　科研汇报 · 西向卧室的热响应与夜间降温策略

用三天的室温模拟解释卧室为何比室外晚四小时达到峰值，再比较遮阳和夜间通风各自适用的时段。

**12 页**　[可编辑 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-research.pptx) · [PDF](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-research.pdf) · [Word 讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/scholar-research.docx) · [整稿清单](research-ppt-skill/assets/reports/research.json)

<table>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/research/01.jpg"><img src="docs/images/scholar/research/01.jpg" width="320" alt="科研汇报 01　封面"></a><br><sub>01　封面</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/research/02.jpg"><img src="docs/images/scholar/research/02.jpg" width="320" alt="科研汇报 02　汇报目录"></a><br><sub>02　汇报目录</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/research/03.jpg"><img src="docs/images/scholar/research/03.jpg" width="320" alt="科研汇报 03　西晒与蓄热"></a><br><sub>03　西晒与蓄热</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/research/04.jpg"><img src="docs/images/scholar/research/04.jpg" width="320" alt="科研汇报 04　热平衡模型"></a><br><sub>04　热平衡模型</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/research/05.jpg"><img src="docs/images/scholar/research/05.jpg" width="320" alt="科研汇报 05　对照方案"></a><br><sub>05　对照方案</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/research/06.jpg"><img src="docs/images/scholar/research/06.jpg" width="320" alt="科研汇报 06　温度峰值时差"></a><br><sub>06　温度峰值时差</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/research/07.jpg"><img src="docs/images/scholar/research/07.jpg" width="320" alt="科研汇报 07　措施起效时段"></a><br><sub>07　措施起效时段</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/research/08.jpg"><img src="docs/images/scholar/research/08.jpg" width="320" alt="科研汇报 08　分时降温效果"></a><br><sub>08　分时降温效果</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/research/09.jpg"><img src="docs/images/scholar/research/09.jpg" width="320" alt="科研汇报 09　组合效果"></a><br><sub>09　组合效果</sub></td>
  </tr>
  <tr>
    <td width="33%" align="center"><a href="docs/images/scholar/research/10.jpg"><img src="docs/images/scholar/research/10.jpg" width="320" alt="科研汇报 10　开窗与温差"></a><br><sub>10　开窗与温差</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/research/11.jpg"><img src="docs/images/scholar/research/11.jpg" width="320" alt="科研汇报 11　现场验证"></a><br><sub>11　现场验证</sub></td>
    <td width="33%" align="center"><a href="docs/images/scholar/research/12.jpg"><img src="docs/images/scholar/research/12.jpg" width="320" alt="科研汇报 12　讨论"></a><br><sub>12　讨论</sub></td>
  </tr>
</table>

<a name="academic"></a>

### 学术蓝

以下是《西向教室的外遮阳设计》的两份短稿。学术蓝用两幅并列图比较降幅和遮阳后的照度，学者红用三幅同尺度的图比较不同区域。两稿各 5 页，照度为教学假设。

<table>
  <tr>
    <td width="50%" align="center"><a href="docs/images/dual-scholar.jpg"><img src="docs/images/dual-scholar.jpg" alt="学者红教室采光完整五页"><br><strong>学者红 · 46 种推荐版式</strong></a><br><a href="https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/dual-scholar.pptx">下载 PPTX</a></td>
    <td width="50%" align="center"><a href="docs/images/dual-academic.jpg"><img src="docs/images/dual-academic.jpg" alt="学术蓝教室采光完整五页"><br><strong>学术蓝 · 85 种推荐版式</strong></a><br><a href="https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.3.0/dual-academic.pptx">下载 PPTX</a></td>
  </tr>
</table>

[科研技能使用说明](research-ppt-skill/README.md) · [版式索引](research-ppt-skill/references/extended-pages.md) · [可编辑数据图](research-ppt-skill/references/research-plots.md)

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

[更新记录](CHANGELOG.md) · [反馈问题](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/issues)

**共同作者**　[@d2dmh](https://github.com/d2dmh) · [@YifanWang-AI](https://github.com/YifanWang-AI) · [@hust-changge](https://github.com/hust-changge)

代码采用 [MIT 许可](LICENSE)。模板、标识和图片按各自的授权条件使用。公开反馈问题时，请隐去个人信息和未发表的数据。
