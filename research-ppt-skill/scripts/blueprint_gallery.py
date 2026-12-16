"""将原件导出的 73 页 PDF 制作成离线版式选择器，预览和 JSON 均在本地。"""
import argparse
import base64
import json
from pathlib import Path

import fitz

from blueprint import INDEX, scaffold, template_path, density
from template_package import TemplatePackage
from native_plots import SLOTS
from template_slots import ASSETS


def generate(template, pdf, outfile):
    deck = TemplatePackage(template)
    with fitz.open(pdf) as doc:
        if len(doc) != len(INDEX):
            raise ValueError('请用 73 页模板本身导出的预览 PDF')
        cards = []
        for n, row in INDEX.items():
            slide = deck.add_slide(n)
            plan = scaffold(slide.root, n)
            p = doc[n-1]
            m = fitz.Matrix(960 / p.rect.width, 960 / p.rect.width)
            jpg = p.get_pixmap(matrix=m).tobytes('jpeg', jpg_quality=86)
            cards.append(dict(**row, plan=plan, plotSlots=SLOTS.get(n,()), count=density(slide.root,row['ignore']),
                              image=base64.b64encode(jpg).decode('ascii')))
    write_gallery(cards, outfile)


def write_gallery(cards, outfile):
    data = json.dumps(dict(cards=cards), ensure_ascii=False, separators=(',',':'))
    html = (ASSETS/'blueprint-gallery.html').read_text(encoding='utf-8')
    outfile.parent.mkdir(exist_ok=True, parents=True)
    with outfile.open('x', encoding='utf-8') as out:
        out.write(html.replace('/*DATA*/null', data.replace('</','<\\/')))
    print(f'{len(cards)} 页离线版式库 → {outfile}')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('pdf', type=Path)
    cli.add_argument('--template', type=Path)
    cli.add_argument('-o','--out', type=Path, required=True)
    args = cli.parse_args()
    generate(template_path(args.template),args.pdf,args.out)
