---
name: "bluewhite-paper-review-deck"
description: "「开源蓝白文献汇报那套」：把开放获取论文做成蓝白学术风文献汇报 PPT；支持单篇深读与多篇各自独立，内置 12 套默认学术版式（背景对比/英中精读/步骤拆解/双图对照/因果闭环/全链路模型/批判评述等），原文图表裁入、Hermes 配图清单与回填。"
---

# 开源蓝白文献汇报 PPT

把**一篇或多篇开放获取论文**做成 13.333 × 7.5 in（16:9）蓝白学术风 .pptx：深蓝通栏标题 + 白→浅蓝渐变底 + 原文英文句与中文拆解对照 + **原文图表直接裁入**。

同套还有 `bluewhite-defense-deck`（答辩）与 `academic-redblue-deck`（红白开题）。这一套只管**文献汇报 / journal club**，不放个人简介页（那是答辩才要的）。

## 0. 工作流程

1. **准备库**：把下文各文件原样写到工作目录 `bluedeck/`。环境：node + pptxgenjs + jszip（`NODE_PATH` 指向装有它们的 node_modules，用 `node -e "console.log(require.resolve('pptxgenjs'))"` 找），python3 + python-pptx + Pillow，LibreOffice + poppler（`pdftoppm` / `pdftotext` / `pdfinfo`）。
2. **读论文 + 查许可**（第 2 节）。`pdftotext -layout x.pdf x.txt` 取正文；`paperfig.py pages` 列出各页图注。
3. **列页序给用户确认**，并**先做 1 页样张**（通常选「文献速览」页）。确认后再做全稿。
4. **写 build.js** → `NODE_PATH=… node build.js` → `bash bluedeck/render.sh out.pptx` → **逐页看** `qa/p-*.png`。只改有问题的页再重渲。
5. **配图**：先定图位，再按图位比例取图（第 5 节）。
6. **交付**：`.pptx` + 预览 PDF + `生图需求清单.md`。回复里列出页面结构、自己提炼的概括句（请用户核对）、图位数量与回填方法。

## 1. 篇幅组织与默认多版式节奏

### 单篇深读（默认，适合 8–16 页组会汇报）

只给一篇论文（或未指定多篇）时，**默认讲透这一篇**，不要硬塞多篇导致每篇走马观花。

推荐骨架：`cover` → `toc`（按 3–4 个逻辑章节排竖卡）→ `brief`（文献速览）→ **多版式精读页** → `review`（评述与启发）→ `ending`。

**默认多版式轮换原则**：不要把所有精读页都套成同一个 `closeread` 模板！**相邻两页尽量不重复同一版式**，按每页内容性质直接选用 `paper.js` 内置的默认多版式：

| 论证环节 | 默认选用版式 | 视觉结构 |
|---|---|---|
| 科学背景 / 空白 | `bgCompare` | 顶部判断句 + 虚线科学问题框 + 左右「已知 vs 空白」对比 + 底部深蓝通栏 |
| 关键原文拆解 | `closeread` | 2–3 组「原文英文整句 + 中文拆解」+ 原文图表 + 读法提示（可 `figFirst` 左右互换） |
| 机理 / 步骤拆解 | `stepsFig` | 顶部引导条 + 2–4 组编号机理卡片 + 侧边大图（可 `figFirst`） |
| 双实验对照验证 | `dualFig` | 顶部核心结论 + 上方左右双图并排 + 下方 2–3 栏要点卡片 |
| 因果 / 对照闭环 | `ctrlFig` | 左侧 2–3 组深蓝头对照卡 + 右侧定量/轨迹大图 + 底部深蓝总结条 |
| 全链路模型总结 | `modelFlow` | 上方全宽模型大图 + 下方 3–4 步带渐变箭头的横向流程卡片 |
| 评价 / 局限 / 启发 | `review` | 顶部总评 + 三列高卡片（亮点 / 局限 / 启发）+ 底部「一句话带走」引导行 |

### 多篇文献汇报（用户提供多篇论文时）

一个 PPT 可含多篇文献，**每篇完全独立**：不做跨文献对比、不互相引用、不设统一结论页。每篇自成一章，编号 `1.x` / `2.x` / `3.x`。

每篇 = **分隔页（`divider`）→ 文献速览（`brief`，1 页）→ 精读页（1–4 页，按需混用 `closeread` / `stepsFig` / `dualFig` / `modelFlow` 等）**。全稿外壳：`cover` → `toc`（每篇一张竖卡）→ 各篇 → `ending`。

## 2. 开放获取核查 —— 决定能不能裁原文图

**动手裁图前必须先查，并把结论写进分隔页的许可标签。**

```bash
grep -i -A6 -E "open access|creative commons|licensed under" paper.txt | head -20
```

- **CC BY / CC BY-SA / CC BY-NC**（PLOS、Nature Communications、Scientific Reports、eLife、MDPI、Frontiers 等）→ 明确允许转载与改编，**只要注明出处**。直接裁图，每张标来源，分隔页打许可标签。
- **无 CC 声明**（订阅制期刊，© Elsevier / Springer / Wiley / ACS 等）→ **不整页批量提取**。改为：图位按原图比例留好、图注与来源写好，交给用户自行插入；或让 Hermes 生成同义示意图。告诉用户为什么这么处理，别默默跳过。
- 预印本（bioRxiv / arXiv）看具体 licence，多为 CC BY 或 CC BY-NC-ND；ND（禁改编）下只整张引用、不裁切重组。

**来源标注**：每张原文图所在页左下角加一行 9pt 灰字
`图片来源：<一作> et al., <期刊> <年>;<卷>:<页>, Fig. X（CC BY 4.0）`，末页给完整引文。代码见「最小示例」的 `SRC` 段。

## 3. 版式一览

### paper.js —— 文献汇报 12 套内置版式

**基础外壳与经典精读（6 套）**
| 函数 | 用途 | 主要字段 |
|---|---|---|
| `cover(d,o)` | 封面 | `tag, title, info[], img, footer` |
| `toc(d,parts,o)` | 目录，2–4 张竖卡 | `[{title,pages,items[]}]`, `{key}` |
| `divider(d,o)` | 篇分隔页 | `part, tag, title, en, meta[]` |
| `brief(d,o)` | 文献速览 | `no, title, cover, coverCap, blocks[3]{h,t}, quote{en,zh}, points[]` |
| `closeread(d,o)` | 英中对照精读；`figFirst:true` 图在左 | `no, title, lead, pairs[]{en,zh}, fig, figCap, note, figFirst` |
| `ending(d,o)` | 结束页 | `title, sub` |

**默认多样化内容版式（6 套，单篇/多篇精读直接调用）**
| 函数 | 用途 | 主要字段 |
|---|---|---|
| `bgCompare(d,o)` | 背景痛点：判断句 + 虚线问题框 + 左右双栏对比 + 底部通栏 | `no, title, key, question, left{h,items[]}, right{h,items[]}, bottom` |
| `stepsFig(d,o)` | 机理拆解：引导条 + 2–4 步编号卡片 + 侧边大图 + 读图提示 | `no, title, lead, steps[]{h,t}, fig, figCap, note, figFirst` |
| `dualFig(d,o)` | 双图对照：核心句 + 上方双图并排 + 读图提示 + 下方 2–3 栏要点卡 | `no, title, key, figs[2]{fig,cap,wRatio?}, note, cards[]{h,t}` |
| `ctrlFig(d,o)` | 因果闭环：2–3 组深蓝头对照卡 + 侧边定量图 + 读图提示 + 底部通栏 | `no, title, cards[]{h,t}, fig, figCap, note, bottom, figFirst` |
| `modelFlow(d,o)` | 全链路模型：上方全宽大图 + 读图提示 + 下方 3–4 步箭头横向流程 | `no, title, fig, figCap, note, steps[]{no?,h,t}` |
| `review(d,o)` | 批判评述：总评 + 三列高卡片 + 底部「带走结论」引导行 | `no, title, key, cols[3]{h,items[]}, takeaway{label,main?,cols[]}` |

辅助函数：`quote(d,s,x,y,w,h,en,zh)`（原文引文框，**左侧不加竖色条**）、`put(d,s,box,img,o)`（有 `path` 贴真实图，否则留空图位）。

### 仍需定制单页时

12 套内置版式之外，仍可用 `bd.js` 的构件自由拼接，**不要新造一套配色**：
`titleBar / keyLine / dashNote / chevronLine / panel / navyHead / navyBlock / label / badge / sqBullets / leadRow / bottomBand / pic / ph / TF`。网格沿用：左右边距 0.4，内容区 y 1.0–7.1，面板间距 0.28。

## 4. 内容规则

- **不编造**：每句来自原文或对原文的忠实压缩。自己提炼的概括句交付时单独列出请用户核对。原文没写的数字写 `【待补】`。
- **英中对照**：`pairs[].en` 用原文**整句**（Cambria 衬线体），不要改写英文；`zh` 是拆解不是直译——点出这句在论证链里的位置。
- **逻辑按评审/听众视角**：为什么做 → 怎么做 → 发现了什么 → 怎么证明的（含统计）→ 有何意义。
- **学术表述**：用「阐明 / 论证 / 调控 / 构效关系 / 协同」，标题写成判断句或问题句，不写口号。
- **强调标记**（字符串内，库自动着色/排样式）：`[[红色关键词]]`（每块 ≤ 2–3 处）、`{{深蓝}}`、`<<斜体>>`（用于基因名/物种名/英文术语/重点强调短语或读图补充）、`\n` 强制换行。
- **分点符号**：要点列表默认统一使用 `➢` 箭头（不再用小方块）。
- **读图提示**：凡是放了原文数据图或机理图的页面（`closeread` / `stepsFig` / `dualFig` / `ctrlFig` / `modelFlow`），**默认加一句 `note`（读图提示）**，点出横纵轴含义、先看哪一栏或关键对比组，帮听众 3 秒看懂图。
- **字号**：正文要点 **18pt 左右**（用户偏好，再大显挤）；原文英文 15pt；中文拆解 16–17pt；说明不低于 12pt；来源行 9pt。全稿微软雅黑粗体，英文原文 Cambria，公式 Cambria Math。
- **禁用**：左侧竖色条 + 大号高亮数字的 KPI 卡片（像 AI 生成）；原文/引文框左侧的竖色条（用户明确不要）。编号一律用小号深蓝方块 `badge`。
- **流程图、机理图、技术路线图不要自己用形状画**，留图位。模板自带的箭头条、编号条属于版式，可以用。

## 5. 图位与配图（先定图位，再取图）

**顺序不能反**：先把版式里每个图位的尺寸与比例定下来，再按这个比例去裁图或生图。

三类图：

1. **原文图表** —— 自己从 PDF 裁，用 `paperfig.py`：
   ```bash
   python3 bluedeck/paperfig.py pages 论文.pdf                    # 哪页有图
   python3 bluedeck/paperfig.py find  论文.pdf 13 velocity p=     # 按文字锚点定位面板（比目测准）
   python3 bluedeck/paperfig.py grid  论文.pdf 13                 # 实在要目测时出百分比网格图
   python3 bluedeck/paperfig.py crop  论文.pdf 13 .437 .278 .600 .436 figs/fig9d.png
   python3 bluedeck/paperfig.py join  figs/a.png figs/b.png figs/comp.png   # 两张等高并排
   ```
   `crop` 会打印 `ratio=`，把它填进 `{ path, ratio }`。
   **裁切边界靠 `find` 的文字坐标定**，别靠目测——相邻面板的标题/坐标轴极易混入。裁完**逐张放大核对**：有没有混入隔壁面板的文字、坐标轴标签有没有被切掉。竖长的柱状图单张太窄时用 `join` 并两张成一张宽图。
2. **示意图 / 统计教学图** —— 留空图位，`kind: "gpt"`（默认），交 **Hermes** 走 GPT 生成。
3. **用户自带图** —— `kind: "real"`。用户给图时通常**配了对应说明**，一张图配一段，不要张冠李戴、不要挪用。

**手里没有 PDF 时**，别把论文图丢给用户自己找 —— 留 `kind: "paper"` 的图位，把出处写全，Hermes 会去检索并裁：

```js
fig: { d: "电镜下的多囊内体", ar: 1.33, kind: "paper",
       source: { ref: "Wenzel EM et al., Nat Commun 2024;15:1277",
                 doi: "10.1038/s41467-024-45558-8", url: "",
                 fig: "Fig. 3b", crop: "只要 b 面板，保留比例尺与显著性标记" } }
```

**Hermes 清单**：`python3 bluedeck/make_hermes_md.py out_图片占位清单.json 任务.md "汇报标题"` → 生成 A/B/C 三段任务书。
**与蓝白答辩那套是同一个脚本、同一种输出格式**，Hermes 两边通用，不要再另造格式。
prompt 里**可以含少量短文字标签或数字**（坐标轴名、组别名），不必完全禁止文字；但长句、中文段落仍不要交给 GPT。
图位分三类，写在 `kind` 上：`"gpt"`（默认，交 Hermes 生图）、`"paper"`（Hermes 检索论文裁原图，须配 `source`）、`"real"`（本人提供）。自己已经用 `paperfig.py` 裁好的原文图走 `{ path, ratio }` 直接贴，不产生图位。
Hermes 也能**找论文、裁原文图**：要它裁图时，把**论文标题 / DOI + 图号 + 要哪个 panel** 写清楚，别笼统丢给用户。

**回填**：
```bash
python3 bluedeck/fill_figs.py   out.pptx figs/    # 原文图：完整保留，不裁切，必要时白底补边
python3 bluedeck/fill_images.py out.pptx hermes/  # Hermes 回传的图：裁成图位比例填满
```
图片按占位编号命名（`IMG_P4_a.png`）。

## 6. 版面松紧

- **挤**：压缩顶部大标题/断言条的高度，把空间让给内容；再挤就精简文字，不要继续缩字号。
- **空**：放大字号与行距（`lineK` / `lineSpacingMultiple`），或把图位调大。
- 控制台出现「⚠ 版面警告」= 某段已压到最小字号仍可能溢出 → **精简文字**，别无视。

## 7. 渲染自检与已知坑

逐页看 `qa/p-*.png`，重点查：单字断行（「…稳定\n性」）、文字压到图位、标签块换行、元素重叠、原文图里混入的隔壁文字。

- 颜色不带 `#`；文本框统一 `margin:0`。
- `TF()` 在 [min,max] 自动选字号，但对中英混排估算偏乐观——**以渲染图为准**，用 `\n` 手动控制断行。
- 标签块宽约 1 in 时每行只放 4 字，写成 `"高介电相\n连续"`。
- 中英文之间不要手动加空格。
- Cambria Math 的 `√` 会被渲染成下沉的大根号 → 根号那一段 run 用 `f: "Cambria"`。
- 公式下标用 run 的 `subscript: true`；C₀ 这类可直接用 Unicode 下标。
- `save()` 已修补 pptxgenjs 在富文本 run 之间多插 `<a:pPr>` 的问题。
- LibreOffice 预览用 Noto Sans CJK 代替雅黑，宽度接近，可据此判断溢出。
- `closeread` 的 `pairs` 超过 3 组会很挤 → 拆成两页。

## 附：代码

把下面各文件原样写到 `bluedeck/`。

### `bluedeck/bd.js`

```js
// bd.js — 蓝白学术模板库（pptxgenjs）
// 画布 13.333 × 7.5 in（LAYOUT_WIDE），坐标单位英寸，原点左上。
// 视觉：深蓝通栏标题 + 白→浅蓝渐变底 + 关键句 + 虚线说明框
// + 白色面板 + 灰蓝标签块 + 深蓝渐变色块 + 红色关键词。
const pptxgen = require("pptxgenjs");
const fs = require("fs");

const F = "Microsoft YaHei";
const W = 13.333, H = 7.5;

// ── 色板 ────────────────────────────────────────
const C = {
  NAVY: "0046A5",      // 标题条、深蓝色块主色
  NAVY_LT: "2D72D2",   // 深蓝色块渐变亮端
  NAVY_DK: "093D90",   // 底部通栏
  BAR_LINE: "93BBFF",  // 标题条下浅蓝细线
  BAR_SHADOW: "2B4A6F",
  BLUE: "1A56B0",      // 面板内蓝色小标题、虚线框文字
  BLUE_TXT: "1F4E9A",
  DASH: "3D6FC2",      // 虚线框线
  RED: "C8161D",       // 关键词红
  RED_DK: "A31621",
  INK: "111111",       // 关键句黑
  BODY: "1F2A3C",      // 正文深灰
  BODY2: "3A4658",
  PANEL_LINE: "CFDAEA",
  LABEL_LINE: "C3CEDD",
  LABEL_A: "F5F7FB", LABEL_B: "E1E7F0", // 灰蓝标签块渐变
  BG_A: "FFFFFF", BG_B: "DCE8FC",       // 页面底色渐变
  PH_FILL: "EEF3FB", PH_LINE: "8FA8CC", PH_TXT: "5C6F8C",
};

// ── 富文本：[[红色]]  {{深蓝}}  <<斜体>>  其余为基础色 ──────────────────
function rich(str, base = {}) {
  if (Array.isArray(str)) return str;
  const out = []; const re = /\[\[(.+?)\]\]|\{\{(.+?)\}\}|<<(.+?)>>/g; let i = 0, m;
  const push = (t, o) => { if (t) out.push({ text: t, options: Object.assign({}, base, o) }); };
  while ((m = re.exec(str))) {
    push(str.slice(i, m.index), {});
    if (m[1]) push(m[1], { color: C.RED });
    else if (m[2]) push(m[2], { color: C.NAVY });
    else push(m[3], { italic: true });
    i = re.lastIndex;
  }
  push(str.slice(i), {});
  // 换行：拆成 breakLine
  const res = [];
  out.forEach(r => {
    const parts = r.text.split("\n");
    parts.forEach((p, k) => res.push({ text: p, options: Object.assign({}, r.options, k < parts.length - 1 ? { breakLine: true } : {}) }));
  });
  return res;
}
const plain = s => (Array.isArray(s) ? s.map(r => r.text).join("") : String(s)).replace(/\[\[|\]\]|\{\{|\}\}|<<|>>/g, "");

// ── 文本宽度估算（雅黑粗体）+ 自动字号 ─────────────────────────────
function emWidth(str) {
  let w = 0;
  for (const ch of plain(str)) {
    const c = ch.codePointAt(0);
    if (c > 0x2e80 || (c >= 0x2010 && c <= 0x206f) || c === 0xb7 || (c >= 0x2190 && c <= 0x21ff)) w += 1.0;
    else if (/[A-Z0-9]/.test(ch)) w += 0.64;
    else if (/[a-z]/.test(ch)) w += 0.56;
    else if (ch === " ") w += 0.36;
    else w += 0.45;
  }
  return w;
}
function linesNeeded(str, pt, wIn) {
  const per = (wIn * 72) / pt;
  return plain(str).split("\n").reduce((n, seg) => n + Math.max(1, Math.ceil((emWidth(seg) * 1.1) / per - 0.02)), 0);
}
const WARN = [];
function fitSize(str, wIn, hIn, max, min = 12, lineK = 1.25) {
  for (let s = max; s >= min; s -= 0.5) if ((linesNeeded(str, s, wIn) * s * lineK) / 72 <= hIn) return s;
  WARN.push(`可能溢出（已到 ${min}pt）：「${plain(str).slice(0, 26)}…」`);
  return min;
}

// ── 渐变：形状先画成纯色，save() 时按名字替换成 gradFill ───────────────────
// spec = { ang: 角度(0=左→右, 90=上→下), stops: [[pos%, "RRGGBB", alpha%?], ...] }
function gradXml(spec) {
  const gs = spec.stops.map(([p, c, a]) => `<a:gs pos="${Math.round(p * 1000)}"><a:srgbClr val="${c}">${a !== undefined ? `<a:alpha val="${Math.round(a * 1000)}"/>` : ""}</a:srgbClr></a:gs>`).join("");
  return `<a:gradFill rotWithShape="1"><a:gsLst>${gs}</a:gsLst><a:lin ang="${Math.round(spec.ang * 60000)}" scaled="0"/></a:gradFill>`;
}
const G = {
  bg: { ang: 90, stops: [[0, C.BG_A], [45, "F3F7FE"], [100, C.BG_B]] },
  navy: { ang: 45, stops: [[0, C.NAVY_LT], [100, C.NAVY]] },
  label: { ang: 90, stops: [[0, C.LABEL_A], [100, C.LABEL_B]] },
  panel: { ang: 90, stops: [[0, "FFFFFF"], [100, "F6F9FE"]] },
  dash: { ang: 90, stops: [[0, "FFFFFF"], [100, "F2F6FD"]] },
  glow: { ang: 0, stops: [[0, "FFFFFF", 0], [20, "FFFFFF", 85], [80, "FFFFFF", 85], [100, "FFFFFF", 0]] },
  arrow: { ang: 0, stops: [[0, "BFD5F5"], [100, C.NAVY_LT]] },
};

class Deck {
  constructor(o = {}) {
    this.pres = new pptxgen();
    this.pres.layout = "LAYOUT_WIDE";
    this.pres.theme = { headFontFace: F, bodyFontFace: F };
    this.PH = []; this.all = []; this.n = 0; this.S = this.pres.shapes; this.grads = {}; this.gi = 0;
    this.logo = o.logo || null;      // 学校 LOGO 图片路径（白色/透明底 PNG 最佳）；为空则放占位框
    this.showPageNo = o.pageNo !== false;
  }
  slide() {
    this.n += 1;
    const s = this.pres.addSlide(); s._no = this.n; this.all.push(s);
    s.background = { color: "FFFFFF" };
    // 整页渐变底：用一个全屏矩形（可在 PPT 里直接改）
    this.rect(s, 0, 0, W, H, "FFFFFF", null, G.bg);
    return s;
  }
  _g(spec) { const name = `bdg_${++this.gi}`; this.grads[name] = spec; return name; }

  // ── 基础形状 ─────────────────────────────────────────
  rect(s, x, y, w, h, fill, line, grad, extra = {}) {
    const o = Object.assign({ x, y, w, h, fill: fill ? { color: fill } : { type: "none" }, line: line || { type: "none" } }, extra);
    if (grad) { o.objectName = this._g(grad); if (!fill) o.fill = { color: "FFFFFF" }; }
    s.addShape(this.S.RECTANGLE, o);
  }
  rrect(s, x, y, w, h, fill, line, r = 0.06, grad, shadow) {
    const o = { x, y, w, h, rectRadius: r, fill: fill ? { color: fill } : { type: "none" }, line: line || { type: "none" } };
    if (grad) { o.objectName = this._g(grad); if (!fill) o.fill = { color: "FFFFFF" }; }
    if (shadow) o.shadow = { type: "outer", color: "1F3A66", blur: 6, offset: 1.5, angle: 90, opacity: 0.12 };
    s.addShape(this.S.ROUNDED_RECTANGLE, o);
  }
  line(s, x, y, w, h, color, width) { s.addShape(this.S.LINE, { x, y, w, h, line: { color, width } }); }

  T(s, text, o = {}) {
    const base = { fontFace: F, bold: o.bold !== false, color: o.color || C.BODY, fontSize: o.fontSize || 18 };
    const runs = typeof text === "string" ? rich(text, base) : text;
    const opt = Object.assign({ fontFace: F, bold: true, color: C.BODY, margin: 0, valign: "middle", isTextBox: true, fit: "none" }, o);
    s.addText(runs, opt);
  }
  // 在 [min,max] 中自动取能放下的最大字号
  TF(s, text, o) {
    const size = fitSize(text, o.w, o.h, o.max || 18, o.min || 12, o.lineK || 1.25);
    const oo = Object.assign({}, o, { fontSize: size }); delete oo.max; delete oo.min; delete oo.lineK;
    this.T(s, text, oo); return size;
  }

  // ── 模板构件 ─────────────────────────────────────────
  // 深蓝通栏标题：“1.1  标题”，右侧 LOGO
  titleBar(s, no, title) {
    this.rect(s, 0, 0, W, 0.74, C.NAVY);
    this.rect(s, 0, 0.74, W, 0.045, C.BAR_LINE);
    this.rect(s, 0, 0.785, W, 0.018, C.BAR_SHADOW);
    const runs = [
      { text: no ? no + " " : "", options: { fontFace: "Arial", bold: true, fontSize: 28, color: "FFFFFF" } },
      { text: title, options: { fontFace: F, bold: true, fontSize: 28, color: "FFFFFF" } },
    ];
    this.T(s, runs, { x: 0.45, y: 0, w: 10.2, h: 0.74, charSpacing: 1 });
    if (this.logo) s.addImage({ path: this.logo, x: 10.9, y: 0.1, w: 2.1, h: 0.54, sizing: { type: "contain", w: 2.1, h: 0.54 } });
    else {
      this.rect(s, 11.05, 0.13, 1.95, 0.48, null, { color: "FFFFFF", width: 1, dashType: "dash" });
      this.T(s, "学校 LOGO", { x: 11.05, y: 0.13, w: 1.95, h: 0.48, fontSize: 12, color: "FFFFFF", align: "center", objectName: "LOGO" });
    }
    if (this.showPageNo) this.T(s, String(s._no), { x: 12.55, y: 7.18, w: 0.6, h: 0.26, fontSize: 11, color: "7D8CA3", align: "right", bold: false });
  }
  // 关键句：居中黑体大字 + 红色关键词，背后一条柔光带
  keyLine(s, text, o = {}) {
    const y = o.y ?? 0.98, h = o.h ?? 0.56;
    this.rect(s, 1.0, y + 0.04, W - 2.0, h - 0.08, "FFFFFF", null, G.glow);
    this.TF(s, text, { x: 0.6, y, w: W - 1.2, h, max: o.size || 24, min: 18, color: C.INK, align: "center" });
  }
  // 虚线说明框：蓝字居中
  dashNote(s, text, o = {}) {
    const x = o.x ?? 0.75, y = o.y ?? 1.64, w = o.w ?? W - 1.5, h = o.h ?? 0.56;
    this.rect(s, x, y, w, h, "FFFFFF", { color: C.DASH, width: 1.1, dashType: "sysDash" }, G.dash);
    this.TF(s, text, { x: x + 0.25, y, w: w - 0.5, h, max: o.size || 20, min: 15, color: C.BLUE, align: "center" });
  }
  // 白色面板（细边 + 轻阴影 + 极浅渐变）
  panel(s, x, y, w, h) { this.rrect(s, x, y, w, h, "FFFFFF", { color: C.PANEL_LINE, width: 0.9 }, 0.04, G.panel, true); }
  // 面板内蓝色小标题
  head(s, text, x, y, w, o = {}) { this.T(s, text, { x, y, w, h: o.h || 0.42, fontSize: o.size || 20, color: o.color || C.BLUE, align: o.align || "left" }); }
  // 灰蓝标签块
  label(s, text, x, y, w, h, o = {}) {
    this.rect(s, x, y, w, h, null, { color: C.LABEL_LINE, width: 0.8 }, G.label);
    this.TF(s, text, { x: x + 0.1, y, w: w - 0.2, h, max: o.size || 18, min: 13, color: o.color || C.INK, align: "center" });
  }
  // 深蓝渐变色块（白字）
  navyBlock(s, text, x, y, w, h, o = {}) {
    this.rect(s, x, y, w, h, C.NAVY, null, G.navy);
    this.TF(s, text, { x: x + 0.12, y, w: w - 0.24, h, max: o.size || 22, min: 15, color: "FFFFFF", align: "center", lineK: 1.4 });
  }
  // 渐变箭头
  arrow(s, x, y, w = 0.45, h = 0.5) { s.addShape(this.S.RIGHT_ARROW, { x, y, w, h, fill: { color: C.NAVY_LT }, line: { type: "none" }, objectName: this._g(G.arrow) }); }
  // 深蓝底部通栏（白字 ➢ 要点）
  bottomBand(s, items, o = {}) {
    const y = o.y ?? 6.55, h = o.h ?? 0.75;
    this.rect(s, 0.45, y, W - 0.9, h, C.NAVY_DK);
    const lines = items.map((t, i) => ({ text: "➢  " + t, options: { breakLine: i < items.length - 1 } }));
    this.T(s, lines.map(r => ({ text: r.text, options: Object.assign({ fontFace: F, bold: true, fontSize: o.size || 16, color: "FFFFFF" }, r.options) })),
      { x: 0.75, y, w: W - 1.5, h, lineSpacingMultiple: 1.15 });
  }
  // » 标语条（白条 + 蓝色双箭头 + 黑体句子）
  chevronLine(s, text, o = {}) {
    const x = o.x ?? 0.75, y = o.y ?? 1.0, w = o.w ?? W - 1.5, h = o.h ?? 0.58;
    this.rect(s, x, y, w, h, "FFFFFF", { color: C.PANEL_LINE, width: 0.9 });
    this.T(s, "»", { x: x + 0.15, y: y - 0.04, w: 0.4, h, fontSize: 30, color: C.NAVY, fontFace: "Arial" });
    this.TF(s, text, { x: x + 0.6, y, w: w - 0.8, h, max: o.size || 22, min: 16, color: C.INK });
  }
  // 面板顶部深蓝渐变标题条
  navyHead(s, text, x, y, w, h = 0.55, o = {}) {
    this.rect(s, x, y, w, h, C.NAVY, null, G.navy);
    this.TF(s, text, { x: x + 0.15, y, w: w - 0.3, h, max: o.size || 19, min: 14, color: "FFFFFF", align: o.align || "center" });
  }
  // 小号编号徽标（深蓝渐变方块 + 白色数字）
  badge(s, text, x, y, d = 0.42, size = 14) {
    this.rect(s, x, y, d, d, C.NAVY, null, G.navy);
    this.T(s, text, { x, y, w: d, h: d, fontSize: size, color: "FFFFFF", align: "center", fontFace: "Arial" });
  }
  // ➢ 箭头要点列表
  sqBullets(s, items, x, y, w, o = {}) {
    const size = o.size || 15, pitch = o.pitch || 0.5, hh = o.h || pitch - 0.04;
    items.forEach((t, i) => {
      const yy = y + i * pitch;
      this.T(s, "➢", { x, y: yy, w: 0.24, h: Math.min(hh, size / 72 * 1.4), fontSize: size, color: o.bulletColor || C.BODY, valign: "top", bold: false });
      this.TF(s, t, { x: x + 0.26, y: yy, w: w - 0.26, h: hh, max: size, min: o.min || 12, color: o.color || C.BODY, valign: o.valign || "top", lineK: 1.3 });
    });
  }
  // 底部引导行：深蓝块 + 箭头 + 白面板（主句，可选两三栏“红色标签：说明”）
  leadRow(s, label, main, cols, o = {}) {
    const y = o.y ?? 5.58, h = o.h ?? 1.52, px = 3.62, pw = W - 0.75 - px;
    this.navyBlock(s, label, 0.75, y, 2.15, h, { size: o.labelSize || 22 });
    this.arrow(s, 3.02, y + h / 2 - 0.27, 0.48, 0.54);
    this.panel(s, px, y, pw, h);
    if (!cols || !cols.length) {
      this.TF(s, main, { x: px + 0.3, y: y + 0.08, w: pw - 0.6, h: h - 0.16, max: o.size || 21, min: 15, color: C.INK, align: "center", lineK: 1.4 });
      return;
    }
    let cy = y + 0.1;
    if (main) {
      this.TF(s, main, { x: px + 0.2, y: y + 0.1, w: pw - 0.4, h: 0.58, max: o.size || 21, min: 15, color: C.INK, align: "center" });
      this.line(s, px + 0.45, y + 0.74, pw - 0.9, 0, "DCE4F0", 0.75);
      cy = y + 0.8;
    }
    const n = cols.length, cw = (pw - 0.3) / n, ch = y + h - 0.08 - cy;
    cols.forEach(([k, v], i) => {
      const cx = px + 0.15 + i * cw;
      if (i) this.line(s, cx, cy + 0.08, 0, ch - 0.16, "C3CEDD", 1);
      if (main) { // 单行：红色标签：说明
        const runs = rich(`[[${k}：]]${v}`, { fontFace: F, bold: true, fontSize: fitSize(k + "：" + v, cw - 0.3, ch, 16, 12), color: C.BODY });
        this.T(s, runs, { x: cx + 0.15, y: cy, w: cw - 0.3, h: ch, align: "center" });
      } else {   // 两行：红色小标题 + 说明
        this.T(s, k, { x: cx + 0.1, y: cy + 0.05, w: cw - 0.2, h: 0.42, fontSize: 18, color: C.RED_DK, align: "center" });
        this.TF(s, v, { x: cx + 0.15, y: cy + 0.5, w: cw - 0.3, h: ch - 0.55, max: 15, min: 12, color: C.BODY, align: "center", valign: "top", lineK: 1.35 });
      }
    });
  }

  // ── 放一张真实图片：在 box 内按原比例居中（contain），可加细边框 ────────────────
  // ratio = 宽/高
  pic(s, box, path, o = {}) {
    const r = o.ratio || 16 / 9;
    let w = box.w, h = w / r;
    if (h > box.h) { h = box.h; w = h * r; }
    const x = box.x + (box.w - w) / 2, y = box.y + (box.h - h) / 2;
    if (o.frame !== false) this.rect(s, x - 0.03, y - 0.03, w + 0.06, h + 0.06, "FFFFFF", { color: C.PANEL_LINE, width: 0.75 });
    s.addImage({ path, x, y, w, h });
    return { x, y, w, h };
  }

  // ── 空图位：默认 16:9，传 ar 则按该比例（先定图位，再按比例取图）──────────
  ph(s, box, tier, desc, prompt, ar, meta) {
    const R = ar || 16 / 9;
    let w = box.w, h = w / R;
    if (h > box.h) { h = box.h; w = h * R; }
    const x = box.x + (box.w - w) / 2, y = box.y + (box.h - h) / 2;
    const id = `IMG_P${s._no}_${String.fromCharCode(97 + this.PH.filter(p => p.page === s._no).length)}`;
    const tierName = { L: "大图", M: "中图", S: "小图" }[tier];
    const baseW = { L: 1920, M: 1600, S: 1280 }[tier];
    const px = ar ? [baseW, Math.round(baseW / R)] : { L: [1920, 1080], M: [1600, 900], S: [1280, 720] }[tier];
    s.addText([
      { text: `${id} · ${tierName} ${ar ? R.toFixed(2) + ":1" : "16:9"}${meta && meta.kind && meta.kind !== "gpt" ? " · " + { paper: "原文图", real: "本人提供" }[meta.kind] : ""}`, options: { bold: true, color: C.PH_TXT, fontSize: tier === "S" ? 9 : 10.5, fontFace: F, breakLine: true } },
      { text: desc, options: { bold: false, color: "7488A6", fontSize: tier === "S" ? 8.5 : 10, fontFace: F } },
    ], { x, y, w, h, shape: this.S.RECTANGLE, fill: { color: C.PH_FILL }, line: { color: C.PH_LINE, width: 1, dashType: "dash" },
      align: "center", valign: "middle", margin: 5, objectName: id, fit: "none" });
    const kind = (meta && meta.kind) || "gpt";   // gpt=生图 | paper=Hermes 检索论文裁原图 | real=本人提供
    const e = { id, page: s._no, kind, tier, tierName, aspect: ar ? R.toFixed(3) : "16:9", px,
      x: +x.toFixed(3), y: +y.toFixed(3), w: +w.toFixed(3), h: +h.toFixed(3), desc,
      prompt: prompt || `${desc}。科研论文插图风格，16:9 横版，白色或极浅蓝背景，主色深蓝 #0046A5、点缀红 #C8161D，干净的矢量/写实 3D 渲染，构图留白。` };
    if (meta && meta.source) e.source = meta.source;   // {ref, doi, url, fig, crop}
    this.PH.push(e);
    return { x, y, w, h };
  }

  // ── 保存：修补富文本多余 <a:pPr>；把标记过的形状替换为渐变填充 ───────────────
  async save(out) {
    const JSZip = require("jszip");
    const zip = await JSZip.loadAsync(await this.pres.write({ outputType: "nodebuffer" }));
    const pat = /(<\/a:r>)<a:pPr\b[^>]*?(?:\/>|>.*?<\/a:pPr>)/g;
    for (const name of Object.keys(zip.files).filter(n => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
      let x = await zip.file(name).async("string"), y;
      while ((y = x.replace(pat, "$1")) !== x) x = y;
      x = x.replace(/<p:sp>([\s\S]*?)<\/p:sp>/g, (blk, inner) => {
        const m = inner.match(/name="(bdg_\d+)"/);
        if (!m || !this.grads[m[1]]) return blk;
        const g = gradXml(this.grads[m[1]]);
        return "<p:sp>" + inner.replace(/(<p:spPr>[\s\S]*?)<a:solidFill>[\s\S]*?<\/a:solidFill>/, `$1${g}`) + "</p:sp>";
      });
      zip.file(name, x);
    }
    fs.writeFileSync(out, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
    fs.writeFileSync(out.replace(/\.pptx$/, "_图片占位清单.json"), JSON.stringify(this.PH, null, 2));
    if (WARN.length) console.warn("⚠ 版面警告：\n  " + WARN.join("\n  "));
    console.log(`✓ ${out}  共 ${this.n} 页，图位 ${this.PH.length} 个`);
  }
}

module.exports = { Deck, C, G, F, W, H, rich, plain, fitSize, linesNeeded, WARN };
```

### `bluedeck/paper.js`

```js
// paper.js — 文献汇报专用版式：封面 / 目录 / 分隔页 / 文献速览 / 精读页 / 结束页
// 约定：一个 PPT 可含多篇文献，每篇为独立一部分，篇与篇之间不做对比、不互相引用。
// 图片字段两种写法：{ path, ratio } 直接贴真实图（论文原图/首页截图）；{ d, p, ar } 留空图位交 Hermes 生图。
const { C, G, F, W, rich, fitSize } = require("./bd");
C.LB = C.LB || "E6EEF8"; C.LB_LINE = C.LB_LINE || "C9D7EA";   // 引文框浅蓝底与细边
const EN = "Cambria";                   // 原文英文用衬线体，与中文拆解区分

const LX = 0.4, RW = W - 0.8;           // 内容区左边距与宽度（12.53）
const put = (d, s, box, img, o = {}) => img && img.path
  ? d.pic(s, box, img.path, { ratio: img.ratio || 16 / 9, frame: o.frame })
  : d.ph(s, box, o.tier || "M", img ? img.d : "待补图", img ? img.p : undefined, img ? img.ar : undefined,
         img ? { kind: img.kind, source: img.source } : undefined);

// 原文引文框：浅蓝底 + 细边，左侧不加竖色条（用户明确不要）
function quote(d, s, x, y, w, h, en, zh, o = {}) {
  d.rect(s, x, y, w, h, C.LB, { color: C.LB_LINE, width: 0.8 });
  const enH = zh ? h * 0.52 : h;
  d.TF(s, en, { x: x + 0.22, y: y + 0.04, w: w - 0.44, h: enH - 0.04,
    max: o.enSize || 15, min: 11, color: C.INK, fontFace: EN, lineK: 1.3 });
  if (zh) {
    d.line(s, x + 0.22, y + enH, w - 0.44, 0, C.LB_LINE, 0.8);
    d.TF(s, zh, { x: x + 0.22, y: y + enH + 0.03, w: w - 0.44, h: h - enH - 0.07,
      max: o.zhSize || 16, min: 12, color: C.BLUE, lineK: 1.3 });
  }
}

// ═══════════ 分隔页：PART 0n + 中文短标题 + 英文原题 + 出处 ═══════════
// o: {part, title, en, meta[], tag}
function divider(d, o) {
  const s = d.slide();
  d.rect(s, 0, 2.18, W, 2.72, C.NAVY, null, G.navy);
  d.rect(s, 0, 4.90, W, 0.05, C.BAR_LINE);
  d.T(s, `PART ${String(o.part).padStart(2, "0")}`,
    { x: 1.0, y: 2.42, w: 4.0, h: 0.5, fontSize: 17, color: "BFD5F5", fontFace: "Arial", charSpacing: 4 });
  d.TF(s, o.title, { x: 1.0, y: 2.95, w: W - 2.0, h: 0.95, max: 32, min: 22, color: "FFFFFF", lineK: 1.25 });
  if (o.en) d.TF(s, o.en, { x: 1.0, y: 3.98, w: W - 2.0, h: 0.72, max: 15, min: 11,
    color: "DCE8FC", fontFace: EN, bold: false, lineK: 1.3 });
  (o.meta || []).forEach((t, i) => d.T(s, t, { x: 1.0, y: 5.25 + i * 0.42, w: W - 2.0, h: 0.38,
    fontSize: 15, color: C.BODY }));
  if (o.tag) { d.rect(s, 1.0, 1.42, 2.6, 0.52, null, { color: C.LB_LINE, width: 0.9 }, G.label);
    d.TF(s, o.tag, { x: 1.0, y: 1.42, w: 2.6, h: 0.52, max: 17, min: 12, color: C.NAVY, align: "center" }); }
  return s;
}

// ═══════════ 文献速览：首页截图 + 目的/方法/结果 + 摘要原文 + 精读要点 ═══════════
// o: {no, title, cover, coverCap, blocks[3]{h,t}, quote{en,zh}, points[]}
function brief(d, o) {
  const s = d.slide(); d.titleBar(s, o.no, o.title);
  const top = 1.0, coverW = 2.84, coverH = 4.02;      // 首页截图按 A4 竖版 ≈ 0.707
  d.panel(s, LX, top, coverW + 0.2, coverH + 0.2);
  put(d, s, { x: LX + 0.1, y: top + 0.1, w: coverW, h: coverH },
      o.cover || { d: "原文首页截图", ar: 0.707 }, { tier: "M", frame: false });
  d.TF(s, o.coverCap || "原文首页", { x: LX, y: top + coverH + 0.3, w: coverW + 0.2, h: 0.3,
    max: 12, min: 10, color: "8593A8", align: "center", bold: false });
  // 右侧三块：目的 / 方法 / 结果
  const bx = LX + coverW + 0.45, bw = W - 0.4 - bx, bh = (coverH + 0.2 - 0.24) / 3;
  o.blocks.slice(0, 3).forEach((b, i) => {
    const y = top + i * (bh + 0.12);
    d.rect(s, bx, y, 1.52, bh, C.NAVY, null, G.navy);
    d.TF(s, b.h, { x: bx + 0.06, y, w: 1.4, h: bh, max: 19, min: 14, color: "FFFFFF", align: "center", lineK: 1.3 });
    d.rect(s, bx + 1.52, y, bw - 1.52, bh, "FFFFFF", { color: C.PANEL_LINE, width: 0.9 });
    d.TF(s, b.t, { x: bx + 1.72, y: y + 0.05, w: bw - 1.92, h: bh - 0.1, max: 18, min: 13,
      color: C.BODY, lineK: 1.38, valign: "middle" });
  });
  // 摘要原文
  const qy = top + coverH + 0.72;
  d.T(s, "摘要原文", { x: bx, y: qy - 0.33, w: 2.0, h: 0.3, fontSize: 14, color: C.NAVY });
  quote(d, s, bx, qy, bw, 0.92, o.quote.en, o.quote.zh);
  // 精读要点
  const py = qy + 1.06, n = (o.points || []).length;
  if (n) {
    d.T(s, "精读要点", { x: LX, y: py, w: 1.3, h: 0.42, fontSize: 14, color: C.NAVY });
    const pw = (W - 0.4 - (LX + 1.35) - (n - 1) * 0.12) / n;
    o.points.forEach((t, i) => d.label(s, t, LX + 1.35 + i * (pw + 0.12), py, pw, 0.42, { size: 15 }));
  }
  return s;
}

// ═══════════ 精读页：原文英文句 + 中文拆解 ｜ 原文图表（figFirst 则图在左）═══════════
// o: {no, title, lead, pairs[{en,zh}], fig, figCap, note, figFirst}
function closeread(d, o) {
  const s = d.slide(); d.titleBar(s, o.no, o.title);
  let top = 1.0;
  if (o.lead) { d.chevronLine(s, o.lead, { x: LX, y: 0.95, w: RW, h: 0.6 }); top = 1.72; }
  const lw = o.figFirst ? 5.6 : 6.95;          // 句对栏宽
  const RWd = RW - lw - 0.28;                  // 图栏宽
  const lx = o.figFirst ? LX + RWd + 0.28 : LX;
  const rx = o.figFirst ? LX : LX + lw + 0.28;
  // 句对
  const n = o.pairs.length, gap = 0.18, ph = (7.08 - top - (n - 1) * gap) / n;
  o.pairs.forEach((p, i) => {
    const y = top + i * (ph + gap);
    d.badge(s, String(i + 1).padStart(2, "0"), lx, y + 0.04, 0.4, 13);
    quote(d, s, lx + 0.5, y, lw - 0.5, ph, p.en, p.zh, { enSize: 15, zhSize: 17 });
  });
  // 原文图表
  const figH = o.note ? (6.22 - top) : (7.08 - top);
  d.panel(s, rx, top, RWd, figH);
  put(d, s, { x: rx + 0.12, y: top + 0.12, w: RWd - 0.24, h: figH - 0.5 }, o.fig, { tier: "L", frame: false });
  d.TF(s, o.figCap || "", { x: rx + 0.1, y: top + figH - 0.38, w: RWd - 0.2, h: 0.3,
    max: 13, min: 10, color: C.BLUE, align: "center" });
  if (o.note) {
    const ny = top + figH + 0.2;
    d.rect(s, rx, ny, RWd, 7.08 - ny, null, { color: C.LABEL_LINE, width: 0.8 }, G.label);
    d.TF(s, o.note, { x: rx + 0.2, y: ny + 0.05, w: RWd - 0.4, h: 7.08 - ny - 0.1,
      max: 16, min: 12, color: C.INK, lineK: 1.38, valign: "middle" });
  }
  return s;
}

// 标题两行平衡：在“的/及/与”处断开
function balance(t) {
  if (t.includes("\n") || t.length < 12) return t;
  const mid = t.length / 2; let best = -1, bd = 1e9;
  [...t].forEach((ch, i) => { if ("的及与和：".includes(ch)) { const k = ch === "的" || ch === "：" ? i + 1 : i; if (Math.abs(k - mid) < bd) { bd = Math.abs(k - mid); best = k; } } });
  if (best < 0) best = Math.round(mid);
  return t.slice(0, best) + "\n" + t.slice(best);
}

// ── 封面 ────────────────────────────────────────────────
// o: {tag, title, info[], img, footer}
function cover(d, o) {
  const s = d.slide();
  d.rect(s, 0, 0, W, 0.55, C.NAVY); d.rect(s, 0, 0.55, W, 0.04, C.BAR_LINE);
  if (d.logo) s.addImage({ path: d.logo, x: 0.6, y: 0.06, w: 2.0, h: 0.43, sizing: { type: "contain", w: 2.0, h: 0.43 } });
  else { d.rect(s, 0.6, 0.08, 1.9, 0.4, null, { color: "FFFFFF", width: 1, dashType: "dash" }); d.T(s, "学校 LOGO", { x: 0.6, y: 0.08, w: 1.9, h: 0.4, fontSize: 11, color: "FFFFFF", align: "center" }); }
  d.navyBlock(s, o.tag || "文献汇报", 0.85, 1.55, 3.3, 0.52, { size: 18 });
  d.TF(s, balance(o.title), { x: 0.85, y: 2.25, w: 6.6, h: 1.75, max: 40, min: 28, color: C.NAVY, lineK: 1.3, valign: "middle" });
  d.rect(s, 0.85, 4.15, 1.1, 0.07, C.RED); d.rect(s, 1.95, 4.17, 5.4, 0.025, C.BAR_LINE);
  (o.info || []).forEach((t, i) => d.T(s, t, { x: 0.85, y: 4.45 + i * 0.46, w: 6.4, h: 0.4, fontSize: 17, color: C.BODY }));
  d.panel(s, 7.7, 2.2, 5.0, 2.95);
  put(d, s, { x: 7.85, y: 2.35, w: 4.7, h: 2.65 }, o.img, { tier: "L", frame: false });
  d.rect(s, 0, 6.85, W, 0.65, C.NAVY_DK);
  d.T(s, o.footer || "【学校名称】 · 【学院名称】", { x: 0, y: 6.85, w: W, h: 0.65, fontSize: 15, color: "FFFFFF", align: "center", charSpacing: 2 });
  return s;
}

// ── 目录：3–4 张竖卡（编号块 + 篇名 + 页码 + 小节列表）────────────────
// parts: [{title, pages, items[]}], o: {key}
function toc(d, parts, o = {}) {
  const s = d.slide(); d.titleBar(s, "", "目录  CONTENTS");
  if (o.key) d.keyLine(s, o.key);
  const n = parts.length, gap = 0.22, w = (RW - (n - 1) * gap) / n, y = 1.66, h = 5.44;
  parts.forEach((p, i) => {
    const x = LX + i * (w + gap);
    d.panel(s, x, y, w, h);
    d.rect(s, x, y, w, 1.15, C.NAVY, null, G.navy);
    d.T(s, String(i + 1).padStart(2, "0"), { x: x + 0.25, y: y + 0.08, w: 1.4, h: 1.0, fontSize: 44, color: "FFFFFF", fontFace: "Arial" });
    d.T(s, "PART", { x: x + w - 1.2, y: y + 0.55, w: 1.0, h: 0.45, fontSize: 14, color: "BFD5F5", align: "right", fontFace: "Arial" });
    d.TF(s, p.title, { x: x + 0.22, y: y + 1.3, w: w - 0.44, h: 0.95, max: 21, min: 16, color: C.NAVY, valign: "top", lineK: 1.3 });
    d.rect(s, x + 0.22, y + 2.3, 0.6, 0.05, C.RED);
    d.T(s, p.pages || "", { x: x + 0.95, y: y + 2.17, w: w - 1.15, h: 0.32, fontSize: 13, color: "7D8CA3", align: "right", bold: false });
    (p.items || []).forEach((t, k) => {
      d.label(s, t, x + 0.2, y + 2.5 + k * 0.47, w - 0.4, 0.4, { size: 14 });
    });
  });
  return s;
}

// ── 结束页 ───────────────────────────────────────────────
function ending(d, o = {}) {
  const s = d.slide();
  d.rect(s, 0, 2.55, W, 2.0, C.NAVY, null, G.navy);
  d.rect(s, 0, 4.55, W, 0.05, C.BAR_LINE);
  d.T(s, o.title || "恳请各位老师批评指正", { x: 0, y: 2.6, w: W, h: 1.2, fontSize: 40, color: "FFFFFF", align: "center", charSpacing: 4 });
  d.T(s, o.sub || "汇报人：【待填】", { x: 0, y: 3.75, w: W, h: 0.55, fontSize: 18, color: "DCE8FC", align: "center" });
  return s;
}

// ═══════════ 默认扩展多版式（6 套）═══════════

// 1. 背景痛点对比页：判断句 + 虚线科学问题框 + 左右双面板对比 + 底部深蓝通栏
// o: {no, title, key, question, left:{h,items[]}, right:{h,items[]}, bottom}
function bgCompare(d, o) {
  const s = d.slide(); d.titleBar(s, o.no, o.title);
  let py = 1.0;
  if (o.key) { d.keyLine(s, o.key, { y: 0.94, h: 0.52, size: 22 }); py = 1.54; }
  if (o.question) { d.dashNote(s, o.question, { y: py, h: 0.52, size: 17 }); py += 0.68; }
  const bot = o.bottom ? 6.38 : 7.06, ph = bot - py, pw = (RW - 0.34) / 2;
  [o.left, o.right].forEach((col, i) => {
    if (!col) return;
    const x = LX + i * (pw + 0.34);
    d.panel(s, x, py, pw, ph);
    d.navyHead(s, col.h || "", x, py, pw, 0.54, { size: 19 });
    const items = col.items || [], n = Math.max(1, items.length);
    const pitch = (ph - 0.78) / n;
    d.sqBullets(s, items, x + 0.28, py + 0.72, pw - 0.52, { size: 16, pitch, h: pitch - 0.06 });
  });
  if (o.bottom) {
    const arr = Array.isArray(o.bottom) ? o.bottom : [o.bottom];
    d.bottomBand(s, arr, { y: 6.52, h: 0.62, size: 16 });
  }
  return s;
}

// 2. 编号步骤拆解 + 侧边大图页（figFirst:true 则图在左；支持 note 读图提示）
// o: {no, title, lead, steps:[{h,t}], fig, figCap, note, figFirst}
function stepsFig(d, o) {
  const s = d.slide(); d.titleBar(s, o.no, o.title);
  let top = 1.0;
  if (o.lead) { d.chevronLine(s, o.lead, { x: LX, y: 0.95, w: RW, h: 0.58 }); top = 1.7; }
  const lw = 6.1, rw = RW - lw - 0.28;
  const lx = o.figFirst ? LX + rw + 0.28 : LX;
  const rx = o.figFirst ? LX : LX + lw + 0.28;
  const steps = o.steps || [], n = Math.max(1, steps.length), gap = 0.2, bot = 7.06;
  const ch = (bot - top - (n - 1) * gap) / n;
  steps.forEach((st, i) => {
    const y = top + i * (ch + gap);
    d.panel(s, lx, y, lw, ch);
    d.badge(s, String(i + 1).padStart(2, "0"), lx + 0.16, y + 0.14, 0.42, 14);
    d.TF(s, st.h || "", { x: lx + 0.7, y: y + 0.12, w: lw - 0.88, h: 0.44, max: 18, min: 14, color: C.NAVY });
    d.line(s, lx + 0.2, y + 0.62, lw - 0.4, 0, "DCE4F0", 0.8);
    d.TF(s, st.t || "", { x: lx + 0.22, y: y + 0.7, w: lw - 0.44, h: ch - 0.8, max: 15, min: 12, color: C.BODY, lineK: 1.35, valign: "top" });
  });
  const figH = o.note ? (bot - top - 0.88) : (bot - top);
  d.panel(s, rx, top, rw, figH);
  put(d, s, { x: rx + 0.14, y: top + 0.12, w: rw - 0.28, h: figH - 0.54 }, o.fig, { tier: "L", frame: false });
  if (o.figCap) d.TF(s, o.figCap, { x: rx + 0.12, y: top + figH - 0.36, w: rw - 0.24, h: 0.3, max: 12, min: 10, color: C.BLUE, align: "center" });
  if (o.note) {
    const ny = top + figH + 0.14;
    d.rect(s, rx, ny, rw, bot - ny, null, { color: C.LABEL_LINE, width: 0.8 }, G.label);
    d.TF(s, o.note, { x: rx + 0.18, y: ny + 0.04, w: rw - 0.36, h: bot - ny - 0.08, max: 14, min: 11, color: C.INK, lineK: 1.3, valign: "middle" });
  }
  return s;
}

// 3. 上方双图并排 + 可选读图提示条 + 下方 2–3 栏要点卡页
// o: {no, title, key, figs:[{fig,cap,wRatio?}, {fig,cap}], note, cards:[{h,t}]}
function dualFig(d, o) {
  const s = d.slide(); d.titleBar(s, o.no, o.title);
  let top = 0.98;
  if (o.key) { d.keyLine(s, o.key, { y: 0.92, h: 0.48, size: 21 }); top = 1.48; }
  const gap = 0.28, hasCards = o.cards && o.cards.length;
  const figH = hasCards ? (o.note ? 3.12 : 3.55) : (o.note ? 7.06 - top - 0.54 : 7.06 - top);
  const figs = o.figs || [{}, {}];
  const r0 = figs[0] && figs[0].wRatio ? figs[0].wRatio : 0.5;
  const wL = (RW - gap) * r0, wR = RW - gap - wL;
  [wL, wR].forEach((w, i) => {
    const x = i === 0 ? LX : LX + wL + gap, f = figs[i] || {};
    d.panel(s, x, top, w, figH);
    put(d, s, { x: x + 0.12, y: top + 0.1, w: w - 0.24, h: figH - 0.44 }, f.fig, { tier: "M", frame: false });
    if (f.cap) d.TF(s, f.cap, { x: x + 0.1, y: top + figH - 0.32, w: w - 0.2, h: 0.26, max: 12, min: 10, color: C.BLUE, align: "center" });
  });
  let cy = top + figH + 0.14;
  if (o.note) {
    d.rect(s, LX, cy, RW, 0.42, null, { color: C.LABEL_LINE, width: 0.8 }, G.label);
    d.TF(s, o.note, { x: LX + 0.2, y: cy + 0.03, w: RW - 0.4, h: 0.36, max: 14, min: 11, color: C.INK, valign: "middle" });
    cy += 0.54;
  } else {
    cy += 0.08;
  }
  const cards = o.cards || [];
  if (cards.length) {
    const ch = 7.06 - cy, cg = 0.22, cw = (RW - (cards.length - 1) * cg) / cards.length;
    cards.forEach((c, i) => {
      const x = LX + i * (cw + cg);
      d.panel(s, x, cy, cw, ch);
      d.navyHead(s, c.h || "", x, cy, cw, 0.44, { size: 17 });
      d.TF(s, c.t || "", { x: x + 0.18, y: cy + 0.5, w: cw - 0.36, h: ch - 0.56, max: 15, min: 12, color: C.BODY, lineK: 1.32, valign: "middle" });
    });
  }
  return s;
}

// 4. 因果闭环页：2–3 组深蓝头对照卡 + 侧边定量大图 + 可选读图提示 + 底部深蓝通栏
// o: {no, title, cards:[{h,t}], fig, figCap, note, bottom, figFirst}
function ctrlFig(d, o) {
  const s = d.slide(); d.titleBar(s, o.no, o.title);
  const top = 1.0, bot = o.bottom ? 6.38 : 7.06, lw = 5.75, rw = RW - lw - 0.28;
  const lx = o.figFirst ? LX + rw + 0.28 : LX;
  const rx = o.figFirst ? LX : LX + lw + 0.28;
  const cards = o.cards || [], n = Math.max(1, cards.length), gap = 0.18;
  const ch = (bot - top - (n - 1) * gap) / n;
  cards.forEach((c, i) => {
    const y = top + i * (ch + gap);
    d.panel(s, lx, y, lw, ch);
    d.navyHead(s, c.h || "", lx, y, lw, 0.46, { size: 16, align: "left" });
    d.TF(s, c.t || "", { x: lx + 0.2, y: y + 0.52, w: lw - 0.4, h: ch - 0.58, max: 15, min: 12, color: C.BODY, lineK: 1.35, valign: "middle" });
  });
  const figH = o.note ? (bot - top - 0.72) : (bot - top);
  d.panel(s, rx, top, rw, figH);
  put(d, s, { x: rx + 0.12, y: top + 0.1, w: rw - 0.24, h: figH - 0.46 }, o.fig, { tier: "L", frame: false });
  if (o.figCap) d.TF(s, o.figCap, { x: rx + 0.1, y: top + figH - 0.34, w: rw - 0.2, h: 0.28, max: 12, min: 10, color: C.BLUE, align: "center" });
  if (o.note) {
    const ny = top + figH + 0.12;
    d.rect(s, rx, ny, rw, bot - ny, null, { color: C.LABEL_LINE, width: 0.8 }, G.label);
    d.TF(s, o.note, { x: rx + 0.18, y: ny + 0.03, w: rw - 0.36, h: bot - ny - 0.06, max: 13.5, min: 11, color: C.INK, lineK: 1.28, valign: "middle" });
  }
  if (o.bottom) {
    const arr = Array.isArray(o.bottom) ? o.bottom : [o.bottom];
    d.bottomBand(s, arr, { y: 6.52, h: 0.58, size: 15 });
  }
  return s;
}

// 5. 全链路模型页：上方全宽大图 + 可选读图提示 + 下方 3–4 步带渐变箭头的横向流程卡片
// o: {no, title, fig, figCap, note, steps:[{no?,h,t}]}
function modelFlow(d, o) {
  const s = d.slide(); d.titleBar(s, o.no, o.title);
  const top = 0.96, figH = o.note ? 3.84 : 4.18;
  d.panel(s, LX, top, RW, figH);
  put(d, s, { x: LX + 0.15, y: top + 0.08, w: RW - 0.3, h: figH - 0.4 }, o.fig, { tier: "L", frame: false });
  if (o.figCap) d.TF(s, o.figCap, { x: LX + 0.2, y: top + figH - 0.3, w: RW - 0.4, h: 0.26, max: 12.5, min: 10, color: C.BLUE, align: "center" });
  let sy = top + figH + 0.14;
  if (o.note) {
    d.rect(s, LX, sy, RW, 0.38, null, { color: C.LABEL_LINE, width: 0.8 }, G.label);
    d.TF(s, o.note, { x: LX + 0.2, y: sy + 0.02, w: RW - 0.4, h: 0.34, max: 13.5, min: 11, color: C.INK, valign: "middle" });
    sy += 0.48;
  } else {
    sy += 0.06;
  }
  const steps = o.steps || [], n = steps.length;
  if (n) {
    const sh = 7.06 - sy, aw = 0.3, ag = 0.08;
    const cw = (RW - (n - 1) * (aw + 2 * ag)) / n;
    steps.forEach((st, i) => {
      const x = LX + i * (cw + aw + 2 * ag);
      d.panel(s, x, sy, cw, sh);
      d.badge(s, st.no || String(i + 1).padStart(2, "0"), x + 0.14, sy + 0.12, 0.38, 13);
      d.TF(s, st.h || "", { x: x + 0.6, y: sy + 0.11, w: cw - 0.72, h: 0.4, max: 16, min: 13, color: C.NAVY });
      d.line(s, x + 0.14, sy + 0.55, cw - 0.28, 0, "DCE4F0", 0.75);
      d.TF(s, st.t || "", { x: x + 0.14, y: sy + 0.61, w: cw - 0.28, h: sh - 0.68, max: 14, min: 11, color: C.BODY, lineK: 1.3, valign: "top" });
      if (i < n - 1) d.arrow(s, x + cw + ag, sy + sh / 2 - 0.18, aw, 0.36);
    });
  }
  return s;
}

// 6. 批判评述与启发页：顶部总评 + 三列高卡片 + 底部「带走结论」引导行
// o: {no, title, key, cols:[{h,items[]}], takeaway:{label,main?,cols:[[k,v],...]}}
function review(d, o) {
  const s = d.slide(); d.titleBar(s, o.no, o.title);
  let py = 1.0;
  if (o.key) { d.keyLine(s, o.key, { y: 0.94, h: 0.5, size: 21 }); py = 1.56; }
  const bot = o.takeaway ? 5.48 : 7.06, ph = bot - py;
  const cols = o.cols || [], n = Math.max(1, cols.length), gap = 0.24, cw = (RW - (n - 1) * gap) / n;
  cols.forEach((col, i) => {
    const x = LX + i * (cw + gap);
    d.panel(s, x, py, cw, ph);
    d.navyHead(s, col.h || "", x, py, cw, 0.52, { size: 18 });
    const items = col.items || [], m = Math.max(1, items.length);
    const pitch = (ph - 0.76) / m;
    d.sqBullets(s, items, x + 0.22, py + 0.7, cw - 0.42, { size: 15, pitch, h: pitch - 0.08 });
  });
  if (o.takeaway) {
    const tk = o.takeaway;
    d.leadRow(s, tk.label || "一句话\n带走", tk.main || null, tk.cols || null, { y: 5.66, h: 1.38, labelSize: 20 });
  }
  return s;
}

module.exports = {
  cover, toc, divider, brief, closeread, ending,
  bgCompare, stepsFig, dualFig, ctrlFig, modelFlow, review,
  quote, put, balance, EN,
};
```

### `bluedeck/paperfig.py`

```python
"""从论文 PDF 精确裁切原文图 —— 文献汇报专用。
先用 find 按文字锚点定位面板，再用 crop 按比例框裁图；输出会打印宽高比，直接填进版式的 ratio/ar。

用法：
  python3 paperfig.py pages  论文.pdf                      列出各页出现的 "Fig. n |" 图注
  python3 paperfig.py find   论文.pdf 13 velocity amount   查第13页含关键词的文字块坐标(比例)
  python3 paperfig.py grid   论文.pdf 13                   输出带百分比网格的缩略图，供目测
  python3 paperfig.py crop   论文.pdf 13 .437 .278 .600 .436 out/fig9d.png
  python3 paperfig.py join   out/a.png out/b.png out/comp.png     等高并排合成一张宽图
"""
import re, subprocess, sys, os

def render(pdf, pg, dpi=300):
    out = f"/tmp/_pf{pg}"
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", "-f", str(pg), "-l", str(pg), pdf, out], check=True)
    for f in os.listdir("/tmp"):
        if f.startswith(f"_pf{pg}-") and f.endswith(".png"): return "/tmp/" + f
    raise SystemExit("渲染失败")

def boxes(pdf, pg):
    xml = "/tmp/_pf_bbox.xml"
    subprocess.run(["pdftotext", "-bbox-layout", pdf, xml], check=True, stderr=subprocess.DEVNULL)
    src = open(xml, encoding="utf-8").read()
    pages = re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', src, re.S)
    w, h, body = pages[pg - 1]
    return [(float(a) / float(w), float(b) / float(h), float(c) / float(w), float(d) / float(h), t)
            for a, b, c, d, t in re.findall(
                r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', body)]

cmd = sys.argv[1]
if cmd == "pages":
    pdf = sys.argv[2]
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
    for p in range(1, n + 1):
        t = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), pdf, "-"], capture_output=True, text=True).stdout
        hits = re.findall(r"^Fig\.? ?\d+ \|", t, re.M)
        if hits: print(f"p{p}: {' '.join(hits)}")
elif cmd == "find":
    pdf, pg, keys = sys.argv[2], int(sys.argv[3]), sys.argv[4:]
    for x0, y0, x1, y1, t in boxes(pdf, pg):
        if any(k.lower() in t.lower() for k in keys):
            print(f"  {t:28s} x {x0:.3f}-{x1:.3f}  y {y0:.3f}-{y1:.3f}")
elif cmd == "grid":
    from PIL import Image, ImageDraw
    pdf, pg = sys.argv[2], int(sys.argv[3])
    im = Image.open(render(pdf, pg, 150)).convert("RGB")
    sm = im.resize((int(im.width * .55), int(im.height * .55))); d = ImageDraw.Draw(sm)
    for i in range(1, 20):
        x = sm.width * i // 20; d.line([(x, 0), (x, sm.height)], fill=(255, 0, 0))
        if i % 2 == 0: d.text((x + 2, 4), str(i * 5), fill=(255, 0, 0))
        y = sm.height * i // 20; d.line([(0, y), (sm.width, y)], fill=(0, 120, 255))
        if i % 2 == 0: d.text((4, y + 2), str(i * 5), fill=(0, 120, 255))
    out = f"/tmp/grid{pg}.png"; sm.save(out); print(out)
elif cmd == "crop":
    from PIL import Image
    pdf, pg = sys.argv[2], int(sys.argv[3])
    x0, y0, x1, y1 = (float(v) for v in sys.argv[4:8]); out = sys.argv[8]
    im = Image.open(render(pdf, pg)).convert("RGB"); W, H = im.size
    c = im.crop((int(W * x0), int(H * y0), int(W * x1), int(H * y1)))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True); c.save(out)
    print(f"{out}  {c.width}x{c.height}  ratio={c.width / c.height:.3f}")
elif cmd == "join":
    from PIL import Image
    a, b, out = Image.open(sys.argv[2]), Image.open(sys.argv[3]), sys.argv[4]
    h = max(a.height, b.height); gap = 36
    A = a.resize((round(a.width * h / a.height), h)); B = b.resize((round(b.width * h / b.height), h))
    o = Image.new("RGB", (A.width + gap + B.width, h), "white"); o.paste(A, (0, 0)); o.paste(B, (A.width + gap, 0))
    o.save(out); print(f"{out}  {o.width}x{o.height}  ratio={o.width / o.height:.3f}")
else:
    print(__doc__)
```

### `bluedeck/fill_figs.py`

```python
"""把图片按编号填回 PPT 占位框——完整保留画面（不裁切，必要时白底补边）。
用法: python3 fill_figs.py deck.pptx 图片夹 [输出.pptx]
适合填入论文原图；若要裁切填满，用 fill_images.py。"""
import sys, os
from pptx import Presentation
from PIL import Image

src, folder = sys.argv[1], sys.argv[2]
out = sys.argv[3] if len(sys.argv) > 3 else src.replace(".pptx", "_配图.pptx")
prs = Presentation(src)
done, miss = [], []
for slide in prs.slides:
    for shp in list(slide.shapes):
        if not shp.name.startswith("IMG_P"):
            continue
        img = next((os.path.join(folder, shp.name + e) for e in (".png", ".jpg", ".jpeg", ".webp")
                    if os.path.exists(os.path.join(folder, shp.name + e))), None)
        if not img:
            miss.append(shp.name); continue
        im = Image.open(img).convert("RGB")
        bw, bh = shp.width, shp.height
        r_box, r_img = bw / bh, im.width / im.height
        if abs(r_img - r_box) > 0.004:          # 比例不符 → 白底补边，不裁切
            if r_img > r_box: W, H = im.width, round(im.width / r_box)
            else:             W, H = round(im.height * r_box), im.height
            pad = Image.new("RGB", (W, H), "white")
            pad.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
            im = pad
        tmp = os.path.join(folder, "_fit_" + shp.name + ".png")
        im.save(tmp)
        pic = slide.shapes.add_picture(tmp, shp.left, shp.top, bw, bh)
        pic.name = shp.name
        shp._element.getparent().remove(shp._element)
        os.remove(tmp)
        done.append(shp.name)
prs.save(out)
print(f"已填 {len(done)} 张 → {out}")
if miss: print("未填（占位保留）:", len(miss), "个")
```

### `bluedeck/fill_images.py`

```python
"""把生成好的图片按编号填回 PPT 占位框（裁成图位比例填满，不拉伸）。
用法: python3 fill_images.py deck.pptx 图片文件夹 [输出.pptx]
图片命名 = 占位编号，如 IMG_P4_a.png / .jpg / .webp。找不到图的占位保留。
"""
import sys, os
from pptx import Presentation
from PIL import Image

src, folder = sys.argv[1], sys.argv[2]
out = sys.argv[3] if len(sys.argv) > 3 else src.replace(".pptx", "_配图.pptx")
prs = Presentation(src)
done, miss = [], []
for slide in prs.slides:
    for shp in list(slide.shapes):
        if not shp.name.startswith("IMG_P"):
            continue
        img = next((os.path.join(folder, shp.name + e) for e in (".png", ".jpg", ".jpeg", ".webp", ".PNG", ".JPG")
                    if os.path.exists(os.path.join(folder, shp.name + e))), None)
        if not img:
            miss.append(shp.name); continue
        if img.lower().endswith(".webp"):
            png = img[:-5] + ".png"; Image.open(img).save(png); img = png
        iw, ih = Image.open(img).size
        bw, bh = shp.width, shp.height
        pic = slide.shapes.add_picture(img, shp.left, shp.top, bw, bh)
        r_img, r_box = iw / ih, bw / bh
        if r_img > r_box:
            c = (1 - r_box / r_img) / 2; pic.crop_left = pic.crop_right = c
        elif r_img < r_box:
            c = (1 - r_img / r_box) / 2; pic.crop_top = pic.crop_bottom = c
        pic.name = shp.name
        shp._element.getparent().remove(shp._element)
        done.append(shp.name)
prs.save(out)
print(f"已填 {len(done)} 张 → {out}")
if miss: print("未找到图片（占位保留）:", ", ".join(miss))
```

### `bluedeck/make_hermes_md.py`

```python
#!/usr/bin/env python3
"""由 *_图片占位清单.json 生成给 Hermes 的任务 .md：① GPT 生图 ② 检索论文并裁剪原图 ③ 本人提供。
与蓝白答辩那套的同名脚本输出同一种格式，Hermes 两边通用。
用法：python3 make_hermes_md.py 清单.json [输出.md] ["汇报标题"]
"""
import json, sys, os

man = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1].replace(".json", "_Hermes任务.md")
title = sys.argv[3] if len(sys.argv) > 3 else "文献汇报 PPT"

seen, G = set(), {"gpt": [], "paper": [], "real": []}
for e in man:
    if e["id"] in seen: continue
    seen.add(e["id"]); G.get(e.get("kind", "gpt"), G["gpt"]).append(e)
pages = lambda pid: "、".join(sorted({f"P{e['page']}" for e in man if e["id"] == pid}, key=lambda t: int(t[1:])))
one = lambda t: str(t).replace("\n", " ")
ratio = lambda e: e["aspect"] if ":" in str(e["aspect"]) else f'{e["aspect"]}:1'

L = [f"# {title} · 配图任务（给 Hermes）", "",
     f"共三类：**A. GPT 生图 {len(G['gpt'])} 张**；**B. 检索论文并裁剪原图 {len(G['paper'])} 张**；"
     f"C. 本人提供 {len(G['real'])} 项（Hermes 不处理，仅核对）。", "",
     "## 通用规则", "",
     "1. **命名**：文件名严格等于编号（如 `IMG_P4_a.png`），PNG 格式，不加前缀、后缀或序号。",
     "2. **打包**：A、B 两类所有 PNG 直接放进**一个 zip**（不套文件夹），命名 `配图.zip` 发回。",
     "3. 某张做不到（论文拿不到、找不到对应图）就跳过，并在 zip 里附 `说明.txt` 写明编号与原因；"
     "**不要用 GPT 生成替代论文原图或照片**。", ""]

if G["gpt"]:
    L += ["## A. GPT 生图（提示词原样使用）", "",
          "- 每张单独调用，下方「提示词」整段复制，不改写、不删减、不追加风格词，不合并多张。",
          "- **画幅按每张标注的比例生成**（图位已在 PPT 中定好，比例来自图位实际尺寸）；"
          "工具不支持该比例时选最接近的，回填会用白底补边，不裁切。",
          "- 图中可以有少量简短标注（坐标轴名、组别名），但不得出现编造的数据数值、刻度、水印，"
          "不得出现可辨认人脸。出现乱码或错别字、3D 塑料感、发光粒子的，重新生成。", ""]
    for i, e in enumerate(G["gpt"], 1):
        L += [f"### A{i}. `{e['id']}.png` — 用于 {pages(e['id'])}", f"- 用途：{one(e['desc'])}",
              f"- 画幅：{ratio(e)}（建议 {e['px'][0]}×{e['px'][1]} px；PPT 中约 {e['w']}×{e['h']} in）",
              "- 提示词：", "", "```", e["prompt"], "```", ""]

if G["paper"]:
    L += ["## B. 检索论文并裁剪原图", "",
          "- 按「来源」找到论文（优先出版社官网 / PMC 开放全文的高清图；正文 PDF 分辨率不够时下载 Figure 原始高清版）。",
          "- **只取开放获取（CC BY 等）论文的图**；订阅制期刊的图不要裁，在 `说明.txt` 里注明。",
          "- 按「裁剪」说明只截指定面板：**保留**坐标轴、刻度、图例、组别标签、比例尺、显著性标记；"
          "**去掉**图题（Figure 标题文字）和无关面板；不重绘、不调色、不拉伸、不加水印。",
          "- 裁剪边缘留 2–3% 白边；导出长边 ≥ 1600 px 的 PNG。", ""]
    for i, e in enumerate(G["paper"], 1):
        sc = e.get("source", {})
        L += [f"### B{i}. `{e['id']}.png` — 用于 {pages(e['id'])}", f"- 来源：{sc.get('ref', '【待填】')}"]
        if sc.get("doi"): L.append(f"- DOI：{sc['doi']}")
        if sc.get("url"): L.append(f"- 链接：{sc['url']}")
        L += [f"- 图号：{sc.get('fig', '【待填】')}",
              f"- 裁剪：{sc.get('crop', one(e['desc']))}",
              f"- 版位：约 {e['w']}×{e['h']} in（宽×高），按原比例放入，不必刻意凑比例", ""]

if G["real"]:
    L += ["## C. 本人提供（Hermes 不处理）", "", "| 文件名 | 用于 | 内容 |", "|---|---|---|"]
    L += [f"| `{e['id']}` | {pages(e['id'])} | {one(e['desc'])} |" for e in G["real"]]
    L.append("")

open(out, "w", encoding="utf-8").write("\n".join(L))
print(f"✓ {out}：GPT {len(G['gpt'])}，论文原图 {len(G['paper'])}，本人提供 {len(G['real'])}")
```

### `bluedeck/render.sh`

```bash
#!/bin/bash
# 用法: bash render.sh deck.pptx  → 生成 deck.pdf 与 qa/ 下每页 PNG
# 优先用 LibreOffice + poppler；缺失时在 Windows 退回 PowerPoint / WPS COM（render_wps.py）。
set -e
[ -n "$1" ] || { echo "用法: bash render.sh deck.pptx" >&2; exit 1; }
f="$1"; d=$(dirname "$f"); b=$(basename "$f" .pptx)
mkdir -p "$d/qa"; rm -f "$d/qa/"*.png
SOFFICE=$(command -v soffice || command -v libreoffice || true)
if [ -z "$SOFFICE" ] && [ -x /Applications/LibreOffice.app/Contents/MacOS/soffice ]; then
  SOFFICE=/Applications/LibreOffice.app/Contents/MacOS/soffice
fi
if [ -n "$SOFFICE" ] && command -v pdftoppm >/dev/null 2>&1; then
  "$SOFFICE" --headless --convert-to pdf --outdir "$d" "$f" >/dev/null 2>&1
  pdftoppm -r 100 -png "$d/$b.pdf" "$d/qa/p"
else
  echo "未找到 soffice/pdftoppm，改用 PowerPoint/WPS COM 渲染" >&2
  PY_BIN="${PY:-}"
  if [ -z "$PY_BIN" ]; then
    if command -v python3 >/dev/null 2>&1 && python3 -c "import sys" >/dev/null 2>&1; then
      PY_BIN=python3
    elif command -v python >/dev/null 2>&1; then
      PY_BIN=python
    else
      echo "未找到 python3 / python，无法运行 render_wps.py" >&2; exit 1
    fi
  fi
  "$PY_BIN" "$(dirname "$0")/render_wps.py" "$f" "$d" "$b" >/dev/null
fi
ls "$d/qa" | wc -l
```

### `bluedeck/render_wps.py`

```python
"""不依赖 LibreOffice 的兜底渲染（Windows）。

用本机 PowerPoint 的 COM（WPS 也注册了同名 ProgID，实测可用）导出 PDF 与逐页 PNG，
产物布局与 render.sh + pdftoppm 一致：<deck>.pdf、qa/p-<n>.png。

    python bluedeck/render_wps.py deck.pptx [输出目录] [基准名]
"""
import sys
from pathlib import Path

WIDTH = 1600  # 与 pdftoppm -r 100 的输出宽度接近


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).resolve()
    if not src.exists():
        sys.exit(f'找不到文件：{src}')
    out_dir = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else src.parent
    stem = sys.argv[3] if len(sys.argv) > 3 else src.stem
    qa = out_dir / 'qa'
    qa.mkdir(parents=True, exist_ok=True)
    for old in qa.glob('p-*.png'):
        old.unlink()

    if sys.platform != 'win32':
        sys.exit('未找到 soffice / pdftoppm；非 Windows 环境请安装 LibreOffice 与 poppler')

    try:
        import win32com.client
    except ImportError:
        sys.exit('缺少 pywin32：python -m pip install pywin32；或安装 LibreOffice 走 soffice 渲染')

    app = win32com.client.DispatchEx('PowerPoint.Application')
    deck = None
    try:
        deck = app.Presentations.Open(str(src), ReadOnly=True, Untitled=False, WithWindow=False)
        count = deck.Slides.Count
        if not count:
            sys.exit(f'{src.name} 里没有幻灯片')
        sw, sh = deck.PageSetup.SlideWidth, deck.PageSetup.SlideHeight
        height = round(WIDTH * sh / sw) if sw and sh else round(WIDTH * 9 / 16)
        pad = len(str(count))
        for i in range(1, count + 1):
            deck.Slides(i).Export(str(qa / f'p-{i:0{pad}d}.png'), 'PNG', WIDTH, height)
        try:
            deck.SaveAs(str(out_dir / f'{stem}.pdf'), 32)  # ppSaveAsPDF
        except Exception as exc:  # PDF 失败不影响逐页 PNG 自检
            print(f'⚠ PDF 导出失败（逐页 PNG 已生成）：{exc}', file=sys.stderr)
    finally:
        if deck is not None:
            try:
                deck.Close()
            except Exception:
                pass
        try:
            app.Quit()
        except Exception:
            pass
    print(count)


if __name__ == '__main__':
    main()
```

### 最小示例 `build.js`

```js
// NODE_PATH=<含 pptxgenjs 与 jszip 的 node_modules> node build.js
const { Deck, C } = require("./bluedeck/bd");
const P = require("./bluedeck/paper");
const d = new Deck();                          // new Deck({ logo: "logo.png" }) 可放学校 LOGO

// 真实图：{ path, ratio }，ratio 来自 paperfig.py crop 的输出
// 交 Hermes 生图的空位：给说明 + 比例，prompt 省略则套库里的默认风格后缀
const F  = (ar, label, prompt) => ({ d: label, p: prompt, ar });
// 自己有 PDF 就用 { path, ratio } 直接贴；没有就留 kind:"paper" 让 Hermes 去找
const FP = (ar, label, src) => ({ d: label, ar, kind: "paper", source: src });  // 交 Hermes 检索裁图

P.cover(d, { tag: "文献汇报", title: "汇报主题",
  info: ["汇 报 人：【待填】", "指导教师：【待填】", "汇报日期：【待填】"],
  img: { path: "figs/fig10.png", ratio: 0.986 }, footer: "【学校名称】 · 【学院名称】" });

P.toc(d, [
  { title: "文献一\nNat Commun 2024", pages: "P3–P6", items: ["1.1 文献速览", "1.2 精读：机制", "1.3 精读：统计"] },
  { title: "文献二\n【待补】", pages: "P7–P10", items: ["2.1 文献速览", "2.2 精读要点"] },
], { key: "本次汇报共 [[2]] 篇文献，每篇独立成章，不做跨文献对比" });

// ── 文献一 ──
P.divider(d, { part: 1, tag: "开放获取 · CC BY 4.0",
  title: "中文短标题", en: "Original English title",
  meta: ["First A, Second B, et al.", "Journal, 2024;15:1277 · doi:10.xxxx/xxxxx"] });

P.brief(d, { no: "1.1", title: "文献速览",
  cover: { path: "figs/paper1_cover.png", ratio: 0.753 },   // pdftoppm -f 1 -l 1 出首页
  coverCap: "原文首页（Journal 2024;15:1277）",
  blocks: [
    { h: "研究目的", t: "……" },
    { h: "研究方法", t: "……" },
    { h: "主要结果", t: "……" },
  ],
  quote: { en: "One sentence copied verbatim from the abstract.", zh: "这一句的中文拆解。" },
  points: ["要点一", "要点二", "要点三", "要点四"] });

P.closeread(d, { no: "1.2", title: "精读一：……",
  lead: "作者如何论证[[某结论]]？",
  pairs: [
    { en: "Original sentence from the paper.", zh: "中文拆解：这句在论证链里起什么作用。" },
    { en: "Another original sentence.", zh: "中文拆解。" },
  ],
  fig: { path: "figs/fig10.png", ratio: 0.986 },
  figCap: "原文 Fig. 10：……（CC BY 4.0）",
  note: "读法提示：……" });

// 同一篇的下一页换个节奏：图放左边
P.closeread(d, { no: "1.3", title: "精读二：……", figFirst: true,
  pairs: [{ en: "…", zh: "…" }],
  fig: { path: "figs/fig9.png", ratio: 1.349 }, figCap: "原文 Fig. 9（CC BY 4.0）" });

P.ending(d, { title: "恳请各位老师批评指正", sub: "汇报人：【待填】" });

// ── 原文图来源标注（只加在有原文图的页）──
const SRC = { 1: "Fig. 10", 4: "原文首页", 5: "Fig. 10", 6: "Fig. 9" };
Object.entries(SRC).forEach(([n, f]) => d.T(d.all[+n - 1],
  `图片来源：First A et al., Journal 2024;15:1277, ${f}（CC BY 4.0）`,
  { x: 0.45, y: 7.16, w: 9.0, h: 0.24, fontSize: 9, color: "8593A8", bold: false }));
// 注：底部已被深蓝通栏占用的版式，把来源并进通栏文字里

d.save("文献汇报.pptx");
// 然后：python3 bluedeck/make_hermes_md.py 文献汇报_图片占位清单.json Hermes任务.md "文献汇报"
```