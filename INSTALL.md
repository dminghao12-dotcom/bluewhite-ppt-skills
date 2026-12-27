# 安装 BlueWhite PPT Skills

将仓库地址交给 Codex 或能操作本地文件并运行 Python 的助手，说明需要科研 PPT、工作汇报或两者。只安装所选技能。

```text
请按 https://github.com/dminghao12-dotcom/bluewhite-ppt-skills 的 INSTALL.md 安装科研 PPT 技能，配好依赖，用学者红和学术蓝各做一份样稿。
```

如果已经下载 ZIP，找到内含 `SKILL.md`、`assets/` 和 `scripts/` 的 `research-ppt-skill` 文件夹。解压后保留它的完整结构。用 GitHub 的 **Code → Download ZIP** 下载整个仓库时，只需把其中的技能文件夹交给助手即可。用 Releases 下载时，制稿请选择下表中的技能包。`academic-reports` 和 `scholar-reports` 是成品示例。

### 1. 选择安装包

科研汇报默认使用 v4.4.2 轻量包，包含学者红和学术蓝各四份整稿、配图、数据和逐页预览。需要高分辨率图片或重跑热平衡模型时选完整包。工作汇报使用独立安装包。下载到临时目录，解压前核对 SHA-256。

| 安装包 | 技能目录 |
| --- | --- |
| [科研轻量包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.4.2/research-ppt-skill-lite-v4.4.2.zip) | `research-ppt-skill` |
| [科研完整包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.4.2/research-ppt-skill-v4.4.2.zip) | `research-ppt-skill` |
| [工作汇报包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/blue-report-ppt.zip) | `blue-report-ppt` |

```text
2355bc30cbf8eecf3fc0758b6150cf932edac2a10cb98a6b44cd7c7e0475dac1  research-ppt-skill-lite-v4.4.2.zip
cadb8c4cf8cab2b683b3decff442f518f73d4e27c8376704d1f59398e6c021a3  research-ppt-skill-v4.4.2.zip
c22fa6891cabbb9e2104c6cfff8e165c7a27467663c9ea66bce5c6c4141b16d5  blue-report-ppt.zip
```

<a name="安装目录"></a>

### 2. 安装到当前用户的技能目录

支持 SKILL.md 的其他助手可按各自规则加载整个文件夹。若助手没有技能目录，可直接打开解压目录，要求它读取 SKILL.md 并通过本地命令执行。不能运行 Python 的纯聊天环境无法直接制稿，可使用首页的可编辑文件。

先检查当前 Codex 能发现的同名技能及其来源，包括已有的符号链接。已有安装和请求版本一致时直接复用并验证。不同版本请分开存放，保留已有文件和本地修改，检查正在使用的路径。新安装使用 [Codex 用户技能目录](https://developers.openai.com/codex/skills/)，默认在用户主目录下的 `.agents/skills`。用户指定项目内安装时，使用项目根目录的 `.agents/skills`。

将所选文件夹整体放入技能目录。确认文件结构如下，避免多套一层目录。

```text
.agents/skills/
├── research-ppt-skill/
│   ├── SKILL.md
│   ├── requirements.txt
│   ├── assets/
│   └── scripts/
└── blue-report-ppt/
    ├── SKILL.md
    ├── requirements.txt
    ├── assets/
    └── scripts/
```

### 3. 配置 Python 依赖

使用可用的 Python 3 环境，建议 Python 3.9 或更高版本。优先复用已有的兼容环境。需要新建时，在用户目录下为这两套技能建立可复用的虚拟环境，例如 `~/.venvs/bluewhite-ppt`。后续试跑用同一个解释器。以下命令在各自的技能根目录执行，只运行已选包的步骤。

```bash
python -m pip install -r requirements.txt
```

### 4. 用自带材料验证

请按所选包和版本执行对应命令。`out/` 代表本次试跑用的输出目录。运行前先在技能目录外创建空目录，将命令中的 `out/` 替换为它的绝对路径。不要覆盖已有文件。

**科研 PPT**　默认自检会试跑学者红与学术蓝。要保留样稿时，请为以下命令设置新的输出目录。

```bash
python scripts/blueprint.py styles
python scripts/check_install.py
python scripts/reports.py demo defense --style both -o out/同题答辩
```

上面的命令生成两份同题答辩稿，学者红 11 页，学术蓝 8 页。将 `defense` 换为 `paper`、`talent` 或 `research` 可以更换场合，换为 `all` 可生成两种风格的八份整稿，共 93 页。只要一套时，用 `--style 学者红` 或 `--style 学术蓝`。每份均附逐页 Word 讲稿。若已安装 LibreOffice 或带 pywin32 的 Windows PowerPoint，在 `demo` 命令末尾加 `--render` 可同时输出 PDF。两种安装包均可离线生成八份整稿。

**验证新材料**　换电脑或首次部署时，可用下列命令检查八份整稿、Word 讲稿和红蓝两种模板的 CSV 替换。自检会新建临时项目，依次验证空白清单、原页、三幅可编辑图表和内嵌工作簿。测试数据为教学假设，运行后自动清理。

```bash
python scripts/check_install.py --full
```

加 `--render` 可同时验证 PDF 和逐页对照。上一步的 `demo` 会保留样稿，适合查看效果。自检不会保存成品。

### 5. 用自己的资料制作科研 PPT

用户已经说明汇报类型时直接起稿。未说明时先确认组会文献、开题或中期答辩、人才竞选、科研汇报中的哪一种。把本次项目单独存放，按材料、听众和时长选择版式。请助手先读技能目录下的 `SKILL.md` 及相应样稿，按[新稿填写说明](research-ppt-skill/README.md#用自己的内容起稿)操作。

```bash
python scripts/reports.py start 中期答辩 --style 学术蓝 -o out/我的答辩
```

将图片和数据放进新稿的 `media/`。助手用 `guide.json` 比对位置，按本次材料填写 `content.json`，保留原页编号、图位和颜色分段。填完后运行下列命令。没有渲染器时可加 `--no-render` 生成 PPTX 和 Word，并明确告知用户图文排版尚需核对。

```bash
python scripts/finish.py out/我的答辩/content.json -o out/我的答辩/中期答辩.pptx --notes
```

### 6. 工作汇报的验证

**工作汇报包**　用包里的模拟数据生成 12 页述职示例，检查页数、文件结构和模板文字残留。

```bash
python scripts/tpl.py pick assets/library.pptx out/work.pptx 1,4,6,9,11,12,18,21,25,27,33,2
python scripts/tpl.py compose out/work.pptx assets/library.pptx examples/compose.json
python scripts/tpl.py fill out/work.pptx examples/fill.json
python scripts/tpl.py chart out/work.pptx examples/chart.json
python scripts/tpl.py check out/work.pptx --lib assets/library.pptx
```

若已有 LibreOffice 或可用的 Windows PowerPoint，可另行验证科研预览，运行 `python scripts/check_install.py --render`。缺少渲染器时仍可生成可编辑的 PPTX。

### 7. 告知使用者如何开始

分别说明安装位置、Python 环境和试跑结果，给出示例文件位置。区分结构检查与渲染检查。下一条消息可以直接发「用学者红把附件做成 10 分钟的答辩 PPT，附逐页讲稿」。如果技能列表没有刷新，再重启 Codex。

[科研包安装与排错](research-ppt-skill/INSTALL.md) · [工作汇报说明](blue-report-ppt/README.md)
