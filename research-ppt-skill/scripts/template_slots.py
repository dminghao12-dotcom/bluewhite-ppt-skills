"""读写原模板的对象槽。形状、段落、原有文字片段均原位保留。"""
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import re
import unicodedata

from lxml import etree as ET
from PIL import Image

from template_package import NS, A, P, R

EMU = 914400
ASSETS = Path(__file__).resolve().parent.parent / 'assets'
EMBED = f'{{{R}}}embed'
# 只用于检查和建议，不作为输出颜色。输出继承 slideMaster1 / theme1 的原生引用。
PALETTE = {'tx1': '000000', 'dk1': '000000', 'bg1': 'FFFFFF', 'lt1': 'FFFFFF',
           'black': '000000', 'white': 'FFFFFF', 'bg2': 'E7E6E6', 'tx2': '2D3847',
           'accent1': '164690', 'accent2': '45ABF9', 'accent3': 'F4FAFF',
           'accent4': '00AA65', 'accent5': 'D8F8E6', 'accent6': 'F4FAFF'}


def paragraph_text(p):
    return ''.join(t.text or '' for t in p.findall('a:r/a:t', NS))


def paragraphs(body):
    return [p for p in body.findall('a:p', NS) if paragraph_text(p).strip()]


def weighted(text):
    return round(sum(1 if unicodedata.east_asian_width(c) in 'FW' else 0.53
                     for c in text if c not in '\r\n'), 2)


def objects(root):
    """同一文件可在多处被裁成不同部分。用每页唯一的形状 ID 寻址。"""
    result = {k: {} for k in ('text', 'images', 'charts', 'tables')}
    for shape in root.xpath('.//p:sp|.//p:pic|.//p:graphicFrame', namespaces=NS):
        sid = int(shape[0].find('p:cNvPr', NS).get('id'))
        body = shape.find('p:txBody', NS)
        if body is not None and paragraphs(body):
            result['text'][sid] = shape
        if shape.find('p:blipFill/a:blip', NS) is not None or shape.find('p:spPr/a:blipFill/a:blip', NS) is not None:
            result['images'][sid] = shape
        if shape.find('.//c:chart', NS) is not None:
            result['charts'][sid] = shape
        if shape.find('.//a:tbl', NS) is not None:
            result['tables'][sid] = shape
    return result


def _coords(xfrm, name, axes):
    node = xfrm.find('a:'+name, NS)
    return tuple(int(node.get(k)) for k in axes)


def frame(shape):
    """原图的实际外框尺寸，含多层分组缩放。裁切在旋转前的局部坐标中计算。"""
    xf = shape.find('p:spPr/a:xfrm', NS)
    if xf is None:
        xf = shape.find('p:xfrm', NS)
    if xf is None:
        raise ValueError(f'形状 {shape[0][0].get("id")} 无独立坐标')
    x, y = _coords(xf, 'off', ('x', 'y'))
    w, h = _coords(xf, 'ext', ('cx', 'cy'))
    for group in shape.iterancestors(f'{{{P}}}grpSp'):
        g = group.find('p:grpSpPr/a:xfrm', NS)
        if g is None:
            continue
        gx, gy = _coords(g, 'off', ('x', 'y'))
        gw, gh = _coords(g, 'ext', ('cx', 'cy'))
        ox, oy = _coords(g, 'chOff', ('x', 'y'))
        ow, oh = _coords(g, 'chExt', ('cx', 'cy'))
        sx, sy = (gw/ow if ow else 1), (gh/oh if oh else 1)
        x, y, w, h = gx+(x-ox)*sx, gy+(y-oy)*sy, w*sx, h*sy
    return tuple(n / EMU for n in (x, y, w, h))


def run_details(p, palette=None):
    """Read direct and inherited text styles. Keep their XML unchanged for authoring."""
    result = []
    body = p.getparent()
    level = int(p.find('a:pPr', NS).get('lvl', '0')) + 1 if p.find('a:pPr', NS) is not None else 1
    defaults = [p.find('a:pPr/a:defRPr', NS),
                body.find(f'a:lstStyle/a:lvl{level}pPr/a:defRPr', NS),
                body.find('a:lstStyle/a:defPPr/a:defRPr', NS)]
    line = 1
    for r in p:
        if r.tag == f'{{{A}}}br':
            line += 1
        if r.tag != f'{{{A}}}r':
            continue
        props = [pr for pr in [r.find('a:rPr',NS), *defaults] if pr is not None]

        def prop(key, default=None):
            return next((pr.get(key) for pr in props if key in pr.attrib), default)

        def element(path):
            return next((el for pr in props for el in pr.findall(path, NS)), None)

        color = element('a:solidFill/*')
        if color is None:
            color = body.getparent().find('p:style/a:fontRef/*', NS)
        token = color.get('val') if color is not None else 'tx1'
        colors = palette or PALETTE
        fmt = dict(text=r.findtext('a:t', '', NS), pt=int(prop('sz',1800))/100,
                   bold=prop('b','0'), color=colors.get(token, token), line=line)
        highlight = element('a:highlight/*')
        if highlight is not None:
            fmt['highlight'] = colors.get(highlight.get('val'),highlight.get('val'))
        if color is not None and len(color):
            fmt['transforms'] = [{ET.QName(c).localname:c.get('val')} for c in color]
        for face in ('ea', 'latin'):
            el = element('a:'+face)
            fmt[face] = el.get('typeface') if el is not None else None
        result.append(fmt)
    return result


def text_plan(p, palette=None):
    group = run_details(p, palette)
    attrs = {(r['color'], r['bold'], r['pt'], r['ea'], r['line'], r.get('highlight'), str(r.get('transforms')))
             for r in group if r['text'].strip()}
    return {'runs':['' for _ in group]} if len(attrs)>1 else ''


def _distribute(parts, new):
    """零散的编辑痕迹与多语言片段仍然保留。颜色边界有语义时应用显式 runs。"""
    if ''.join(parts) == new:
        return parts
    if len(parts) == 1:
        return [new]
    # 例：蓝色“方法” + 蓝色冒号 + 黑色正文。按新冒号保留原分色。
    for i, part in enumerate(parts[:-1]):
        if part.endswith(('：', ':')):
            sep = re.search('[：:]', new)
            if sep:
                prefix = new[:sep.end()]
                if part in ('：', ':') and i:
                    left = _distribute(parts[:i], prefix[:-1]) + [prefix[-1]]
                else:
                    left = _proportional(parts[:i+1], prefix)
                return left + _distribute(parts[i+1:], new[sep.end():])
    return _proportional(parts, new)


def _proportional(parts, new):
    total = sum(map(len, parts)) or 1
    offsets, count = [0], 0
    for part in parts[:-1]:
        count += len(part)
        offsets.append(round(len(new)*count/total))
    offsets.append(len(new))
    return [new[a:b] for a, b in zip(offsets, offsets[1:])]


def set_text(body, value, where, warnings):
    pp = paragraphs(body)
    values = value if isinstance(value, list) else value.split('\n') if isinstance(value, str) else [value]
    if len(pp) != len(values):
        raise ValueError(f'{where} 需要 {len(pp)} 个非空段落，收到 {len(values)} 个')
    for i, (p, v) in enumerate(zip(pp, values), 1):
        nodes = p.findall('a:r/a:t', NS)
        orig = [t.text or '' for t in nodes]
        if isinstance(v, dict) and set(v)=={'runs'} and isinstance(v.get('runs'), list):
            parts = v['runs']
            if len(parts) != len(orig):
                raise ValueError(f'{where} 第{i}段应提供 {len(orig)} 个 runs')
        elif isinstance(v, str):
            parts = _distribute(orig, v)
        else:
            raise ValueError(f'{where} 需要纯文本、分段数组或 runs')
        if any(not isinstance(s, str) or '\n' in s or '\r' in s for s in parts):
            raise ValueError(f'{where} 每一段请用单行字符串')
        new, old = ''.join(parts), ''.join(orig)
        if not new.strip() or re.search(r'X{3,}|待填|待补|此处输入|占位符', new, re.I):
            raise ValueError(f'{where} 为空或尚有模板占位，请换页或填入正式内容')
        if weighted(new) > max(weighted(old)*1.15, weighted(old)+2):
            warnings.append(f'{where} 第{i}段约{weighted(new):g}字宽，原文{weighted(old):g}，检查断行')
        for node, part in zip(nodes, parts):
            node.text = part


def set_table(shape, rows, where, warnings):
    cells = [r.findall('a:tc', NS) for r in shape.findall('.//a:tbl/a:tr', NS)]
    if not isinstance(rows, list) or len(rows) != len(cells):
        raise ValueError(f'{where} 表格应有 {len(cells)} 行（含表头）')
    for i, (row, vals) in enumerate(zip(cells, rows), 1):
        if not isinstance(vals, list) or len(vals) != len(row):
            raise ValueError(f'{where} 第{i}行应有 {len(row)} 列')
        for j, (cell, value) in enumerate(zip(row, vals), 1):
            body = cell.find('a:txBody', NS)
            if not paragraphs(body):
                if value in ('', None):
                    continue
                if cell.get('hMerge') in ('1','true') or cell.get('vMerge') in ('1','true'):
                    raise ValueError(f'{where} 合并单元格{i},{j}应留空，仅填写左上角')
                seed_empty_cell(body)
            set_text(body, value, f'{where} 单元格{i},{j}', warnings)


def seed_empty_cell(body):
    # An empty budget entry has an endParaRPr rather than a run. Inherit its exact style.
    p = body.find('a:p', NS)
    end = p.find('a:endParaRPr', NS)
    r = ET.Element(f'{{{A}}}r')
    if end is not None:
        run_style = deepcopy(end)
        run_style.tag = f'{{{A}}}rPr'
        r.append(run_style)
        end.addprevious(r)
    else:
        p.append(r)
    ET.SubElement(r, f'{{{A}}}t').text = '0.00'


def file_bytes(path, base):
    if not isinstance(path, str) or not path:
        raise ValueError('请提供 PNG 或 JPEG 文件路径')
    p = (ASSETS / path[2:]) if path.startswith('@/') else base / path
    blob = p.read_bytes()
    with Image.open(BytesIO(blob)) as im:
        if im.format not in ('PNG', 'JPEG'):
            raise ValueError(f'{p.name} 请先转为 PNG 或 JPEG')
        ext = 'jpg' if im.format == 'JPEG' else 'png'
        ratio = im.width/im.height
        im.verify()
    return blob, ext, ratio


def picture_fill(shape):
    fill = shape.find('p:blipFill', NS)
    return fill if fill is not None else shape.find('p:spPr/a:blipFill', NS)


def image_for_slot(shape, spec, base, *, academic=False):
    """Respect the original rounded picture mask even on viewers ignoring its negative crop."""
    if isinstance(spec,str):
        spec={'file':spec}
    blob,ext,ratio=file_bytes(spec['file'],base)
    geom=shape.find('p:spPr/a:prstGeom',NS)
    if (not academic or spec.get('fit','contain')!='contain' or
            geom is None or geom.get('prst')!='roundRect' or shape.tag!=f'{{{P}}}pic'):
        return blob,ext,ratio
    _,_,w,h=frame(shape)
    target=w/h
    if abs(ratio/target-1)<0.025:
        return blob,ext,ratio
    # Keep source bytes on disk. Embed the original pixels in a transparent
    # viewport of the frame's ratio. No changes to group transforms or strokes.
    with Image.open(BytesIO(blob)) as src:
        size=max(src.width,round(src.height*target)),max(src.height,round(src.width/target))
        if size[0]*size[1]>32_000_000:
            raise ValueError('原图与圆角图框比例相差过大，请换匹配的原页。')
        image=Image.new('RGBA',size)
        image.paste(src.convert('RGBA'),((size[0]-src.width)//2,(size[1]-src.height)//2))
        stream=BytesIO()
        image.save(stream,format='PNG')
        return stream.getvalue(),'png',target


def detail_rect(shape, region, ratio):
    """Place an explicitly selected region into an original rectangular PPT picture.
    Keep the entire source inside the package. Expand the window if needed to
    avoid changing the figure's aspect ratio, never drop part of the selection.
    """
    from math import isfinite
    geom=shape.find('p:spPr/a:prstGeom',NS)
    if shape.tag!=f'{{{P}}}pic' or geom is None or geom.get('prst')!='rect':
        raise ValueError('局部放大请使用矩形原图框。')
    if (not isinstance(region,list) or len(region)!=4 or
            not all(type(v) in (int,float) and 0<=v<=1 and isfinite(v) for v in region)):
        raise ValueError('region 须为归一化的左、上、右、下四个坐标，范围 0 至 1。')
    l,t,r,b=region
    if r<=l or b<=t:
        raise ValueError('region 需要有效的宽和高。')
    _,_,w,h=frame(shape)
    box_aspect=w/h/ratio
    width=max(r-l,(b-t)*box_aspect)
    height=width/box_aspect
    if min(width,height)<.0001 or max(width,height)>1.000001:
        raise ValueError('选区与原图框比例不符，请调整选区或改用其他矩形框。')
    x=max(0,min(1-width,(l+r-width)/2))
    y=max(0,min(1-height,(t+b-height)/2))
    return {side:str(max(0,round(value*100000))) for side,value in
            zip(('l','t','r','b'),(x,y,1-x-width,1-y-height))}


def set_image(page, shape, spec, base, reserve_bottom=0, *, academic=False):
    if isinstance(spec, str):
        spec = {'file':spec}
    if not isinstance(spec,dict) or not spec.get('file'):
        raise ValueError(f'图片 #{shape[0][0].get("id")} 请填写 PNG 或 JPEG 的 file 路径')
    if set(spec)-{'file','fit','alt','region'} or not isinstance(spec.get('alt',''),str):
        raise ValueError('图片仅支持 file、fit、alt 和 region')
    fit = spec.get('fit', 'contain')
    if fit not in ('cover', 'contain'):
        raise ValueError('图片 fit 应为 contain（完整）或 cover（居中裁切）')
    blob, ext, ratio = image_for_slot(shape, spec, base, academic=academic)
    region=None
    if 'region' in spec:
        if fit!='contain' or reserve_bottom:
            raise ValueError('局部放大不能和自动裁切或底部遮挡同时使用。')
        region=detail_rect(shape,spec['region'],ratio)
    fill = picture_fill(shape)
    blip = fill.find('a:blip', NS)
    rid = page.replace_image(blip.get(EMBED), blob, ext)
    # a14:imgLayer、旧的色调/裁切及高分辨率源引用均属于上一张图。只重置图片填充。
    for child in list(fill):
        fill.remove(child)
    ET.SubElement(fill, f'{{{A}}}blip', {EMBED: rid})
    _, _, w, h = frame(shape)
    scale = ratio / (w / h)
    crop = ET.SubElement(fill, f'{{{A}}}srcRect')
    # 负裁切扩展画布，保留原图和坐标轴。遮罩形状和组坐标均不改。
    if fit == 'cover':
        sides, amount = (('l','r'), 1-1/scale) if scale > 1 else (('t','b'), 1-scale)
    else:
        sides, amount = (('t','b'), 1-scale) if scale > 1 else (('l','r'), 1-1/scale)
    stretch = ET.SubElement(fill, f'{{{A}}}stretch')
    rect = ET.SubElement(stretch, f'{{{A}}}fillRect')
    # 第 35、39 页使用 p:sp 的图片填充，LibreOffice 对它忽略 srcRect。
    # 将源图裁切比例换算到目标框坐标，保留覆在原形状上的完整图像。
    shape_fill = shape.tag == f'{{{P}}}sp'
    attr = rect if shape_fill else crop
    offset = -amount / (1-amount) if shape_fill else amount
    for key in sides:
        attr.set(key, str(round(offset*50000)))
    if reserve_bottom and fit=='contain' and not shape_fill:
        # The paper's original image extended through the blue rule. Fit new content
        # in the visible portion without changing the picture object or hiding evidence.
        ih = min(w/ratio,h-reserve_bottom)
        iw = ih*ratio
        dx,dy = (w-iw)/2,(h-reserve_bottom-ih)/2
        for key,gap in [('l',dx/iw),('r',dx/iw),('t',dy/ih),('b',(dy+reserve_bottom)/ih)]:
            crop.set(key,str(round(-100000*gap)))
    if region is not None:
        crop.attrib.clear()
        crop.attrib.update(region)
    nv = shape[0].find('p:cNvPr', NS)
    nv.attrib.pop('descr', None)
    nv.attrib.pop('title', None)
    if spec.get('alt'):
        nv.set('descr', spec['alt'])


def activate(root, section):
    """复用原稿目录的高亮样式。只交换样式，不交换文字、位置和形状 ID。"""
    if type(section) is not int or not 0 <= section <= 5:
        raise ValueError('原稿第 5 页目录 active 取 0–5，0 为全章总览')
    if section == 1:
        return
    shape = {int(s[0][0].get('id')): s for s in root.xpath('.//p:sp|.//p:cxnSp', namespaces=NS)}
    # 右侧分组依次为背景、分隔线、文字、编号。
    def swap_nodes(a, b, path):
        old, new = a.find(path, NS), b.find(path, NS)
        if old is None or new is None:
            raise ValueError('目录结构不匹配，请使用原版模板')
        old.getparent().replace(old, deepcopy(new))
        new.getparent().replace(new, old)
    states=(49,55,61,67,74)
    if section==0:
        # The original blue tab can also cover all five sections at once.
        for dest in states[1:]:
            for offset in (3,4):
                path='p:txBody/a:p/a:r/a:rPr'
                el=shape[dest+offset].find(path,NS)
                el.getparent().replace(el,deepcopy(shape[49+offset].find(path,NS)))
            for offset in (0,2):
                el=shape[dest+offset].find('p:spPr',NS)
                base=deepcopy(shape[49+offset].find('p:spPr',NS))
                base.replace(base.find('a:xfrm',NS),deepcopy(el.find('a:xfrm',NS)))
                el.getparent().replace(el,base)
        return
    dest = states[section-1]
    for offset in (3, 4):
        swap_nodes(shape[49+offset], shape[dest+offset], 'p:txBody/a:p/a:r/a:rPr')
    for offset in (0, 2):
        left, right = shape[49+offset], shape[dest+offset]
        swap_nodes(left, right, 'p:spPr')
        swap_nodes(left, right, 'p:spPr/a:xfrm')


# User images stop above the existing caption fills. Heights are in slide inches.
CAPTION_EDGE={25:{5:5.59},41:{27:5.47,30:5.47,33:5.47},67:{2:4.40,3:6.56}}


def protect_original_figures(root, style, number, images):
    """The blue source has an arrow over the sample flow and overlapping caption bands."""
    if style != 'academic' or number not in (*CAPTION_EDGE,19) or not images:
        return
    slots = objects(root)['images']
    ids = {int(k) for k in images}
    if number == 19 and 31 in ids:
        arrow = slots[31].getparent().find("p:sp/p:nvSpPr/p:cNvPr[@id='32']", NS)
        if arrow is not None:
            sh = arrow.getparent().getparent()
            sh.getparent().remove(sh)
    for sid,edge in CAPTION_EDGE.get(number,{}).items():
        if sid in ids:
            xf = slots[sid].find('p:spPr/a:xfrm',NS)
            top = int(xf.find('a:off',NS).get('y'))
            xf.find('a:ext',NS).set('cy',str(round(edge*EMU)-top))
