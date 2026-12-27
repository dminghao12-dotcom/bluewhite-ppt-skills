# 学者红和学术蓝的样稿来源

[新版三份样稿的论文、数据、图号和模拟说明](case-studies.md)


### 组会文献汇报

《自注意力如何处理长句》的[学者红](../assets/reports/paper.json)与[学术蓝](../assets/reports/academic/paper.json)使用 Vaswani 等的 [Attention Is All You Need，2017 年会议版](https://papers.nips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf) 图 1、图 2、式（1）、第 3.2.2 节和第 3.5 节。比较结果使用会议版表 2 和表 3。表 2 的英法大模型得分为 41.0。学术蓝将表 3 的头数、层数与随机失活率并列展示，柱高为开发集基础版 25.8 分减去所选设置的分数。未换算的原值保存在该页备注。注意力可视化单独引用 [arXiv 第七版第 13 页图 3](https://arxiv.org/pdf/1706.03762v7#page=13)。图内公式随论文原图展示。分组验证是组会讨论建议。

### 开题或中期答辩

《西向教室的外遮阳设计》的[学者红](../assets/reports/defense.json)与[学术蓝](../assets/reports/academic/defense.json)均为中期答辩示范。教室和窗框为场景示意，照度来自 [九个测点的教学假设](../assets/shading-defense.json) 第 6 页。单点降幅按两次照度差除以百叶收起时的照度。九个单点降幅的算术平均值为 32.0%，按九个点平均照度计算的降幅约为 37.8%。现场复测尚属计划。另有同题短例 [学者红](../assets/dual-scholar.json) 和 [学术蓝](../assets/dual-academic.json)。

### 人才竞选

[长江学者候选人模拟答辩](../assets/reports/talent.json) 沿用《长江学者（神经信号 红色）》示例的 17 个原生页面与五章结构，图件取自原模板展示画面。[学术蓝](../assets/reports/academic/talent.json)按相同五章组织，使用蓝色版式的履历、项目表和研究计划页。两份的封面和备注均标记模拟情境。姓名、履历、荣誉、团队分工、文章数和经费均为示范内容。人员与证书等使用模板的示例画面，不能用作真实申报证明。图片、论文图表和标识的权利归各自权利人。

### 科研汇报

[学者红的西向卧室算例](../assets/reports/research.json)与[学术蓝的住宅降温策略](../assets/reports/academic/research.json)使用 AI 建筑示意图和单房间教学模型。从首日早上 6 时起模拟 72 小时，每 15 分钟取值。全程曲线和第 55–70 小时的局部图共用同一份数据。第三夜均温按 22 时至次日 5 时 45 分的 32 次读数计算，降幅取舍入前的差。开窗敏感性比较另设室温初值 34 ℃。现场测量仍为计划。[模型和参数](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/blob/v4.4.2/research-ppt-skill/assets/showcase/academic/model.py) 随完整包提供。

[其他版式](extended-pages.md) 中的室温估计误差来自 [室温教学模拟](../assets/room-trace.csv)，每 5 分钟一次。经费、验收和项目分工为教学设定。
