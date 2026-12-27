# 科研 PPT 技能 v4.3.0

学者红和学术蓝都用内置 PowerPoint 原页制稿。学者红附带四份能独立生成的完整报告。每份都包含正文、图表与逐页讲稿。

## 交给自己的助手

把整个文件夹交给能读取本地文件并运行 Python 的助手。支持技能目录的助手可按自身方式加载 `SKILL.md`。其他助手也能直接运行脚本。只复制说明文件会缺少模板和配图。

```text
请读取 research-ppt-skill/SKILL.md，检查依赖，先问清汇报用途。参考相应的完整样稿，用包内模板和脚本把我的材料做成可编辑 PPT 和逐页讲稿。按汇报时长选页。
```

已经说明用途时直接制稿。开题和中期共用一套结构，按研究进展调整。

| 用途 | 示例 | 标识 | 预览 |
| --- | --- | --- | --- |
| 组会文献汇报 | 自注意力如何处理长句，10 页 | `paper` | [全部页面](assets/reports/paper.jpg) |
| 开题或中期答辩 | 西向教室的外遮阳设计，11 页 | `defense` | [全部页面](assets/reports/defense.jpg) |
| 人才竞选 | 长江学者候选人模拟答辩，17 页 | `talent` | [全部页面](assets/reports/talent.jpg) |
| 科研汇报 | 西向卧室的热响应与夜间降温策略，12 页 | `research` | [全部页面](assets/reports/research.jpg) |

[各类报告的讲法](references/report-types.md) · [模板与图文比例](references/style-guide.md) · [材料来源及模拟说明](references/sample-sources.md)

## 首次安装和验证

从含有 SKILL.md 的目录运行。建议使用独立的 Python 3.9 或更高版本环境。下文的 `python` 指同一个解释器，首次安装依赖需要可用的软件包来源。安装后，四份报告均可离线生成。样稿不依赖 Node、远程服务或原作者的文件路径。

```bash
python -m pip install -r requirements.txt
python scripts/check_install.py
python scripts/reports.py list
```

输出目录请换成项目内未使用的新路径。若不在技能目录运行，使用脚本完整路径。一次生成四份可编辑 PPTX 和 Word 讲稿，或单独生成一份人才答辩稿。

```bash
python scripts/reports.py demo all -o out/四份完整稿
python scripts/reports.py demo talent -o out/人才答辩
```

有 LibreOffice 或支持自动化的 Windows PowerPoint 时，可在 `demo` 命令最后加 `--render`，同时输出 PDF 和逐页对照。Windows PowerPoint 还需要 pywin32。希望检查整套安装时，运行 `python scripts/check_install.py --full --render`。只做 PPTX 和讲稿时无需安装办公软件。

## 用自己的内容起稿

```bash
python scripts/reports.py start 中期答辩 --pages 1,34,39,41,45,17 -o out/新稿
```

新稿目录有三个部分。

- `content.json` 是新稿的填写清单，示例数据、图片和人物信息均已清空。
- `guide.json` 对照文字框、分色位置、参考字数、表头和图位宽高比，便于助手选择材料。
- `media/` 存放自己的图和数据。路径写作 `media/图1.png` 或 `media/读数.csv`，相对于清单。

`--pages` 接受版式号、范围或版式名，可删减、重复和调序。省略时沿用该类样稿的页序。填好后生成成稿。没有渲染器时在下面的命令末尾加 `--no-render`，此时只核对结构、文字和数据。

```bash
python scripts/finish.py out/新稿/content.json -o out/成稿.pptx --notes
```

学者红建议安装思源黑体 CN 与思源宋体 CN Heavy，学术蓝建议安装微软雅黑。缺少同款字体时，实际换行会受操作系统和办公软件影响。可先对照包内 JPG 看标题和图注，再用演示设备确认。两种安装包使用不同分辨率的图片，请整体更新，避免混用脚本和模板。

[版式索引](references/extended-pages.md) · [填写方法](references/blueprint-input.md) · [原生数据图](references/research-plots.md) · [GitHub 首页](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills#scholar)
