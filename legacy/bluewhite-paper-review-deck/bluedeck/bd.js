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
    const arStr = ar ? `${R.toFixed(2)}:1` : "16:9";
    s.addText([
      { text: `${id} · ${tierName} ${arStr}（${w.toFixed(1)}×${h.toFixed(1)} in）${meta && meta.kind && meta.kind !== "gpt" ? " · " + { paper: "原文图", real: "本人提供" }[meta.kind] : ""}`, options: { bold: true, color: C.PH_TXT, fontSize: tier === "S" ? 8.5 : 10, fontFace: F, breakLine: true } },
      { text: desc, options: { bold: false, color: "7488A6", fontSize: tier === "S" ? 8 : 9.5, fontFace: F } },
    ], { x, y, w, h, shape: this.S.RECTANGLE, fill: { color: C.PH_FILL }, line: { color: C.PH_LINE, width: 1, dashType: "dash" },
      align: "center", valign: "middle", margin: 5, objectName: id, fit: "none" });
    const kind = (meta && meta.kind) || "gpt";   // gpt=AI生图 | paper=检索论文裁原图 | real=本人提供
    const e = { id, page: s._no, kind, tier, tierName, aspect: ar ? R.toFixed(3) : "16:9", px,
      x: +x.toFixed(3), y: +y.toFixed(3), w: +w.toFixed(3), h: +h.toFixed(3), desc,
      prompt: prompt || `${desc}。科研论文插图风格，画幅比例 ${arStr}，白色或极浅蓝背景，主色深蓝 #0046A5、点缀红 #C8161D，干净的矢量/写实 3D 渲染，构图留白。` };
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
