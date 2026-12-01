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
