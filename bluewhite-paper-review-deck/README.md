> **新建文献汇报**请使用 [统一科研技能](../research-ppt-skill/SKILL.md) 的 `paper` 场景。下文保留旧 JS 工程用法。

# 开源蓝白文献汇报 PPT

把**开放获取论文**做成蓝白学术风的文献汇报（Journal Club）PPT —— 13.333 × 7.5 in（16:9）。

支持**单篇深读（默认 8–16 页）**与**多篇各自独立**（每篇独立成章，不做跨文献对比）：

> 分隔页 → 文献速览（原文首页 + 目的/方法/结果 + 摘要原文英中对照）→ 多版式精读页（英中对照 / 机理步骤 / 双图对照 / 因果闭环 / 全链路模型 / 批判评述）

配套工具：跨平台 PDF 原文图精确裁切（支持 poppler 与 PyMuPDF 自动兜底）、自动版面体检、配图任务清单、一键回填、逐页渲染自检（Windows 无 LibreOffice 自动退回 PowerPoint / WPS COM）。

---

## 安装

```bash
bash install.sh
```

脚本会检查 node / python / LibreOffice / poppler，装好 node 与 python 依赖，最后跑一遍 14 页全版式自检（生成 `examples/smoke_out.pptx`）。

手动装：

```bash
npm install                       # pptxgenjs, jszip
pip install -r requirements.txt   # python-pptx, Pillow, pymupdf
# 可选预览渲染（macOS / Linux）：
# Debian/Ubuntu: sudo apt install libreoffice poppler-utils
# macOS:         brew install --cask libreoffice && brew install poppler
# Windows 无 LibreOffice：pip install pywin32（自动走 PowerPoint / WPS COM）
```

---

## 快速开始

```bash
cp examples/build.example.js build.js     # 改成你的内容
node build.js                             # 离线环境前面加 NODE_PATH=…
python bluedeck/audit.py 文献汇报.pptx     # 自动体检（标记残留、越界、溢出、占位）
bash bluedeck/render.sh 文献汇报.pptx      # 出 PDF + qa/ 下逐页 PNG，逐页看一遍
```

裁原文图（**先定图位比例，再按比例裁**，Windows 同样可用）：

```bash
python bluedeck/paperfig.py pages 论文.pdf                     # 哪几页有图
python bluedeck/paperfig.py cover 论文.pdf figs/cover.png      # 导出原文首页缩略图
python bluedeck/paperfig.py find  论文.pdf 13 velocity         # 按文字锚点定位面板
python bluedeck/paperfig.py crop  论文.pdf 13 .437 .278 .600 .436 figs/fig9d.png
```

`crop` 会打印 `ratio=`，把它填进版式的 `{ path, ratio }`。

---

## 目录

```
SKILL.md                  ← 精简流程与规则（agent 读这个）
AGENTS.md                 ← 给 agent 工具的入口指引
install.sh                ← 装依赖 + 自检
package.json              ← node 依赖
requirements.txt          ← python 依赖（python-pptx / Pillow / pymupdf）
bluedeck/
  bd.js                   ← 引擎：画布、色板、构件、渐变、保存
  paper.js                ← 12 套内置文献汇报版式
  paperfig.py             ← 跨平台 PDF 精确裁原文图（pages / cover / find / grid / crop / join）
  audit.py                ← 自动体检（越界 / 标记残留 / 溢出估算 / 待补图位统计）
  fill_figs.py            ← 回填原文图：不裁切，必要时白底补边
  fill_images.py          ← 回填 AI 生图：按图位比例填满
  make_hermes_md.py       ← 图位清单 → 配图任务清单（A生图 / B裁论文图 / C本人提供）
  render.sh               ← 出 PDF + 逐页 PNG（无 LibreOffice 时在 Windows 退回 COM）
  render_wps.py           ← Windows PowerPoint / WPS COM 兜底渲染
examples/
  build.example.js        ← 最小写作示例
  smoke_test.js           ← 14 页全版式自检
```

---

## 注意

**只对开放获取论文直接裁图。** CC BY / CC BY-SA / CC BY-NC 允许转载改编，注明出处即可；订阅制期刊（© Elsevier / Springer / Wiley 等）不批量提取，改为留好图位比例和图注交由使用者自行插入。详见 [旧版文献流程](references/legacy-js.md) 第 2 节。

MIT 许可，见 `LICENSE`。
