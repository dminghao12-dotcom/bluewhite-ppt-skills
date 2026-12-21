# 工作汇报 PPT

将周报、项目进度表或已有 PPT 整理成可编辑的季度复盘、年终总结或述职报告。内置 36 页蓝色看板式模板，可以整页使用，也可以组合不同页的图表和内容区。

## 用 Codex 安装

把下面两行一起发给 Codex。

```text
https://github.com/dminghao12-dotcom/bluewhite-ppt-skills
请按根目录的 INSTALL.md 安装工作汇报包，配好依赖并试跑。
```

[看 15 页汇报样稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills#工作汇报) · [手动下载](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/blue-report-ppt.zip) · [查看版式目录](references/catalog.md)

## 第一次使用

装好后，附上周报和进度表，把下面这段话发给 Codex。

```text
请用工作汇报技能做一份给部门负责人的季度复盘。
先对照目标与实际进度，再讲延期原因和下一步安排。
缺失的数字标为待确认。将可编辑的 PPTX 保存到“成稿”文件夹。
```

## 在命令行试做 12 页述职报告

下方命令在解压出的 `blue-report-ppt` 目录内运行。使用包内的模拟销售数据，生成 `demo.pptx`。这份命令行练习与首页的 15 页模板交付案例题材不同。请在空白工作副本里试跑，保留自己的原稿。

```bash
python -m pip install -r requirements.txt
python scripts/tpl.py pick assets/library.pptx demo.pptx 1,4,6,9,11,12,18,21,25,27,33,2
python scripts/tpl.py compose demo.pptx assets/library.pptx examples/compose.json
python scripts/tpl.py fill demo.pptx examples/fill.json
python scripts/tpl.py chart demo.pptx examples/chart.json
python scripts/tpl.py check demo.pptx --lib assets/library.pptx
```

要检查排版，运行 `python scripts/tpl.py render demo.pptx`，查看生成的 PDF 和逐页预览。要写入自己的讲稿，再运行 `python scripts/tpl.py notes demo.pptx notes.json`，其中 `notes.json` 由你或助手另行准备。

## 环境要求

- 能读写文件、能执行命令行。
- Python 3 和 lxml：`pip install -r requirements.txt`。openpyxl 可选，装了之后在 PowerPoint 里「编辑数据」能看到新数字。
- 可选：LibreOffice（`soffice`）和 poppler（`pdftoppm`）。装了才能把成品渲染成图片自查，没装也能生成 PPT；Windows 上如果没装 LibreOffice 但装了 PowerPoint 或 WPS，可安装 `pywin32` 通过 `python tpl.py render out.pptx` 走 COM 兜底渲染。

## 目录

```
SKILL.md                 流程与规则（agent 读这个）
scripts/tpl.py           唯一工具：pick / dump / fill / chart / compose / blocks / notes / notes-out / check / render
assets/library.pptx      36 页页库（内嵌字体）
assets/overview-*.jpg    页库总览缩略图
assets/pages/Lxx.jpg     单页大图（带 1 英寸网格，用于组合时选区域）
references/catalog.md    每页用途、页眉/页码段落号、图表、常用区块坐标
examples/                一份 12 页成品的 fill / chart / compose 配置
```
