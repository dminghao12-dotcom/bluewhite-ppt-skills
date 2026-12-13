---
name: bluewhite-paper-review-deck
description: 兼容原文献精读技能名，适合用户指定旧名称或需要维护已有 bluedeck JS 源稿时使用。新文献汇报使用 research-ppt-skill 的 paper 场景。
license: MIT
metadata:
  version: 3.0.0
---

# 文献精读入口

新稿直接使用 [科研 PPT 技能](../research-ppt-skill/SKILL.md) 的 `paper` 场景。仅安装本入口时，在同级的 `research-ppt-skill` 或现有技能目录中查找完整引擎和原模板。

1. 从用户论文中提取研究问题、对照、假设与实际结论。先确认引用和复用条件，按作者、年份、图号登记每一项证据。
2. 结合 [原稿选页指南](../research-ppt-skill/references/blueprint-pages.md)，选择能容纳原文图表的版式。用 `paperfig.py` 定位原图，优先完整保留轴、图例和显著性标记。把阅读提示放入同页原有文字框，引用信息放到图注与讲稿。
3. 在科研技能根目录运行 `python scripts/blueprint.py plan --scene paper -o work/paper.json` 可获得一条示范页序。按材料增减，填写后用科研技能的 build、render 和 blueprint_check 流程完成。

只有用户明确要求维护旧 JS 源稿时，使用 [旧版接口与版式说明](references/legacy-js.md)。保留原项目的图片占位清单、图号和讲稿。
