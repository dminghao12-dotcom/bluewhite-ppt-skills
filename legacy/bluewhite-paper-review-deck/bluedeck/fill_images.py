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
