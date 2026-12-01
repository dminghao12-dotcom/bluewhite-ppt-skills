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
