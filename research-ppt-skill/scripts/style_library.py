"""Named, fingerprinted slide libraries. Page numbers always refer to the original file."""
from hashlib import sha256
import json
import os
from pathlib import Path

from lxml import etree as ET

from template_package import (A, NS, P, R, TemplatePackage, _bytes, _drop, _file_image,
                              _link, _rels, _rels_path, _xml)
from template_slots import ASSETS, EMBED, file_bytes

DEFAULT = 'academic'
GALLERY = '四种风格版式选择器.html'
LITE_DIGESTS = {}
STYLES = {
    'project': dict(name='结题蓝', aliases=['项目蓝','重点项目结题答辩','项目结题蓝'], color='034A90',
        description='按任务和考核指标对照合同、进展与交付结果。',
        typography='微软雅黑 · 章号 36 pt，章名 32 pt，正文 12–18 pt',
        file='蓝色-重点项目结题答辩.pptx',
        digest='a064b66355318deaccd71ec274c1778171ce78c0befe92c71a2c795fbfab0d16'),
    'scholar': dict(name='学者红', aliases=['长江学者','长江学者红','人才答辩红'], color='A40808',
        description='用分章目录、红签和结论栏串起履历、育人和学术贡献。',
        typography='思源宋体 CN Heavy 封面 88 pt · 思源黑体 CN 章名 32 pt，正文 16–20 pt',
        file='长江学者（神经信号 红色）.pptx',
        digest='737e02aadf3131493c7f46fce5cf4925293936f0c756ca1c8a3b089182c4af37'),
    'journal': dict(name='组会蓝', aliases=['文献蓝','组会文献蓝','组会文献汇报'], color='003F88',
        description='让论文图、方法和逐项解读同页呈现，支持双语标题。',
        typography='微软雅黑 · 圆章号与页题 32 pt，栏题 14–20 pt，密排正文 10–14 pt',
        file='组会文献汇报PPT模板-蓝色.pptx',
        digest='473b4162a24af135bda883ad86832162572f3d7cdfb306bf6764d47e366e99fb'),
    'academic': dict(name='学术蓝', aliases=['原版','学术蓝原版'], color='164690',
        description='沿用原版科研页库，支持方法矩阵、全程曲线和局部放大。',
        typography='微软雅黑 · 常规章号和页题 28 pt，正文 14–16 pt',
        file='学术风ppt模板-蓝色.pptx',
        digest='4261388ae1e11631e37dbc4d814b20ecfac7cfe39cbadcf58d79ce111c415837'),
}
EDITION_DIGESTS = {'project': 'fe5b8e0a3be0a639019322a3d7fd88e396d4dc5b93f8d0cbf344df769493c853',
    'scholar': 'a81851900a840a1cdd49492c4fffedeea56cd5ebaa9b9d5b5fcc8bf7374e4b4c',
    'journal': '2fbf591267085b16d4c5417fed243d354b8d78704da212120d3e22a48c2d676d'}
STYLES_INDEX = {s: {r['page']:r for r in rows} for s, rows in
                json.loads((ASSETS/'style-pages.json').read_text(encoding='utf-8')).items()}
STYLES_INDEX[DEFAULT] = {r['page']:r for r in json.loads(
    (ASSETS/'blueprint-pages.json').read_text(encoding='utf-8'))}


def style_id(raw=DEFAULT):
    for key, info in STYLES.items():
        if raw in (key, info['name'], *info['aliases']):
            return key
    raise ValueError('未知风格，请选学术蓝、结题蓝、学者红或组会蓝')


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
_LAYOUT = {'project':8, 'journal':2}
_BRAND = {
    'project': {1:[30,31,32,33], 20:[30,31,32,33]},
    'scholar': {1:[29], 17:[29]},
    'journal': {2:[2], 3:[15], 4:[42], 5:[24], 6:[6], 7:[23], 8:[7], 9:[6], 11:[6],
                12:[4], 22:[2], 28:[2], 42:[2], 53:[2], 59:[4]},
}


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
    if style in _LAYOUT and logo != 'template':
        name = 'ppt/slideLayouts/slideLayout1.xml'
        layout, rels = _xml(parts[name]), _rels(parts,name)
        _brand(layout, [_LAYOUT[style]], rels, mark)
        parts[name], parts[_rels_path(name)] = _bytes(layout), _bytes(rels)
    for n in STYLES_INDEX[style]:
        name = deck._order[n-1]
        root, rels = _xml(parts[name]), _rels(parts,name)
        # Strip sample descriptions and editor metadata, not the actual figure masks.
        for nv in root.findall('.//p:cNvPr', NS):
            nv.attrib.pop('descr', None)
            nv.attrib.pop('title', None)
            if style == 'journal' and n == 52 and nv.get('id') == '18':
                nv.set('name', '图表标题')
        if style == 'journal' and n == 37:
            # The decorative trapezoid overlaps the last row. Keep the artwork
            # in its original position, but put it behind the editable table.
            tree = root.find('p:cSld/p:spTree', NS)
            table = tree.find('p:graphicFrame',NS)
            band = tree.find('p:grpSp',NS)
            table.addprevious(band)
        if n in _BRAND[style] and logo != 'template':
            _brand(root, _BRAND[style][n], rels, mark)
        parts[name], parts[_rels_path(name)] = _bytes(root), _bytes(rels)
    return deck
