// NODE_PATH=<含 pptxgenjs 与 jszip 的 node_modules> node build.js
const { Deck, C } = require("./bluedeck/bd");
const P = require("./bluedeck/paper");
const d = new Deck();                          // new Deck({ logo: "logo.png" }) 可放学校 LOGO

// 真实图：{ path, ratio }，ratio 来自 paperfig.py crop 的输出
// 待 AI 生图的空位：给说明 + 比例，prompt 省略则套库里的默认风格后缀
const F  = (ar, label, prompt) => ({ d: label, p: prompt, ar });
// 自己有 PDF 就用 { path, ratio } 直接贴；暂时没 PDF 可留 kind:"paper" 写入补图清单
const FP = (ar, label, src) => ({ d: label, ar, kind: "paper", source: src });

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
// 接着：
//   python bluedeck/audit.py 文献汇报.pptx
//   bash bluedeck/render.sh 文献汇报.pptx
//   python bluedeck/make_hermes_md.py 文献汇报_图片占位清单.json 配图任务.md "文献汇报"
