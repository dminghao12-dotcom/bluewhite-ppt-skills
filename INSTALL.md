# 安装 BlueWhite PPT Skills

## 一句话安装科研 PPT 技能

复制下面这句话发给 Codex，或其他能联网、读写文件和运行 Python 的智能体。智能体负责获取文件、安装依赖和自检。

```text
请按 https://github.com/dminghao12-dotcom/bluewhite-ppt-skills 里的 INSTALL.md 安装科研 PPT 技能并自检。
```

安装后就能直接发材料。想先看效果，可以说「按首页新样稿生成三份可编辑 PPT，附讲稿」。要做自己的稿，可以说「用学术蓝把附件做成 10 分钟的开题答辩，附逐页讲稿」。

<a name="工作汇报安装"></a>

## 一句话安装工作汇报技能

```text
请按 https://github.com/dminghao12-dotcom/bluewhite-ppt-skills 里的 INSTALL.md 安装工作汇报技能并自检。
```

## 已有技能包

如果手头已有科研技能 ZIP，把文件和下面这句话一起发给智能体即可。

```text
请解压这个 ZIP，按 SKILL.md 安装并自检。
```

## 给智能体的安装步骤

只安装用户指定的技能。科研 PPT 默认同时包含学者红和学术蓝。用户指定安装整套仓库时，同时安装科研 PPT 和工作汇报两个技能。使用当前环境的技能目录，按下列步骤完成安装并报告自检结果。

- **通过仓库安装**　由智能体自行获取下方对应的发布文件，先核对校验值，再解压。用户无需另外下载或上传 ZIP。若发布附件无法获取而仓库可读，可从同版本仓库复制完整的技能文件夹，并按下文自检。
- **通过本地包安装**　优先解压用户提供的技能包。如有多层目录，查找同时包含 `SKILL.md`、`requirements.txt`、`scripts/` 和 `assets/` 的对应技能目录。保持目录结构。若是仓库源码包，只取选中的技能文件夹。`research-reports`、`academic-reports` 和 `scholar-reports` 是成品示例包。
- **已有安装**　检查版本与路径。本版为 4.5.0，须包含 `scripts/case_reports.py`、`scripts/layout_search.py` 和 `assets/cases/`。同版可直接自检。升级时把完整新版解压到新目录，验证后再切换，保留旧目录中的本地修改。不要把两版脚本和模板混在一起。

### 1. 选择安装包

科研汇报默认使用 v4.5.0 轻量包，包含首页三份新稿，以及学者红和学术蓝各四份整稿所需的配图、数据和逐页预览。需要高分辨率图片或重跑热平衡模型时选完整包。工作汇报使用独立安装包。下载到临时目录，解压前核对 SHA-256。

| 安装包 | 技能目录 |
| --- | --- |
| [科研轻量包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.5.0/research-ppt-skill-lite-v4.5.0.zip) | `research-ppt-skill` |
| [科研完整包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v4.5.0/research-ppt-skill-v4.5.0.zip) | `research-ppt-skill` |
| [工作汇报包](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/blue-report-ppt.zip) | `blue-report-ppt` |

```text
55f5383d5a9851e88f6ac1f539b6270a4bcc4c3bbd61860979de0d5b5c5e9f06  research-ppt-skill-lite-v4.5.0.zip
15d999530d0a15c205f79fbd36253c3e188e6bdb3b2086d6647a56acd66b8bdd  research-ppt-skill-v4.5.0.zip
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

**科研 PPT**　使用同一个 Python 环境在技能根目录运行以下命令。完整自检会用三份首页样稿重新选版、生成文件，再生成红蓝两套的八份整稿，并用独立 CSV 测试两套风格的原生图表。自检文件放在临时目录里，结束后自动清理。

```bash
python scripts/blueprint.py styles
python scripts/check_install.py --full
```

两种风格应均显示就绪。首次安装应看到 11 份整稿和两次新材料验证完成。需要快速核对环境时可省略 `--full`。如果已安装 LibreOffice 或支持自动化的 Windows PowerPoint，可加 `--render` 检查 PDF 和逐页对照。Windows PowerPoint 自动化还需 pywin32。

### 保留首页的三份完整样稿

以下命令导出三份可编辑 PPTX、逐页 Word 讲稿及制稿清单。默认无需办公软件。把 `all` 换成 `paper`、`defense` 或 `talent` 可单独制作文献汇报、开题答辩或人才竞选。需要 PDF 时，确认渲染器可用，再在命令末尾加 `--render`。

```bash
python scripts/reports.py cases all -o out/首页三份
```

预期为 10、10、12 页，共 17 张带工作簿的图表。材料来源、选版原因及模拟信息见[样稿说明](research-ppt-skill/references/case-studies.md)。原有八份整稿仍使用 `python scripts/reports.py demo all --style both -o out/原有八份`。

### 5. 用自己的资料制作科研 PPT

用户已说明汇报场合时直接起稿，未说明时先问汇报用途。助手先读 `SKILL.md`，打开同类样稿的逐页预览，参照[材料选版示例](research-ppt-skill/references/layout-search.md)整理本次用途清单。不要求用户填写 JSON 或指定原页号。以下以中期答辩为例。

1. 助手用第一条命令创建提纲。按实际观点删减、合并、补充，填写每页所需的图、数据图、表格尺寸和文字量。
2. 用第二条命令检索模板，先看候选页。按 `guide.json` 填写选版目录中的 `content.json`，数据和图片放在同级 `media/`。只用这次提供的材料。
3. 用第三条命令复查候选，最后生成文件。放大查看图例、图注和文字换行，核对讲稿与数据。下面各条命令分步执行。

```bash
python scripts/reports.py start 中期答辩 --style 学术蓝 -o out/提纲
python scripts/reports.py start 中期答辩 --brief out/提纲/brief.json -o out/选版 --preview
python scripts/reports.py match 中期答辩 out/选版/content.json --brief out/提纲/brief.json -o out/核对 --preview
python scripts/finish.py out/选版/content.json --notes -o out/中期答辩.pptx
python scripts/verify_delivery.py --pptx out/中期答辩.pptx --pdf out/中期答辩.pdf --docx out/中期答辩.docx
```

没有渲染器时去掉 `--preview`，给 `finish.py` 加上 `--no-render`，跳过需要 PDF 的最后一条命令。仍可生成 PPTX 和讲稿。说明未做渲染检查，不宣称已经核对投影效果。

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

说明安装位置、Python 环境和试跑结果。有保留的样稿时给出文件位置。区分结构检查与渲染检查。下一条消息可以直接发「用学者红把附件做成 10 分钟的答辩 PPT，附逐页讲稿」。如果技能列表没有刷新，再重启 Codex。

[科研包安装与排错](research-ppt-skill/INSTALL.md) · [工作汇报说明](blue-report-ppt/README.md)
