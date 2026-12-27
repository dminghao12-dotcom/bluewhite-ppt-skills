"""Named, fingerprinted slide libraries. Page numbers always refer to the original file."""
from hashlib import sha256
import json
import os
from pathlib import Path

from lxml import etree as ET

from template_package import (A, NS, P, R, TemplatePackage, _bytes, _drop, _file_image,
                              _link, _rels, _rels_path, _xml)
from template_slots import ASSETS, EMBED, file_bytes
import component_pages
from extended_layouts import PRIMARY, RESERVE, DESIGNS, extend_deck

DEFAULT = 'academic'
LITE_DIGESTS = {}
STYLES = {
    'scholar': dict(name='学者红', aliases=['长江学者','长江学者红','人才答辩红'], color='A40808',
        description='红色居中标题与分栏，支持研究进展、文献精读、学术答辩和项目验收。',
        typography='思源宋体 CN Heavy 封面 88 pt · 思源黑体 CN 章名 32 pt，正文 16–20 pt',
        file='长江学者（神经信号 红色）.pptx',
        digest='737e02aadf3131493c7f46fce5cf4925293936f0c756ca1c8a3b089182c4af37'),
    'academic': dict(name='学术蓝', aliases=['原版','学术蓝原版'], color='164690',
        description='蓝白编号标题与数据图，支持研究进展、文献精读、学术答辩和项目验收。',
        typography='微软雅黑 · 常规章号和页题 28 pt，正文 14–16 pt',
        file='学术风ppt模板-蓝色.pptx',
        digest='4261388ae1e11631e37dbc4d814b20ecfac7cfe39cbadcf58d79ce111c415837'),
}
EDITION_DIGESTS = {'scholar': 'a81851900a840a1cdd49492c4fffedeea56cd5ebaa9b9d5b5fcc8bf7374e4b4c'}
STYLES_INDEX = {s: {r['page']:r for r in rows} for s, rows in
                json.loads((ASSETS/'style-pages.json').read_text(encoding='utf-8')).items()}
STYLES_INDEX[DEFAULT] = {r['page']:r for r in json.loads(
    (ASSETS/'blueprint-pages.json').read_text(encoding='utf-8'))}


ORIGINAL_INDEX = {key:dict(rows) for key,rows in STYLES_INDEX.items()}
for key,designs in DESIGNS.items():
    STYLES_INDEX[key].update({n:design.profile(key,n) for n,design in designs.items()})


for key, extra in component_pages.PAGES.items():
    for number, row in extra.items():
        if number in STYLES_INDEX[key]:raise RuntimeError('组件页编号重复')
        donor=STYLES_INDEX[key][row['source_pages'][0]]
        STYLES_INDEX[key][number]=dict(row,ignore=donor['ignore'],decor=donor['decor'])


def featured(style):
    """Hide repeated agenda states and infrequently used layouts by default."""
    return [n for n in STYLES_INDEX[style] if n not in RESERVE.get(style, ())]


def style_id(raw=DEFAULT):
    for key, info in STYLES.items():
        if raw in (key, info['name'], *info['aliases']):
            return key
    raise ValueError('未知风格，请选学者红或学术蓝。')


def _unique_keys(pairs):
    out = {}
    for key,value in pairs:
        if key in out:
            raise ValueError(f'清单中有重复键「{key}」，请合并或改正，避免覆盖前一项')
        out[key] = value
    return out


def validate_job(job):
    if not isinstance(job, dict) or not isinstance(job.get('slides'),list) or not job['slides']:
        raise ValueError('清单须为 JSON 对象，slides 应是非空页面数组')
    if set(job) - {'style','scene','slides','logo','title'}:
        raise ValueError('顶层字段仅支持 style、title、slides、logo')
    if not isinstance(job.get('title',''),str) or not isinstance(job.get('logo',''),(str,type(None))):
        raise ValueError('题名和标识路径应为文字')
    style = job_style(job)
    pages = STYLES_INDEX[style]
    for i,spec in enumerate(job['slides'],1):
        if not isinstance(spec,dict) or type(spec.get('page')) is not int or spec['page'] not in pages:
            raise ValueError(f"第 {i} 页需指定{STYLES[style]['name']}原页码 {min(pages)}–{max(pages)}")
        if not isinstance(spec.get('notes',''),str):
            raise ValueError(f'第 {i} 页的 notes 必须是文字')
    return job


def load_job(path):
    try:
        job = json.loads(Path(path).read_text(encoding='utf-8-sig'),object_pairs_hook=_unique_keys)
    except json.JSONDecodeError as exc:
        raise ValueError(f'清单 JSON 解析失败，请检查第 {exc.lineno} 行第 {exc.colno} 列') from exc
    return validate_job(job)


def job_style(job):
    return style_id(job.get('style', DEFAULT))


def template_path(path=None, style=DEFAULT):
    cfg = STYLES[style]
    filename = cfg['file']
    if style == DEFAULT:
        if not (ASSETS/filename).is_file():
            path = path or os.environ.get('PPT_BLUE_TEMPLATE') or os.environ.get('BLUEWHITE_TEMPLATE')
        options = [ASSETS/filename, Path.cwd()/filename]
    else:
        # Repository and release use the same de-identified native layouts.
        options = [ASSETS/'editions'/(style+'.pptx'), ASSETS/'styles'/filename, ASSETS/filename, Path.cwd()/filename]
    tpl = Path(path).expanduser() if path else next((p for p in options if p.is_file()), options[0])
    if not tpl.is_file():
        raise ValueError(f'未找到 {options[0].name}。请从完整包恢复 {options[0]}，或用 --template 指向指定版本。')
    digest = sha256()
    with tpl.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            digest.update(chunk)
    if digest.hexdigest() not in (cfg['digest'], EDITION_DIGESTS.get(style), LITE_DIGESTS.get(style)):
        raise ValueError(f"{cfg['name']}原件指纹不匹配。请核对风格，或从完整技能包恢复 {options[0].name}。")
    return tpl.resolve()


# IDs in the verified templates only. Decorative vector marks can be groups, not just pictures.
_BRAND = {'scholar': {1:[29], 17:[29]}}


def _brand(root, ids, rels, logo):
    tree = root.find('p:cSld/p:spTree', NS)
    removed = [s for s in tree[2:] if (s.tag in (f'{{{P}}}pic', f'{{{P}}}grpSp')
                  or s[0][0].get('name') == '单位标识区域')
               and int(s[0][0].get('id')) in ids]
    if len(removed) != len(ids):
        raise ValueError('无法定位模板标识，请核对原件')
    if logo:
        part, (iw, ih) = logo
        boxes = []
        for shape in removed:
            tr = shape.find('p:grpSpPr/a:xfrm' if shape.tag == f'{{{P}}}grpSp' else 'p:spPr/a:xfrm', NS)
            off, ext = tr.find('a:off', NS), tr.find('a:ext', NS)
            x, y = int(off.get('x')), int(off.get('y'))
            boxes.append((x, y, x + int(ext.get('cx')), y + int(ext.get('cy'))))
        xx, yy, right, bottom = zip(*boxes)
        w, h = max(right) - min(xx), max(bottom) - min(yy)
        scale = min(w/iw, h/ih)
        cx, cy = round(iw*scale), round(ih*scale)
        pic = ET.SubElement(tree, f'{{{P}}}pic')
        nv = ET.SubElement(pic, f'{{{P}}}nvPicPr')
        ET.SubElement(nv, f'{{{P}}}cNvPr', id=str(ids[0]), name='单位标识')
        ET.SubElement(nv, f'{{{P}}}cNvPicPr')
        ET.SubElement(nv, f'{{{P}}}nvPr')
        fill = ET.SubElement(pic, f'{{{P}}}blipFill')
        rid = _link(rels, 'image', '../'+part.split('/',1)[1])
        ET.SubElement(fill, f'{{{A}}}blip', {EMBED:rid})
        ET.SubElement(ET.SubElement(fill, f'{{{A}}}stretch'), f'{{{A}}}fillRect')
        sp = ET.SubElement(pic, f'{{{P}}}spPr')
        xf = ET.SubElement(sp, f'{{{A}}}xfrm')
        ET.SubElement(xf, f'{{{A}}}off', x=str(min(xx)+(w-cx)//2), y=str(min(yy)+(h-cy)//2))
        ET.SubElement(xf, f'{{{A}}}ext', cx=str(cx), cy=str(cy))
        ET.SubElement(ET.SubElement(sp, f'{{{A}}}prstGeom', prst='rect'), f'{{{A}}}avLst')
    for s in removed:
        _drop(s)


def open_deck(path, style, logo=None, base=None):
    """Normalize only a private in-memory copy, also used by the independent shape check."""
    deck = TemplatePackage(path)
    extend_deck(deck,style)
    component_pages.install(deck,style)
    if style == DEFAULT:
        if logo and logo != 'template':
            blob, ext, _ = file_bytes(logo, base)
            deck.set_logo(blob, ext)
        elif not logo:
            deck.set_logo(None)
        return deck
    mark = None
    if logo and logo != 'template':
        blob, ext, _ = file_bytes(logo, base)
        mark = _file_image(blob, ext)
        deck._images[mark[0]] = blob
    parts = deck._parts
    for n in ORIGINAL_INDEX[style]:
        name = deck._order[n-1]
        root, rels = _xml(parts[name]), _rels(parts,name)
        # Keep the evidence above its caption. The donor arrow touches the first legend.
        if n==9:
            arrow=component_pages._get(root,90)
            arrow.getparent().remove(arrow)
        if n==10:
            component_pages._place(component_pages._get(root,6150),(4.359,5.034,4.304,.836))
            component_pages._place(component_pages._get(root,36),(4.36,5.885,4.30,.358))
        # Strip sample descriptions and editor metadata, not the actual figure masks.
        for nv in root.findall('.//p:cNvPr', NS):
            nv.attrib.pop('descr', None)
            nv.attrib.pop('title', None)
        if n in _BRAND[style] and logo != 'template':
            _brand(root, _BRAND[style][n], rels, mark)
        parts[name], parts[_rels_path(name)] = _bytes(root), _bytes(rels)
    return deck
