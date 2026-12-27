"""从论文 PDF 精确裁切原文图 —— 文献汇报专用（跨平台：支持 poppler 或 PyMuPDF 自动兜底）。
先用 find 按文字锚点定位面板，再用 crop 按比例框裁图；输出会打印宽高比，直接填进版式的 ratio/ar。

用法：
  python paperfig.py pages  论文.pdf                       列出各页出现的图注（Fig. / Figure）
  python paperfig.py cover  论文.pdf out/cover.png         导出论文首页缩略图（给文献速览用）
  python paperfig.py find   论文.pdf 13 velocity amount    查第13页含关键词的文字块坐标(比例)
  python paperfig.py grid   论文.pdf 13 [out/grid13.png]   输出带百分比网格的缩略图，供目测
  python paperfig.py crop   论文.pdf 13 .437 .278 .600 .436 out/fig9d.png
  python paperfig.py join   out/a.png out/b.png out/comp.png     等高并排合成一张宽图
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

# Indented captions and two independent columns on one line are common in PDFs.
FIG_RE = re.compile(r"(?:^|[ \t]{2,})[ \t]*((?:Fig(?:ure)?\.?|图)[ \t]*\d+[ \t]*[|:.：｜])", re.M | re.I)


def _fitz():
    try:
        import pymupdf
        return pymupdf
    except ImportError:
        try:
            import fitz
            return fitz
        except ImportError:
            return None


def _render_image(pdf, pg, dpi=300):
    """Render 1-based page `pg` to a PIL RGB Image using poppler or PyMuPDF fallback."""
    from PIL import Image
    fitz = _fitz()
    if shutil.which("pdftoppm"):
        with tempfile.TemporaryDirectory(prefix="paperfig_") as td:
            prefix = os.path.join(td, f"p{pg}")
            subprocess.run(
                ["pdftoppm", "-r", str(dpi), "-png", "-f", str(pg), "-l", str(pg), pdf, prefix],
                check=True,
            )
            for f in sorted(os.listdir(td)):
                if f.startswith(f"p{pg}-") and f.endswith(".png"):
                    with Image.open(os.path.join(td, f)) as im:
                        return im.convert("RGB")
        raise SystemExit("渲染失败：pdftoppm 未产出图片")
    if fitz is not None:
        doc = fitz.open(pdf)
        try:
            pix = doc[pg - 1].get_pixmap(dpi=dpi, alpha=False)
            return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        finally:
            doc.close()
    raise SystemExit("缺少 PDF 渲染工具：请安装 pymupdf（pip install pymupdf）或 poppler（pdftoppm）")


def _boxes(pdf, pg):
    """Return normalized word bounding boxes (x0, y0, x1, y1, text) for 1-based page `pg`."""
    fitz = _fitz()
    if shutil.which("pdftotext"):
        with tempfile.TemporaryDirectory(prefix="paperfig_") as td:
            xml = os.path.join(td, "bbox.xml")
            subprocess.run(["pdftotext", "-bbox-layout", pdf, xml], check=True, stderr=subprocess.DEVNULL)
            src = open(xml, encoding="utf-8").read()
        pages = re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', src, re.S)
        w, h, body = pages[pg - 1]
        return [
            (float(a) / float(w), float(b) / float(h), float(c) / float(w), float(d) / float(h), t)
            for a, b, c, d, t in re.findall(
                r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>',
                body,
            )
        ]
    if fitz is not None:
        doc = fitz.open(pdf)
        try:
            page = doc[pg - 1]
            w, h = page.rect.width, page.rect.height
            return [(x0 / w, y0 / h, x1 / w, y1 / h, word) for x0, y0, x1, y1, word, *_ in page.get_text("words")]
        finally:
            doc.close()
    raise SystemExit("缺少 PDF 解析工具：请安装 pymupdf（pip install pymupdf）或 poppler（pdftotext）")


def _list_pages(pdf):
    fitz = _fitz()
    if shutil.which("pdfinfo") and shutil.which("pdftotext"):
        out = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, check=True).stdout
        n = int(re.search(r"Pages:\s+(\d+)", out).group(1))
        for p in range(1, n + 1):
            t = subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), pdf, "-"],
                               capture_output=True, text=True, check=True).stdout
            hits = FIG_RE.findall(t)
            if hits:
                print(f"p{p}: {' '.join(h.strip() for h in hits)}")
        return
    if fitz is not None:
        doc = fitz.open(pdf)
        try:
            for p, page in enumerate(doc, 1):
                hits = FIG_RE.findall(page.get_text("text"))
                if hits:
                    print(f"p{p}: {' '.join(h.strip() for h in hits)}")
        finally:
            doc.close()
        return
    raise SystemExit("缺少 PDF 解析工具：请安装 pymupdf（pip install pymupdf）或 poppler（pdfinfo/pdftotext）")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "pages":
        _list_pages(sys.argv[2])
    elif cmd == "cover":
        pdf, out = sys.argv[2], sys.argv[3]
        im = _render_image(pdf, 1, dpi=150)
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        im.save(out)
        print(f"{out}  {im.width}x{im.height}  ratio={im.width / im.height:.3f}")
    elif cmd == "find":
        pdf, pg, keys = sys.argv[2], int(sys.argv[3]), sys.argv[4:]
        for x0, y0, x1, y1, t in _boxes(pdf, pg):
            if any(k.lower() in t.lower() for k in keys):
                print(f"  {t:28s} x {x0:.3f}-{x1:.3f}  y {y0:.3f}-{y1:.3f}")
    elif cmd == "grid":
        from PIL import ImageDraw
        pdf, pg = sys.argv[2], int(sys.argv[3])
        im = _render_image(pdf, pg, dpi=150)
        sm = im.resize((int(im.width * 0.55), int(im.height * 0.55)))
        d = ImageDraw.Draw(sm)
        for i in range(1, 20):
            x = sm.width * i // 20
            d.line([(x, 0), (x, sm.height)], fill=(255, 0, 0))
            if i % 2 == 0:
                d.text((x + 2, 4), str(i * 5), fill=(255, 0, 0))
            y = sm.height * i // 20
            d.line([(0, y), (sm.width, y)], fill=(0, 120, 255))
            if i % 2 == 0:
                d.text((4, y + 2), str(i * 5), fill=(0, 120, 255))
        out = sys.argv[4] if len(sys.argv) > 4 else os.path.join(tempfile.gettempdir(), f"grid{pg}.png")
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        sm.save(out)
        print(out)
    elif cmd == "crop":
        pdf, pg = sys.argv[2], int(sys.argv[3])
        x0, y0, x1, y1 = (float(v) for v in sys.argv[4:8])
        out = sys.argv[8]
        im = _render_image(pdf, pg, dpi=300)
        W, H = im.size
        c = im.crop((int(W * x0), int(H * y0), int(W * x1), int(H * y1)))
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        c.save(out)
        print(f"{out}  {c.width}x{c.height}  ratio={c.width / c.height:.3f}")
    elif cmd == "join":
        from PIL import Image
        a, b, out = Image.open(sys.argv[2]), Image.open(sys.argv[3]), sys.argv[4]
        h = max(a.height, b.height)
        gap = 36
        A = a.resize((round(a.width * h / a.height), h))
        B = b.resize((round(b.width * h / b.height), h))
        o = Image.new("RGB", (A.width + gap + B.width, h), "white")
        o.paste(A, (0, 0))
        o.paste(B, (A.width + gap, 0))
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        o.save(out)
        print(f"{out}  {o.width}x{o.height}  ratio={o.width / o.height:.3f}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
