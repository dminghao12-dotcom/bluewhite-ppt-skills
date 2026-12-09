# blue-report-ppt（通用版）

蓝色数据看板风格的述职 / 工作汇报 PPT 技能包。它内置一套 36 页的精选页库（由 136 页模板去重而来），有三种用法：
- 整页复用
- 从不同页里截取区块拼成新页
- 把已有 PPT 按这套风格重排

制作时只替换文字、原生图表数据和演讲备注，原版的形状、图标和字体不动。

## 给任意 agent 使用

1. 把整个 `blue-report-ppt` 文件夹交给 agent，或放进它能读取的目录。
2. 对它说：**「先读 blue-report-ppt/SKILL.md，按里面的流程做」**，再给内容或要重排的 PPT。
3. 如果这个 agent 支持 Agent Skills（带 `SKILL.md` 的技能文件夹格式），也可以直接把文件夹放进它的 skills 目录，它会自动识别。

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

## 快速示例

```bash
cp blue-report-ppt/scripts/tpl.py .
python tpl.py pick blue-report-ppt/assets/library.pptx out.pptx 1,4,6,9,11,12,18,21,25,27,33,2
python tpl.py dump out.pptx            # 查看每页可替换的段落号
python tpl.py fill out.pptx fill.json  # 替换文字（宽度超出会提示）
python tpl.py chart out.pptx chart.json
python tpl.py notes out.pptx notes.json
python tpl.py check out.pptx
python tpl.py render out.pptx          # 出 PDF + preview/page-*.png 自查（Windows 无 LibreOffice 时自动退回 PowerPoint/WPS COM）
```
