// 自检：跑一遍全部版式，确认依赖与库都正常。不需要任何图片素材。
// 用法: node examples/smoke_test.js   （在包根目录执行）
const path = require("path");
let Deck, P;
try {
  ({ Deck } = require(path.join(__dirname, "..", "bluedeck", "bd")));
  P = require(path.join(__dirname, "..", "bluedeck", "paper"));
} catch (e) {
  console.error("✗ 加载失败：" + e.message);
  console.error("  多半是缺依赖。在包根目录执行：npm install");
  process.exit(1);
}

const out = path.join(__dirname, "smoke_out.pptx");
const d = new Deck();

P.cover(d, { tag: "文献汇报", title: "自检用标题：内体介导的蛋白酶剪切与侵袭性传递",
  info: ["汇 报 人：自检", "汇报日期：—"] });

P.toc(d, [
  { title: "文献一\n示例期刊 2024", pages: "P3–P5", items: ["1.1 文献速览", "1.2 精读一", "1.3 精读二"] },
  { title: "文献二\n【待补】", pages: "P6–P7", items: ["2.1 文献速览", "2.2 精读要点"] },
], { key: "自检：共 [[2]] 篇，每篇独立成章" });

P.divider(d, { part: 1, tag: "开放获取 · CC BY 4.0",
  title: "分隔页自检标题", en: "Divider smoke test title in English",
  meta: ["First A, Second B, et al.", "Journal, 2024;15:1277"] });

P.brief(d, { no: "1.1", title: "文献速览",
  blocks: [{ h: "研究目的", t: "自检文本。" }, { h: "研究方法", t: "自检文本。" }, { h: "主要结果", t: "自检文本。" }],
  quote: { en: "A verbatim sentence from the abstract goes here.", zh: "这一句的中文拆解。" },
  points: ["要点一", "要点二", "要点三", "要点四"] });

P.closeread(d, { no: "1.2", title: "精读一（图在右）", lead: "自检：[[关键问题]]？",
  pairs: [
    { en: "First original sentence from the paper under review.", zh: "中文拆解一。" },
    { en: "Second original sentence from the paper under review.", zh: "中文拆解二。" },
  ],
  figCap: "原文 Fig. X（CC BY 4.0）", note: "读法提示：自检文本。" });

P.closeread(d, { no: "1.3", title: "精读二（图在左）", figFirst: true,
  pairs: [{ en: "A single original sentence.", zh: "中文拆解。" }],
  figCap: "原文 Fig. Y（CC BY 4.0）" });

// 三类图位各一个：gpt 生图 / Hermes 检索论文裁图 / 本人提供
P.closeread(d, { no: "2.1", title: "三类图位自检",
  pairs: [{ en: "Mixed image-slot kinds in one page.", zh: "同页混用三类图位。" }],
  fig: { d: "Hermes 去检索并裁的原文图", ar: 1.33, kind: "paper",
         source: { ref: "First A et al., Journal 2024;15:1277", doi: "10.xxxx/xxxxx",
                   fig: "Fig. 3b", crop: "只要 b 面板，保留比例尺与显著性标记" } },
  figCap: "原文 Fig. 3b（CC BY 4.0）",
  note: "自检：本页图位 kind=paper，应出现在 Hermes 任务书的 B 段。" });

// 新增 6 套默认多版式自检
P.bgCompare(d, { no: "2.2", title: "背景对比自检（bgCompare）",
  key: "已有认知明确，但[[关键机制]]仍空白",
  question: "核心科学问题：该通路在亚细胞层面如何受控？",
  left: { h: "已有认知", items: ["已知结论一", "已知结论二"] },
  right: { h: "未解空白", items: ["[[空白一]]：待阐明", "[[空白二]]：待验证"] },
  bottom: "本文突破：补齐关键机制空白" });

P.stepsFig(d, { no: "2.3", title: "步骤拆解自检（stepsFig）",
  lead: "三步递进证明[[分子锚定]]机制",
  steps: [
    { h: "第一步：截短定位", t: "锁定核心结构域。" },
    { h: "第二步：点突变验证", t: "关键位点突变后互作丧失。" },
    { h: "第三步：双重识别", t: "协同结合膜脂质完成锚定。" },
  ],
  figCap: "原文 Fig. 2a（CC BY 4.0）" });

P.dualFig(d, { no: "2.4", title: "双图对照自检（dualFig）",
  key: "双实验互证：[[共定位]]与[[pH依赖]]同时成立",
  figs: [
    { fig: { d: "左图：共定位荧光图", ar: 1.1 }, cap: "原文 Fig. 5b", wRatio: 0.56 },
    { fig: { d: "右图：去酸化定量", ar: 0.7 }, cap: "原文 Fig. 5d" },
  ],
  cards: [
    { h: "1. 产物验证", t: "释放活性胞外域。" },
    { h: "2. 分子桥接", t: "Co-IP证实桥接关系。" },
    { h: "3. 酸性依赖", t: "去酸化后剪切骤降。" },
  ] });

P.ctrlFig(d, { no: "2.5", title: "因果闭环自检（ctrlFig）",
  cards: [
    { h: "组分分离", t: "可溶组分与EV组分协同起效。" },
    { h: "转运阻断", t: "敲低RAB7显著削弱释放。" },
    { h: "供体敲低", t: "双敲低TKS4/5消除传递。" },
  ],
  figCap: "原文 Fig. 9d–e（CC BY 4.0）",
  bottom: "因果闭环：敲低任一环节均阻断侵袭性传递" });

P.modelFlow(d, { no: "2.6", title: "全链路模型自检（modelFlow）",
  fig: { d: "全文总结模型图", ar: 1.6 }, figCap: "原文 Fig. 10（CC BY 4.0）",
  steps: [
    { h: "内体募集", t: "双重识别锚定内体膜" },
    { h: "酸性剪切", t: "桥接ADAM激活剪切" },
    { h: "协同分泌", t: "经EV与胞外域释放" },
    { h: "表型转化", t: "赋予受体细胞侵袭力" },
  ] });

P.review(d, { no: "2.7", title: "文献评述自检（review）",
  key: "证据链严密，为[[微环境重塑]]提供新视角",
  cols: [
    { h: "研究亮点", items: ["突破经典框架", "多维度验证完整"] },
    { h: "潜在局限", items: ["[[缺少体内验证]]", "受体锚定机制待解"] },
    { h: "课题启发", items: ["同步拆分EV与可溶组分", "关注酸性内体门控"] },
  ],
  takeaway: { label: "一句话\n带走", cols: [["新定位", "内体双重募集"], ["新机制", "酸性内体剪切"], ["新视角", "靶向旁分泌扩散"]] } });

P.ending(d, { title: "自检完成", sub: "—" });

d.save(out).then(() => {
  const fs = require("fs");
  const kb = (fs.statSync(out).size / 1024).toFixed(0);
  console.log(`✓ 自检通过：${out}（${kb} KB，${d.n} 页）`);
  console.log("  如需看版面，再跑：bash bluedeck/render.sh examples/smoke_out.pptx");
}).catch(e => { console.error("✗ 生成失败：" + e.message); process.exit(1); });
