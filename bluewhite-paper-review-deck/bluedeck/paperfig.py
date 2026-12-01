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
