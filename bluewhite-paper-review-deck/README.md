# 开源蓝白文献汇报 PPT

把**开放获取论文**做成蓝白学术风的文献汇报（journal club）PPT —— 13.333 × 7.5 in（16:9）。

一个 PPT 可放多篇文献，**每篇完全独立**（不做跨文献对比）：

> 分隔页 → 文献速览（原文首页 + 目的/方法/结果 + 摘要原文英中对照）→ 精读页（原文英文整句 + 中文拆解 + 原文图表裁入）

配套工具：从 PDF 按文字坐标精确裁原文图、生成 Hermes 配图任务书、按编号回填、逐页渲染自检。

> 配图任务书与「蓝白答辩」那套用的是**同一个脚本、同一种格式**（`make_hermes_md.py`），Hermes 两边通用。

---

## 安装

```bash
bash install.sh
```

脚本会检查 node / python3 / LibreOffice / poppler，装好 node 与 python 依赖，最后跑一遍版式自检（生成 `examples/smoke_out.pptx`，7 页，覆盖全部版式）。

离线环境装不上 npm 包时，脚本会自动去找机器上已有的全局 `pptxgenjs` / `jszip`，并告诉你该 `export NODE_PATH=…`。

手动装：

```bash
npm install                       # pptxgenjs, jszip
pip3 install -r requirements.txt  # python-pptx, Pillow
# Debian/Ubuntu: sudo apt install libreoffice poppler-utils
# macOS:         brew install --cask libreoffice && brew install poppler
```

---

## 在不同 agent 里用

**核心是一个文件：`SKILL.md`。** 它自带完整流程和全部代码，任何能读长文本的 agent 拿到它就能干活。

| 环境 | 怎么接 |
|---|---|
| **Claude Code / claude.ai** | 把整个文件夹放进 skills 目录（或上传 zip）。按名字调用，或直接说「用开源蓝白文献汇报那套做」 |
| **Cursor / Cline / Windsurf 等** | 仓库根目录已有 `AGENTS.md`，这类工具会自动读；它会把 agent 指向 `SKILL.md` |
| **其它 LLM agent（含自建）** | 把 `SKILL.md` 全文塞进系统提示或知识库。它是自包含的，不依赖本仓库其它文件 |
| **不用 agent，自己写** | 看 `examples/build.example.js`，照着改 |

> `SKILL.md` 里的代码块和 `bluedeck/` 下的文件内容**完全一致**。能读文件的 agent 直接 `require("./bluedeck/paper")` 就行，不必再把代码抄写一遍。

---

## 快速开始

```bash
cp examples/build.example.js build.js   # 改成你的内容
node build.js                           # 离线环境前面加 NODE_PATH=…
bash bluedeck/render.sh 文献汇报.pptx    # 出 PDF + qa/ 下逐页 PNG，逐页看一遍
```

裁原文图（**先定图位比例，再按比例裁**）：

```bash
python3 bluedeck/paperfig.py pages 论文.pdf                 # 哪几页有图
python3 bluedeck/paperfig.py find  论文.pdf 13 velocity     # 按文字锚点定位面板，比目测准
python3 bluedeck/paperfig.py crop  论文.pdf 13 .437 .278 .600 .436 figs/fig9d.png
```

`crop` 会打印 `ratio=`，把它填进版式的 `{ path, ratio }`。

---

## 目录

```
SKILL.md                  ← 真源：流程规则 + 全部代码（agent 读这个）
AGENTS.md                 ← 给 agent 工具的入口指引
install.sh                ← 装依赖 + 自检
package.json              ← node 依赖
requirements.txt          ← python 依赖
bluedeck/
  bd.js                   ← 引擎：画布、色板、构件、渐变、保存
  paper.js                ← 版式：封面/目录/分隔页/文献速览/精读页/结束页
  paperfig.py             ← 从论文 PDF 精确裁原文图（pages / find / grid / crop / join）
  fill_figs.py            ← 回填原文图：不裁切，必要时白底补边
  fill_images.py          ← 回填生成图：裁成图位比例填满
  make_hermes_md.py       ← 图位清单 → Hermes 任务书（A生图/B裁论文图/C本人提供）
  render.sh               ← 出 PDF + 逐页 PNG（无 LibreOffice 时在 Windows 退回 COM）
  render_wps.py           ← Windows PowerPoint / WPS COM 兜底渲染
examples/
  build.example.js        ← 最小示例
  smoke_test.js           ← 版式自检
tools/
  sync_from_skill.py      ← 改完 SKILL.md 后同步回 bluedeck/
```

---

## 维护约定

**`SKILL.md` 是唯一真源。** 改代码请改 `SKILL.md` 里的代码块，然后：

```bash
python3 tools/sync_from_skill.py
```

把 `bluedeck/` 重新生成一遍。反过来改 `bluedeck/` 不会回写 SKILL.md，会造成「文档一套、文件另一套」。

---

## 注意

**只对开放获取论文直接裁图。** 动手前先查许可：

```bash
grep -i -A6 -E "open access|creative commons|licensed under" paper.txt
```

CC BY / CC BY-SA / CC BY-NC 允许转载改编，注明出处即可；订阅制期刊（© Elsevier / Springer / Wiley 等）不批量提取，改成留好图位比例和图注，交由使用者自行插入。详见 `SKILL.md` 第 2 节。

---

## 许可

MIT，见 `LICENSE`。
