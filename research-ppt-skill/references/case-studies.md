# 首页三份新稿

两种安装包和仓库源码都带有下列三份稿的用途清单、可编辑内容、配图和数据。在技能目录执行，或把脚本路径换为安装目录下的绝对路径。将输出写到自己项目里的新目录。

```bash
python scripts/reports.py cases all -o out/三份样稿
```

有 LibreOffice 或支持自动化的 Windows PowerPoint 时，在命令末尾加 `--render`。每份会多出 PDF 和原页对照。仅重做一份时，把 `all` 换成表内标识。默认导出可编辑 PPTX、逐页 Word 讲稿和可独立编辑的制稿目录。

| 报告 | 查看全稿 | 选版输入 | 定稿内容 |
| --- | --- | --- | --- |
| 文献汇报 · 上海口袋绿地 | [paper · 10 页](../assets/cases/paper/preview.jpg) | [用途与图表](../assets/cases/paper/brief.json) | [逐页内容](../assets/cases/paper/content.json) |
| 开题答辩 · 电池容量预测 | [defense · 10 页](../assets/cases/defense/preview.jpg) | [用途与图表](../assets/cases/defense/brief.json) | [逐页内容](../assets/cases/defense/content.json) |
| 人才竞选 · 医学图像教学（模拟） | [talent · 12 页](../assets/cases/talent/preview.jpg) | [用途与图表](../assets/cases/talent/brief.json) | [逐页内容](../assets/cases/talent/content.json) |

## 学习样稿的排法

- 论文第 3 页先看两张空间分布图，再读右侧关系图。第 5 页左边看距离分组，右边追到每个样地的读数。没有数据点的原图保留出处与比例尺。
- 开题第 2 页的局部窗口直接引用全程曲线。第 5 页的三张图共用纵轴范围。第 9 页的四个研究阶段对应四个时间节点，宽图留给原文曲线。
- 人才竞选第 3 页沿用履历、学位和月桂栏。第 4 页的四张活动照可以单独换。第 8 页同框比较复测人数和初测人数。第 10 页同一道题与两次阅卷的分歧并排，说明申报人做的具体改动。

`cases` 用实际材料重新检索版式，核对所选页和图表位置，再用随包定稿内容重建文件。每个输出目录中的 `brief.json` 说明各页要讲什么，`selection.json` 记录候选，`content.json` 保留文字及讲稿，`media/` 存放图和数据。示例页数及版式只用于复现。

制作用户自己的稿件，先看同类型样稿的读图顺序，再按[材料选版](layout-search.md)。用本次提供的资料另写用途清单。不要照搬署名、成绩、证明材料、模拟数据或研究结论。图表能否编辑取决于原始材料，带工作簿的图表可改数据，原论文插图可替换。

## 资料出处与使用范围

**上海口袋绿地**　Wu 等（2021），[Estimating the Cooling Effect of Pocket Green Space in High Density Urban Areas in Shanghai, China](https://doi.org/10.3389/fenvs.2021.657969)，[补充材料](https://doi.org/10.3389/fenvs.2021.657969.s001)。图 1–6 取自原文，部分图按分图裁切。第 5 页根据[补充表 1](../assets/cases/paper/media/补充表1_样地强度与距离.csv)中 37 个有效距离复算。原文对偏热样地数有出入，未把距离空缺计作零。曲线使用文中拟合公式。

**电池容量预测**　Saha 与 Goebel（2007），[NASA Ames 电池数据](https://www.nasa.gov/ames/intelligent-systems/pcoe/datasets/)。本次 MATLAB 记录取自[公开镜像的固定版本](https://github.com/psanabriaUC/BatteryDatasetImplementation/tree/0007aead10cb85aafdd11fb3de1d64186c7c6c05/battery_data)，[整理后的放电记录](../assets/cases/defense/media/all_discharges.csv)含 4 只电芯、636 次放电。实验设施图来自 [NASA SHARP Lab](https://www.nasa.gov/ames/intelligent-systems/sharp-lab/)，按版面裁切，仅说明设施类型。第 3 页取 [Qin 等（2016）](https://doi.org/10.3390/en9110896)图 5、[McKinney 等（2026）](https://doi.org/10.1109/OJIES.2026.3718055)图 6，第 9 页取 [Xu 等（2019）](https://doi.org/10.3390/en12091685)图 1–2。模型比较是拟开展的工作。

上述论文图按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 标明作者和来源，相关素材保留各自权利。逐页出处和处理方法见每份报告的备注。

**人才竞选**　周岚为虚构人物。项目、履历及[班级测评](../assets/cases/talent/media/模拟读图评分.csv)、[跨校复核](../assets/cases/talent/media/模拟跨校复核.csv)均为示例。照片与证明材料来自学者红脱敏模板，仅展示版面。正式申报须换成本人的真实材料。
