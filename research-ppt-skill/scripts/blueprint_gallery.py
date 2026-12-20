"""由原件预览生成本地版式选择器。加 --styles 生成四套原页的统一入口。"""
import argparse
import base64
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

import pymupdf as fitz

from blueprint import INDEX, scaffold, template_path, density
from template_package import TemplatePackage
from native_plots import SLOTS, STYLE_SLOTS
from style_library import DEFAULT, STYLES, STYLES_INDEX, open_deck, load_job, job_style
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


def render_cards(style, template, pages=None, pdf=None):
    """Resolve only the requested library. Never rely on a render with a different page count."""
    template = template_path(template, style)
    with tempfile.TemporaryDirectory() as tmp:
        if pdf is None:
            office = shutil.which('soffice') or shutil.which('libreoffice')
            if not office and Path('/Applications/LibreOffice.app/Contents/MacOS/soffice').is_file():
                office = '/Applications/LibreOffice.app/Contents/MacOS/soffice'
            if not office:
                raise ValueError('缺少 LibreOffice，请传入原件导出的 PDF 目录')
            profile = (Path(tmp)/'profile').resolve().as_uri()
            subprocess.run([office, '--headless', f'-env:UserInstallation={profile}', '--convert-to',
                            'pdf', '--outdir', tmp, str(template)], check=True, timeout=600)
            pdf = Path(tmp)/(template.stem+'.pdf')
        deck = open_deck(template, style)
        cards = []
        with fitz.open(pdf) as doc:
            if len(doc) != len(deck._order):
                raise ValueError(f'{style} 原件与 PDF 页数不同')
            for n,row in STYLES_INDEX[style].items():
                if pages and n not in pages:
                    continue
                root = deck.add_slide(n).root
                plan = scaffold(root,n,style)
                p = doc[n-1]
                scale = 1056/p.rect.width
                jpg = p.get_pixmap(matrix=fitz.Matrix(scale,scale)).tobytes('jpeg',jpg_quality=86)
                cards.append(dict(**row,plan=plan,plotSlots=STYLE_SLOTS[style].get(n,()),
                                  count=density(root,row['ignore']),image=base64.b64encode(jpg).decode('ascii')))
        return cards


def all_styles(out, pdf_dir=None, examples=None, showcase=None, existing=None):
    reusable = {}
    if existing:
        previous = existing.read_text(encoding='utf-8')
        reusable = {s['id']:s for s in json.JSONDecoder().raw_decode(previous.split('const data=',1)[1])[0]['styles']}
        if any(c.get('mime') == 'image/webp' for s in reusable.values() for c in s['cards']):
            raise ValueError('重建原页时请去掉 --existing，或使用完整包中的高清预览')
    library = []
    for key,meta in STYLES.items():
        if key in reusable:
            deck = open_deck(template_path(style=key),key)
            cards = reusable[key]['cards']
            if [c['page'] for c in cards] != list(STYLES_INDEX[key]):
                raise ValueError('选页器原页顺序与当前索引不符')
            for card in cards:
                n = card['page']
                card.update(STYLES_INDEX[key][n],plan=scaffold(deck.add_slide(n).root,n,key),
                            plotSlots=STYLE_SLOTS[key].get(n,()))
            del deck
        elif key == DEFAULT and (ASSETS.parent/'73页版式选择器.html').exists():
            old = (ASSETS.parent/'73页版式选择器.html').read_text(encoding='utf-8')
            cards = json.JSONDecoder().raw_decode(old.split('const data=',1)[1])[0]['cards']
            # The legacy single-style selector may predate changes to split runs.
            deck = open_deck(template_path(ASSETS/meta['file'],key),key)
            for card in cards:
                n = card['page']
                card['plan'] = scaffold(deck.add_slide(n).root,n,key)
            del deck
        else:
            template = template_path(style=key)
            cards = render_cards(key,template,pdf=pdf_dir/(template.stem+'.pdf') if pdf_dir else None)
        info = {k:meta[k] for k in ('name','description','color','typography')}
        if key in reusable and 'example' in reusable[key]:
            info['example'] = reusable[key]['example']
        if showcase:
            job = load_job(ASSETS/'showcase'/key/'content.json')
            if job_style(job) != key:
                raise ValueError('整稿样例风格与清单不符')
            slides = []
            with fitz.open(showcase/(key+'.pdf')) as doc:
                if len(doc)!=len(job['slides']):
                    raise ValueError(f'{key} 样稿预览页数与清单不符')
                for sample, page in zip(job['slides'],doc):
                    scale = 1360/page.rect.width
                    jpg = page.get_pixmap(matrix=fitz.Matrix(scale,scale)).tobytes('jpeg',jpg_quality=87)
                    slides.append(dict(page=sample['page'],image=base64.b64encode(jpg).decode('ascii')))
            info['showcase'] = dict(title=job['title'],slides=slides)
        if examples:
            # Optional side-by-side teaching examples.
            example_file = 'room-curve.json' if key == DEFAULT else f'room-{key}.json'
            n = json.loads((ASSETS/example_file).read_text(encoding='utf-8'))['slides'][0]['page']
            with fitz.open(examples/(key+'.pdf')) as doc:
                page = doc[0]
                scale = 1600/page.rect.width
                jpg = page.get_pixmap(matrix=fitz.Matrix(scale,scale)).tobytes('jpeg',jpg_quality=92)
                info['example'] = dict(page=n, name=STYLES_INDEX[key][n]['name'],
                                       image=base64.b64encode(jpg).decode('ascii'))
        library.append(dict(id=key, cards=cards, **info))
    html = (ASSETS/'style-gallery.html').read_text(encoding='utf-8')
    data = json.dumps(dict(styles=library), ensure_ascii=False, separators=(',',':'))
    out.parent.mkdir(exist_ok=True, parents=True)
    with out.open('x',encoding='utf-8') as f:
        f.write(html.replace('/*DATA*/null',data.replace('</','<\\/')))
    print(f"{sum(len(s['cards']) for s in library)} 个原页 → {out}")


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('pdf', type=Path, nargs='?', help='原 73 页 PDF，或 --styles 下三个同名 PDF 的目录')
    cli.add_argument('--styles', action='store_true')
    cli.add_argument('--showcase', type=Path, help='四套完整样稿 PDF 目录，按风格英文标识命名')
    cli.add_argument('--existing', type=Path, help='复用先前在本地生成的四套原稿预览，更新填写清单')
    cli.add_argument('--template', type=Path)
    cli.add_argument('--examples', type=Path, help='四个同题教学样例 PDF 的目录，以风格英文标识命名')
    cli.add_argument('-o','--out', type=Path, required=True)
    args = cli.parse_args()
    if args.styles:
        all_styles(args.out,args.pdf,args.examples,args.showcase,args.existing)
    elif args.pdf:
        generate(template_path(args.template),args.pdf,args.out)
    else:
        cli.error('请传入原模板 PDF 或使用 --styles')
