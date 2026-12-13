# 安装学术蓝科研技能

[下载完整科研包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.1.0/research-ppt-skill-v3.1.0.zip) · [单独下载 73 页原模板](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.1.0/academic-blue-73.pptx)

**源码和完整科研包都已包含 `assets/学术风ppt模板-蓝色.pptx`。** 直接解压即可，保留文件夹结构。只想手工编辑时，单独下载 PPTX，用 PowerPoint 打开后另存一份。

## 第一次使用

将解压出的 `research-ppt-skill` 文件夹交给助手即可。内置 73 页原模板和可直接打开的 `73页版式选择器.html`。按材料逐页选版，默认无需手动选页。

```text
请读 SKILL.md，自动配置依赖，用我的材料制作一份可编辑的科研 PPT。
```

<details>
<summary>使用命令行</summary>

在技能目录运行以下命令。建议使用 Python 3.9 或更高版本。

```bash
python -m pip install -r requirements.txt
python scripts/blueprint.py build assets/shading-defense.json -o out/defense.pptx
python scripts/blueprint_check.py assets/shading-defense.json out/defense.pptx
```

完成后打开 `out/defense.pptx`。这份 8 页教学样稿使用内置模板中的三图对照、技术路线、原生图表和表格。再次生成时，给输出文件换一个名字。

</details>

## 更新旧版或恢复模板

已有学术蓝内容清单可以直接继续使用。原先的两套独立入口已并入本技能。若先前手动安装过旧入口，新稿直接使用 `research-ppt-skill`。

从 v3.0.0 更新时，可以直接安装 [完整科研包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.1.0/research-ppt-skill-v3.1.0.zip)。如只补原件，将 [单独下载的 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.1.0/academic-blue-73.pptx) 改名为 `学术风ppt模板-蓝色.pptx`，保存到 `research-ppt-skill/assets/`。请保留自己修改过的副本。

默认读取内置文件。排查路径问题时，脚本按以下顺序选择原件。

1. 子命令中传入的 `--template "文件路径"`。
2. 环境变量 `PPT_BLUE_TEMPLATE`，其次是旧变量 `BLUEWHITE_TEMPLATE`。
3. 技能的 `assets/学术风ppt模板-蓝色.pptx`，其次是当前目录中的同名文件。

手动配置的路径会优先使用。要检查内置文件，在技能根目录运行下面的命令，成功后可在 `out/slots.json` 查看三页的图位和文字格式。

```bash
python scripts/blueprint.py inspect 3,5,15 --template "assets/学术风ppt模板-蓝色.pptx" -o out/slots.json
```

73 页原件的 SHA-256 为 `4261388ae1e11631e37dbc4d814b20ecfac7cfe39cbadcf58d79ce111c415837`。另存或修改会影响指纹。校徽和署名通过 [内容清单](references/blueprint-input.md) 更换。

## 字体与预览

- 生成学术蓝 PPTX 只需 lxml 和 Pillow。完整依赖还支持检查工作簿、读取 PDF、生成经典样稿与 Word 讲稿。
- 导出预览需安装 LibreOffice，确保 `soffice` 可用。Windows 也可使用已安装的 PowerPoint，另运行 `python -m pip install pywin32`。
- 模板引用的微软雅黑、思源宋体等字体未内嵌。字体替换可能改变换行，演示前请在目标设备逐页确认标题、图注和表格。

生成新稿时默认移除原母版校徽。替换示例署名、图片和数据后，再核对素材来源与授权范围。
