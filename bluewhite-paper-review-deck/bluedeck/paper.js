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
