# 让 Codex 安装 BlueWhite PPT Skills

复制下面两行，一起发给 Codex。安装完成后，直接附上材料和制稿要求即可。

```text
https://github.com/dminghao12-dotcom/bluewhite-ppt-skills
请按根目录的 INSTALL.md 安装科研轻量包和工作汇报包，配好依赖并试跑。
```

只需一种技能时，在提示词中只写对应的包名。[查看学者红样稿](README.md#scholar) · [返回首页](README.md)

## Codex 执行步骤

### 1. 按用户要求下载

从 [v3.3.2 发布页](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/tag/v3.3.2) 下载所选 ZIP 到临时目录。用下面的直链即可，无需克隆整个仓库。科研轻量包已含四种风格和 169 个版式。

| 选择 | 下载 | 解压后的技能目录 |
| --- | --- | --- |
| 科研轻量包 | [3.6 MB](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/research-ppt-skill-lite-v3.3.2.zip) | `research-ppt-skill` |
| 工作汇报包 | [22 MB](https://github.com/dminghao12-dotcom/bluewhite-ppt-skills/releases/download/v3.3.2/blue-report-ppt.zip) | `blue-report-ppt` |

解压前核对 ZIP 文件的 SHA-256。下载不完整时重新下载，校验值仍不符时停止使用该文件。

```text
7dd770af9952eecb67c3f179ce34becca50542033accbd8806f822e9c4dcb651  research-ppt-skill-lite-v3.3.2.zip
c22fa6891cabbb9e2104c6cfff8e165c7a27467663c9ea66bce5c6c4141b16d5  blue-report-ppt.zip
```

### 2. 安装到当前用户的技能目录

先检查当前 Codex 能发现的同名技能及其来源，包括已有的符号链接。能用的安装直接复用并验证，保留用户已有的文件和本地修改。新安装使用 [Codex 用户技能目录](https://developers.openai.com/codex/skills/)，默认在用户主目录下的 `.agents/skills`。用户指定项目内安装时，使用项目根目录的 `.agents/skills`。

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

两组命令中的 `out/` 都代表本次试跑用的输出目录。运行前先在技能目录外创建空目录，将命令中的 `out/` 替换为它的绝对路径。不要覆盖已有文件。

**科研轻量包**　运行四种风格的自检，再生成一页学者红 PPTX 和 Word 讲稿。以下命令里的 `python` 代表上一步的解释器。

```bash
python scripts/check_install.py
python scripts/finish.py assets/room-scholar.json -o out/scholar.pptx --notes --no-render
```

**工作汇报包**　用包里的模拟数据生成 12 页述职示例，检查页数、文件结构和模板文字残留。

```bash
python scripts/tpl.py pick assets/library.pptx out/work.pptx 1,4,6,9,11,12,18,21,25,27,33,2
python scripts/tpl.py compose out/work.pptx assets/library.pptx examples/compose.json
python scripts/tpl.py fill out/work.pptx examples/fill.json
python scripts/tpl.py chart out/work.pptx examples/chart.json
python scripts/tpl.py check out/work.pptx --lib assets/library.pptx
```

若已有 LibreOffice 或可用的 Windows PowerPoint，可另行验证科研预览，运行 `python scripts/check_install.py --render`。缺少渲染器时仍可生成可编辑的 PPTX。

### 5. 告知使用者如何开始

分别说明安装位置、Python 环境和试跑结果，给出示例文件位置。区分结构检查与渲染检查。下一条消息可以直接发「用学者红把附件做成 10 分钟的答辩 PPT，附逐页讲稿」。如果技能列表没有刷新，再重启 Codex。

[科研包安装与排错](research-ppt-skill/INSTALL.md) · [工作汇报说明](blue-report-ppt/README.md)
