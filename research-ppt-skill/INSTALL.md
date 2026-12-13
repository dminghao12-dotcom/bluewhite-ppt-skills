# 安装科研 PPT 技能

解压 [科研技能公开包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.0.0/research-ppt-skill-v3.0.0.zip)，或从源码中取出 `research-ppt-skill`。把含有 `SKILL.md` 的整个文件夹放进助手的技能目录。只使用命令行时，直接在这个文件夹内操作即可。

## 安装依赖

使用 Python 3.9 或更高版本。下列命令安装依赖并列出 73 页版式，不需要模板文件。

```bash
python -m pip install -r requirements.txt
python scripts/blueprint.py list
```

想先生成一个能打开的例子，参阅 [7 页试用稿](README.md#无需原件的试用稿)。下载包包含这份试用稿的源文件、3 个学术蓝案例的内容清单和选页索引。**学术蓝原件和完整预览由使用者自行提供。**

## 配置学术蓝原件

`inspect`、`plan`、`build` 和 `sample` 按原件中的对象编号操作。脚本按以下顺序查找文件。指定路径后，请确保该路径可读。

1. 临时使用时，在子命令后传入 `--template "原件的完整路径"`。
2. 长期使用时，将 `PPT_BLUE_TEMPLATE` 设置为原件的文件路径。兼容旧环境变量 `BLUEWHITE_TEMPLATE`。
3. 也可以将文件保持原名 `学术风ppt模板-蓝色.pptx`，放在技能的 `assets/` 内，或执行命令时的当前目录。

用下面的命令检查原件。成功后，`out/slots.json` 会列出三页的图位尺寸、段落、字号和颜色。

```bash
python scripts/blueprint.py inspect 3,5,15 -o out/slots.json
```

73 页原件的 SHA-256 为 `4261388ae1e11631e37dbc4d814b20ecfac7cfe39cbadcf58d79ce111c415837`。另存或修改可能改变指纹。请保留未经另存的文件，校徽和署名通过 [内容清单](references/blueprint-input.md) 更换。

## 字体与预览

- 生成学术蓝 PPTX 只需 lxml 和 Pillow。完整依赖还支持检查工作簿、读取 PDF、生成经典样稿与 Word 讲稿。
- 导出预览需安装 LibreOffice，确保 `soffice` 可用。Windows 也可使用已安装的 PowerPoint，另运行 `python -m pip install pywin32`。
- 模板引用的微软雅黑、思源宋体等字体未内嵌。字体替换可能改变换行，演示前请在目标设备逐页确认标题、图注和表格。

请将原模板及由它生成的完整选页预览保存在本地。对外分享前核对模板、图片和机构标识的授权范围。
