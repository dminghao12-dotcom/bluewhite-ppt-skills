# 四份样稿的数据与图片来源

[四份成稿与讲稿](../README.md#四份完整样稿) 共 60 页。每份 PPTX 的演讲者备注按页列出资料和口径。使用样稿做自己的汇报时，请更换示例数据、图片与署名，并保留实际使用的素材出处和许可信息。

## 结题蓝 · 园区光伏与储能调度

[生成清单](../assets/showcase/project/content.json) 与 [计算脚本](../assets/showcase/project/model.py) 采用教学假设，比较同一负荷和光伏出力下的充电安排。电费、考核目标和经费表用于演示结题汇报的组织方式。照片来自不同设施，对应的作者、原始文件和授权条件见 [图片来源](../assets/showcase/project/图片来源.md)。

## 学者红 · 月球撞击坑形态与成因

[生成清单](../assets/showcase/scholar/content.json) 把公开月表影像用于教学设计。地貌判读参考 NASA 的 [月球撞击坑专题](https://science.nasa.gov/moon/lunar-craters/)、[第谷坑中央峰](https://science.nasa.gov/resource/tycho-craters-central-peak-on-the-moon/) 和 [东方海盆地](https://science.nasa.gov/moon/lunar-craters/the-explosive-history-of-orientale-basin/)。各图的来源与署名见对应页备注。答辩中的教学安排与评价方案仅作示范。

## 组会蓝 · 自注意力如何处理序列

[生成清单](../assets/showcase/journal/content.json) 精读 Vaswani 等人的《Attention Is All You Need》。模型结构、公式和实验指标参见 [2017 年会议版](https://papers.nips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf)。注意力图参见 [arXiv 第 7 版](https://arxiv.org/pdf/1706.03762v7)。图表按各页所列版本和表号整理，没有重新训练模型。

## 学术蓝 · 城市热浪下的住宅降温策略

[生成清单](../assets/showcase/academic/content.json) 使用 16 幅 AI 示意图。室温曲线和对照数据来自 [教学模型](../assets/showcase/academic/model.py)，只用于解释给定条件下的方案差异。背景可参阅 [城市热岛介绍](https://www.epa.gov/heatislands/what-are-heat-islands) 和 [被动降温设计](https://www.yourhome.gov.au/passive-design/passive-cooling)。实际住宅中的降温效果还需实测验证。

## 复用与核对

在技能根目录运行以下命令，可重建四份样稿并检查预览。只需检查结构时去掉 `--render`。

```bash
python scripts/check_install.py --full --render
```

保留成稿时使用 `python scripts/finish.py assets/showcase/project/content.json -o out/project.pptx --notes`。将两处 `project` 换成 `scholar`、`journal` 或 `academic` 可生成其他样稿。引用第三方图片、论文图表或模板时，请遵循各自的授权条件。
