#!/usr/bin/env python3
"""文献汇报 PPT 自动体检脚本：在渲染看图前先拦截常见硬伤。

检查项：
  1. 画布尺寸是否为 16:9（13.333×7.5 in）
  2. 是否残留未解析的富文本标记（[[ ]] / {{ }} / << >>）
  3. 是否残留模板占位文字（【待填】 / 【待补】 / TODO / TBD）
  4. 是否有元素越出画布边界
  5. 文本框是否可能垂直溢出（估算折行高度 > 框高）
  6. 统计尚未回填的占位图位（IMG_P...），提醒补图

用法：
  python bluedeck/audit.py 文献汇报.pptx
"""
import math
import re
import sys
from pptx import Presentation

EMU = 914400
RAW_MARK_RE = re.compile(r"\[\[|\]\]|\{\{|\}\}|<<|>>")
PLACEHOLDER_RE = re.compile(r"【待填】|【待补】|\bTODO\b|\bTBD\b")
IMG_ID_RE = re.compile(r"\bIMG_P\d+_[a-zA-Z0-9]+\b")


def _em_width(s):
    w = 0.0
    for ch in s:
        c = ord(ch)
        if c > 0x2E80 or (0x2010 <= c <= 0x206F) or ch == "\u00b7" or (0x2190 <= c <= 0x21FF):
            w += 1.0
        elif ch.isupper() or ch.isdigit():
            w += 0.64
        elif ch.islower():
            w += 0.56
        elif ch == " ":
            w += 0.36
        else:
            w += 0.45
    return w


def audit(pptx_path):
    prs = Presentation(pptx_path)
    w_in = prs.slide_width / EMU
    h_in = prs.slide_height / EMU
    errs, warns, img_slots = [], [], []

    if abs(w_in - 13.333) > 0.1 or abs(h_in - 7.5) > 0.1:
        errs.append(f"画布尺寸异常：{w_in:.2f}×{h_in:.2f} in（应为 13.33×7.50 in）")

    for idx, slide in enumerate(prs.slides, 1):
        for sh in slide.shapes:
            x, y = sh.left / EMU, sh.top / EMU
            sw, sh_ = sh.width / EMU, sh.height / EMU
            if x < -0.1 or y < -0.1 or (x + sw) > w_in + 0.15 or (y + sh_) > h_in + 0.15:
                errs.append(f"P{idx} 元素越界：{sh.name or 'shape'} ({x:.2f},{y:.2f} {sw:.2f}×{sh_:.2f})")

            if not sh.has_text_frame:
                continue
            full_text = "\n".join(p.text for p in sh.text_frame.paragraphs).strip()
            if not full_text:
                continue

            m_img = IMG_ID_RE.search(full_text)
            if m_img:
                img_slots.append((idx, m_img.group(0)))
                continue

            if RAW_MARK_RE.search(full_text):
                errs.append(f"P{idx} 残留未解析标记：「{full_text[:30]}」")

            if PLACEHOLDER_RE.search(full_text):
                warns.append(f"P{idx} 含待填占位文字：「{full_text[:30]}」")

            # Estimate vertical overflow for multi-line body boxes
            if sw > 0.4 and sh_ > 0.2:
                est_h = 0.0
                for p in sh.text_frame.paragraphs:
                    txt = p.text or ""
                    sizes = [r.font.size.pt for r in p.runs if r.font.size]
                    pt = max(sizes) if sizes else (p.font.size.pt if p.font.size else 14.0)
                    if pt < 8.5:
                        warns.append(f"P{idx} 字号过小 ({pt:.1f}pt)：「{txt[:20]}」")
                    per = max(1.0, (sw * 72.0) / pt)
                    lines = max(1, math.ceil((_em_width(txt) * 1.08) / per - 0.02)) if txt else 1
                    est_h += lines * pt * 1.18 / 72.0
                if est_h > sh_ * 1.28 and len(full_text) > 16:
                    warns.append(f"P{idx} 文本可能溢出（估高 {est_h:.2f}in > 框高 {sh_:.2f}in）：「{full_text[:24]}…」")

    print(f"=== 文献汇报自检：{pptx_path}（{len(prs.slides)} 页，{w_in:.2f}×{h_in:.2f} in）===")
    if errs:
        print(f"✗ 错误 {len(errs)} 项（交付前必须修复）：")
        for e in errs[:25]:
            print(f"  - {e}")
    else:
        print("✓ 结构与标记：0 错误")

    if warns:
        print(f"⚠ 提醒 {len(warns)} 项（请结合渲染图确认）：")
        for w in warns[:25]:
            print(f"  - {w}")
    else:
        print("✓ 占位与溢出提醒：0 项")

    if img_slots:
        slot_str = ", ".join(f"P{p}:{sid}" for p, sid in img_slots)
        print(f"ℹ 尚有 {len(img_slots)} 个待回填图位：{slot_str}")
    else:
        print("✓ 全部图位已填满")

    return 1 if errs else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(audit(sys.argv[1]))
