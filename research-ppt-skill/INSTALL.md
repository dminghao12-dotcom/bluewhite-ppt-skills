# 科研 PPT 技能 v4.4.2

学者红和学术蓝都用内置 PowerPoint 原页制稿。每种风格各有四份完整报告。每份都包含正文、图表与逐页讲稿。

## 交给自己的助手

把整个文件夹交给能读取本地文件并运行 Python 的助手。支持技能目录的助手可按自身方式加载 `SKILL.md`。其他助手也能直接运行脚本。只复制说明文件会缺少模板和配图。

```text
请读取 research-ppt-skill/SKILL.md，在同一 Python 环境安装依赖并试跑。汇报用途不清楚时先问我。用包内原模板和脚本把我的材料做成可编辑 PPT 与逐页 Word 讲稿，按内容和时长选页。
```

如果你从 GitHub 下载了整个仓库，先打开其中的 `research-ppt-skill` 文件夹。只有 PPTX、PDF 和讲稿的作品压缩包供浏览、修改，制稿需要包含 `SKILL.md`、`scripts/` 和 `assets/` 的[技能包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.4.2/research-ppt-skill-lite-v4.4.2.zip)。

已说明用途时直接制稿。开题和中期共用一套结构，按研究进展调整。

| 用途 | 示例 | 标识 | 学者红 | 学术蓝 |
| --- | --- | --- | --- | --- |
| 组会文献汇报 | 自注意力如何处理长句 | `paper` | [10 页](assets/reports/paper.jpg) | [8 页](assets/reports/academic/paper.jpg) |
| 开题或中期答辩 | 西向教室的外遮阳设计 | `defense` | [11 页](assets/reports/defense.jpg) | [8 页](assets/reports/academic/defense.jpg) |
| 人才竞选 | 长江学者候选人模拟答辩 | `talent` | [17 页](assets/reports/talent.jpg) | [12 页](assets/reports/academic/talent.jpg) |
| 科研汇报 | 西向卧室的降温策略 | `research` | [12 页](assets/reports/research.jpg) | [15 页](assets/reports/academic/research.jpg) |

[各类报告的讲法](references/report-types.md) · [模板与图文比例](references/style-guide.md) · [材料来源及模拟说明](references/sample-sources.md)

## 学术蓝如何选原页

先按图文之间的关系和原始图片比例选择原版式。下例分别查找能放三幅分组数据图的页面、能容纳横向原图及局部细节的页面。

```bash
python scripts/blueprint.py list --style 学术蓝 --relation 分组数据 --plots 3
python scripts/blueprint.py list --style 学术蓝 --relation 原图与局部 --ratios 2:1,4:3
```

成稿检查会提示反复使用的图片和目录、需要核对的图表刻度，以及少量散点占据主图等情况。结合每页要回答的问题决定是否改动。演示前核对原图标注、数字、讲稿和投影可读性。

## 首次安装和验证

从含有 SKILL.md 的目录运行。建议使用独立的 Python 3.9 或更高版本环境。下文的 `python` 指同一个解释器，首次安装依赖需要可用的软件包来源。安装后，八份报告均可离线生成。样稿不依赖 Node、远程服务或原作者的文件路径。

```bash
python -m pip install -r requirements.txt
python scripts/check_install.py
python scripts/reports.py list
```

在新电脑上，建议再运行 `python scripts/check_install.py --full`。它会在临时目录里复现八份整稿，然后新建空白清单，换一份 CSV，按红蓝两种模板各生成一页。检查结束后自动清理试跑文件。想保留样稿请使用下面的 `demo` 命令。

输出目录请换成项目内未使用的新路径。若不在技能目录运行，使用脚本完整路径。可选任一风格生成四份可编辑 PPTX 和 Word 讲稿，也可以只做其中一份。省略 `--style` 时，`demo` 与 `start` 沿用学者红。用 `demo all --style both` 可同时生成八份，分别存进 `scholar` 和 `academic` 子目录。

```bash
python scripts/reports.py demo all --style 学者红 -o out/学者红
python scripts/reports.py demo all --style 学术蓝 -o out/学术蓝
python scripts/reports.py demo talent --style 学术蓝 -o out/人才答辩
```

有 LibreOffice 或支持自动化的 Windows PowerPoint 时，可在 `demo` 命令最后加 `--render`，同时输出 PDF 和逐页对照。Windows PowerPoint 还需要 pywin32。希望检查整套安装时，运行 `python scripts/check_install.py --full --render`。只做 PPTX 和讲稿时无需安装办公软件。

## 用自己的内容起稿

把原文、图表和演讲时长交给助手。下面是可以直接使用的请求。

```text
用学术蓝做一份 10 分钟中期答辩。先核对我的研究计划、已完成的工作和数据，再选择原页。用 reports.py start 建空白清单，填入我提供的图表、来源与讲稿，用 finish.py 生成可编辑 PPTX 和 Word。能渲染时请逐页对照原模板，修正遮挡和换行。
```

助手先在技能目录运行下列起稿命令之一，页码按本次材料替换。资料与成品可以放在技能目录外。


```bash
python scripts/reports.py start 中期答辩 --style 学术蓝 --pages 3,19,45,69,27,15,70,72 -o out/新稿
python scripts/reports.py start 中期答辩 --style 学者红 --pages 1,34,39,41,45,17 -o out/红色答辩
python scripts/reports.py start 人才竞选 --style 学术蓝 -o out/蓝色答辩
```

新稿目录有三个部分。

- `content.json` 是新稿的填写清单，示例数据、图片和人物信息均已清空。
- `guide.json` 对照文字框、分色位置、参考字数、表头和图位宽高比，便于助手选择材料。
- `media/` 存放自己的图和数据。路径写作 `media/图1.png` 或 `media/读数.csv`，相对于清单。

`--pages` 使用所选风格的版式号、范围或版式名，可删减、重复和调序。省略时沿用该类样稿的页序。填好后生成成稿。没有渲染器时在下面的命令末尾加 `--no-render`，此时只核对结构、文字和数据。

```bash
python scripts/finish.py out/新稿/content.json -o out/成稿.pptx --notes
```

若报错，先确认执行脚本和安装依赖使用同一个 Python 解释器。模板缺失或指纹不符时，重新解压完整的同一版本技能包。若找不到渲染器，先用 `--no-render` 输出可编辑稿，并说明尚未检查投影效果。

学者红建议安装思源黑体 CN 与思源宋体 CN Heavy，学术蓝建议安装微软雅黑。缺少同款字体时，实际换行会受操作系统和办公软件影响。可先对照包内 JPG 看标题和图注，再用演示设备确认。两种安装包使用不同分辨率的图片，请整体更新，避免混用脚本和模板。

[版式索引](references/extended-pages.md) · [填写方法](references/blueprint-input.md) · [原生数据图](references/research-plots.md) · [GitHub 首页](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills#scholar)
