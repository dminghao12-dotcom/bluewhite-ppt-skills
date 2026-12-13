---
name: dachuang-ppt
description: 兼容原大创和项目申报答辩技能名，适合指定旧名称、维护 deck-starter 源稿或直接套用学校及赛事指定模板。新项目答辩使用 research-ppt-skill 的 defense 场景。
license: MIT
metadata:
  version: 3.0.0
  author: wudddddd
---

# 项目答辩入口

没有赛事强制模板时，按照 [科研 PPT 技能](../research-ppt-skill/SKILL.md) 的 `defense` 场景制作。只安装本入口时，先在同级或现有技能目录里查找 `research-ppt-skill`。

- 把申报书、实际数据和评审要求对齐。逐项区分目前的基础、拟采用的技术路线、验收方法和预期成果。不要把计划写成结果。
- 按原稿 [课题分解、研究条件、风险与计划](../research-ppt-skill/references/blueprint-pages.md) 对应的图片数量选页。没有实际团队或平台材料时，不借用原模板的人物和设备。
- 在科研技能根目录运行 `python scripts/blueprint.py plan --scene defense -o work/defense.json` 生成候选页序。按本项目的证据调整后，用统一的原生填充和检查流程完成答辩稿与讲稿。

若用户指定必须沿用学校或赛事的原件，按 [模板复用说明](references/template-reuse.md) 处理，保护校方标识和指定结构。维护旧工程或用户指定经典版式时看 [旧版项目说明](references/legacy-project.md)。
