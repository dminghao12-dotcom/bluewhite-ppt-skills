# 安装与排错

## 让 Codex 安装

把下面两行一起发给 Codex。安装完成后，可以直接发论文和制稿要求。

```text
https://github.com/dminghao12-dotcom/bluewhite-ppt-skills
请按根目录的 INSTALL.md 安装科研轻量包，配好依赖并试跑。
```

[查看 Codex 安装步骤](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/blob/main/INSTALL.md)

## 手动下载

| 需要什么 | 下载 |
| --- | --- |
| 直接用自己的论文、图片和数据制稿 | [科研轻量包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-lite-v3.3.2.zip)，含四套版式和四份短例 |
| 查看高分辨率原模板或重建全部 60 页样稿 | [科研完整包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-v3.3.2.zip)，另含样稿清单、图件和数据 |
| 只想在 PowerPoint 里修改成稿 | [直接下载 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills#科研汇报)，无需安装技能 |

## 手动解压后制作第一份 PPT

1. 解压 ZIP，保留整个 `research-ppt-skill` 文件夹。把它和一篇论文 PDF 放进一个新目录。
2. 用能读写文件并运行命令的助手打开这个目录，例如 Codex。将下方文字发给它。
3. 打开成稿文件夹，检查图表、字体和换行。下一次换一篇论文即可复用。

```text
请先读 research-ppt-skill/SKILL.md 并配置依赖。
用这篇论文做一份 10 分钟的组会 PPT，重点讲清主图、结论与局限。
把可编辑的 PPTX 和逐页讲稿保存到成稿文件夹，并告诉我文件位置。
```

## 在命令行试跑

在解压得到的 `research-ppt-skill` 目录中运行，建议使用 Python 3.9 或更高版本。下面两条命令不需要自己的材料。

```bash
python -m pip install -r requirements.txt
python scripts/finish.py assets/room-curve.json -o out/demo.pptx --notes
```

完成后查看 `out/demo.pptx`、`out/demo.pdf` 和 `out/demo.docx`。第 1 页有全程图和局部图，第 2 页有三张并列图。制稿后可在 `out/demo-review/compare.html` 对照本次用到的模板页与成稿。重复试跑请改用新文件名。

**没有预览软件时**，在第二条命令末尾加 `--no-render`。这样仍有 PPTX 和 Word 讲稿，跳过 PDF 与页面对照。下面的检查命令也可以去掉 `--render`。

## 检查安装

```bash
python scripts/blueprint.py styles
python scripts/check_install.py --render
```

第一条命令应显示四种风格就绪，第二条会试跑四份短例。完整包还可运行 `python scripts/check_install.py --full --render`，核对 60 页整稿。只查一种风格可加 `--style 组会蓝`。

查看有两处可编辑数据图位的组会蓝版式，用 `python scripts/blueprint.py list --style 组会蓝 --plots 2`。想保留一套完整成稿，用完整包运行以下命令。

```bash
python scripts/finish.py assets/showcase/journal/content.json -o out/journal.pptx --notes
```

## 更新旧版或恢复模板

已有学术蓝内容清单可以直接继续使用。原先的两套独立入口已并入本技能。若先前手动安装过旧入口，新稿直接使用 `research-ppt-skill`。

从早期版本更新时，可以直接安装 [完整科研包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-v3.3.2.zip)。如只补原件，将 [单独下载的 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/academic-blue-73.pptx) 改名为 `学术风ppt模板-蓝色.pptx`，保存到 `research-ppt-skill/assets/`。请保留自己修改过的副本。

默认读取内置文件。排查学术蓝路径问题时，脚本按以下顺序选择原件。

1. 子命令中传入的 `--template "文件路径"`。
2. 环境变量 `PPT_BLUE_TEMPLATE`，其次是旧变量 `BLUEWHITE_TEMPLATE`。
3. 技能的 `assets/学术风ppt模板-蓝色.pptx`，其次是当前目录中的同名文件。

手动配置的路径会优先使用。要检查内置文件，在技能根目录运行下面的命令，成功后可在 `out/slots.json` 查看三页的图位和文字格式。

```bash
python scripts/blueprint.py inspect 3,5,15 --template "assets/学术风ppt模板-蓝色.pptx" -o out/slots.json
```

完整包内 73 页原件的 SHA-256 为 `4261388ae1e11631e37dbc4d814b20ecfac7cfe39cbadcf58d79ce111c415837`。另存或修改会影响指纹。校徽和署名通过 [内容清单](references/blueprint-input.md) 更换。

## 字体与预览

- 请安装 `requirements.txt` 中的依赖。数据图表使用 openpyxl 写入独立工作簿，PDF 检查需要 PyMuPDF。
- 导出预览需安装 LibreOffice，确保 `soffice` 可用。Windows 也可使用已安装的 PowerPoint，另运行 `python -m pip install pywin32`。
- 模板引用的微软雅黑、思源宋体 CN Heavy 和思源黑体 CN Medium、Bold、Heavy 等字体未内嵌。字体替换可能改变换行，演示前请在目标设备逐页确认标题、图注和表格。

生成新稿时默认移除原母版校徽。替换示例署名、图片和数据后，再核对素材来源与授权范围。

<details>
<summary>维护者如何打包和复测轻量版</summary>

在完整仓库的 `research-ppt-skill` 目录运行。打包时需要 Node.js 和可供 `require("sharp")` 加载的 sharp。使用发布好的技能包无需安装 Node.js。以下为 macOS 和 Linux 示例。

```bash
python scripts/pack_lite.py -o out/lite.zip
BLUEWHITE_TEST_LITE_ZIP=out/lite.zip python -m unittest discover -s tests -v
```

测试会在独立目录解压，按四套模板逐页核对选页清单，再试跑四份短例。发布前请另外检查本次成稿与原页对照。

</details>
