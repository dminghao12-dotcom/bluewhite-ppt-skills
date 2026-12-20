# 安装科研 PPT 技能

[轻量包 · 6.1 MB](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/research-ppt-skill-lite-v3.3.1.zip) · [完整包 · 133 MB](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/research-ppt-skill-v3.3.1.zip) · [下载四套成稿与讲稿](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/tag/v3.3.1)

解压后保留整个 `research-ppt-skill` 目录，把它和材料一起交给能运行命令的助手。源码与科研包均已内置四套模板。只想看版式时，双击 `四种风格版式选择器.html` 即可离线浏览，无需安装 Python。

```text
请读 SKILL.md，配置依赖，用我的材料制作一份可编辑的科研 PPT。
```

**日常制稿推荐轻量包。** 四种风格、169 个版式、60 页样稿缩略图和四份短例均可离线使用。轻量包压缩了内置图片，自己的图件按原文件嵌入。需要高清原页或整套样稿源文件时，再下载完整包。两个版本请分别解压。

## 安装后验证

在解压出的技能根目录，用同一 Python 环境运行（建议 Python 3.9 或更高版本）。快速试跑不会修改原件或创建长期输出。渲染需要本机 LibreOffice 或 Windows PowerPoint，结构检查可独立使用。

```bash
python -m pip install -r requirements.txt
python scripts/check_install.py
python scripts/check_install.py --render
```

最后一条命令会试跑四份短例。完整包和源码可以使用 `python scripts/check_install.py --full --render` 试跑四套整稿。可加 `--style 学者红` 只查一套。需要保留成品时，运行对应的 `finish.py`。用英文标识 project、scholar、journal 或 academic 替换下面路径中的 journal。

```bash
python scripts/finish.py assets/showcase/journal/content.json -o out/journal.pptx --notes
```

`--full` 会逐套运行完整清单并检查 PPTX、Word 和页序，加 `--render` 还检查预览和原页对照。请将检查输出保留在本机，检查通过后仍要用演示设备查看实际字体和折行。出现同名输出提示请另选文件名。手工改过的 PPTX 不会回写清单。

## 查看版式与示例

学术蓝模板位于 `assets/学术风ppt模板-蓝色.pptx`。结题蓝、学者红和组会蓝分别使用 `assets/editions/` 下的 `project.pptx`、`scholar.pptx`、`journal.pptx`。新增版式保留配图位置，已移除示例人物、证书和校徽。生成时用自己的图件和资料填入。组会蓝的可选页码沿用原稿 P2–60，P1 为说明。

下面的命令检查模板是否就绪，列出能容纳两幅数据图的组会蓝版式，再生成一份短例。若要保留自己修改过的内容，请给输出换一个名字。

```bash
python scripts/blueprint.py styles
python scripts/blueprint.py list --style 组会蓝 --plots 2
python scripts/finish.py assets/room-journal.json -o out/short.pptx
```

完成后打开 `out/short.pptx` 和 `out/short.pdf`，在 `out/short-review/compare.html` 逐页对照。缺少渲染器时给生成命令加 `--no-render`，仅检查结构。

<details>
<summary>重新生成离线选择器</summary>

在技能根目录运行 `python scripts/blueprint_gallery.py --styles -o out/四种风格版式选择器.html`。若要带完整样稿，先用 `finish.py` 分别生成四份预览 PDF，按英文标识命名为 `project.pdf`、`scholar.pdf`、`journal.pdf`、`academic.pdf`，再给选择器命令加 `--showcase PDF目录`。同题对比使用四份 room 示例对应的 PDF，沿用相同的命名规则，放在另一目录，用 `--examples 另一目录` 加入。

</details>

## 更新旧版或恢复模板

已有学术蓝内容清单可以直接继续使用。原先的两套独立入口已并入本技能。若先前手动安装过旧入口，新稿直接使用 `research-ppt-skill`。

从早期版本更新时，可以直接安装 [完整科研包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.1/research-ppt-skill-v3.3.1.zip)。如只补原件，将 [单独下载的 PPTX](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.2.0/academic-blue-73.pptx) 改名为 `学术风ppt模板-蓝色.pptx`，保存到 `research-ppt-skill/assets/`。请保留自己修改过的副本。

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

测试会在独立目录解压，按四套模板逐页核对选页清单，再试跑四份短例。发布前请另外检查渲染结果和离线选择器。

</details>
