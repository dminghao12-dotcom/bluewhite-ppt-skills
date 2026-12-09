#!/usr/bin/env python3
"""tpl.py — reuse slides from a template deck: pick pages, replace text by paragraph, rewrite chart data.

  python tpl.py pick  TEMPLATE.pptx OUT.pptx 133,1,2,7      # keep these template pages (1-based) in this order; repeats allowed
  python tpl.py dump  DECK.pptx [N ...]                      # list every paragraph as  N:idx  text   (and charts)
  python tpl.py fill  DECK.pptx FILL.json                    # {"3": {"12": "new text", "13": ""}, ...}  slide = position in DECK
  python tpl.py blocks DECK.pptx N                         # top-level shapes of page N with x/y/w/h in inches (13.333 x 7.5)
  python tpl.py compose DECK.pptx LIB.pptx SPEC.json       # copy regions from library pages onto deck pages (see compose doc)
  python tpl.py notes DECK.pptx NOTES.json                 # {"3": "speaker notes\nsecond paragraph"}; "" clears
  python tpl.py notes-out ANY.pptx OUT.json                # export speaker notes of any deck (for re-layout jobs)
  python tpl.py check DECK.pptx [--lib LIB.pptx]             # structure check + leftover template copy (auto-compares with library.pptx)
  python tpl.py chart DECK.pptx CHART.json                   # {"3": [{"chart":0, "cats":[...], "series":[[...],[...]]}], ...}
  python tpl.py render DECK.pptx [OUT_DIR]                   # render PDF + page-*.png (LibreOffice, or Windows PowerPoint/WPS COM)

fill rules: the paragraph keeps its first run's formatting; other runs are emptied. "" empties the paragraph.
"a||b" keeps two runs: text before || goes to run 1, after to the LAST run (for big-number + unit pairs like "86"+"%").
"""
import sys, os, json, re, shutil, subprocess, zipfile, tempfile, copy
from lxml import etree

NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart',
      'rel': 'http://schemas.openxmlformats.org/package/2006/relationships'}


def _fwd(p):
    """OOXML part paths always use forward slashes, even when os.sep is '\\' (Windows)."""
    return p.replace('\\', '/')


def unzip(src):
    d = tempfile.mkdtemp(prefix='tpl_')
    with zipfile.ZipFile(src) as z:
        z.extractall(d)
    return d


def rezip(d, out):
    if os.path.exists(out): os.remove(out)
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        ct = os.path.join(d, '[Content_Types].xml')
        z.write(ct, '[Content_Types].xml')
        for root, _, files in os.walk(d):
            for f in files:
                full = os.path.join(root, f); arc = _fwd(os.path.relpath(full, d))
                if arc != '[Content_Types].xml': z.write(full, arc)


def load(path):
    return etree.parse(path, etree.XMLParser(remove_blank_text=False, huge_tree=True))


def save(tree, path):
    tree.write(path, xml_declaration=True, encoding='UTF-8', standalone=True)


def slide_files(d):
    """ordered list of slide part paths (relative to ppt/) as listed in presentation.xml"""
    pres = load(os.path.join(d, 'ppt/presentation.xml'))
    rels = load(os.path.join(d, 'ppt/_rels/presentation.xml.rels'))
    rid2t = {r.get('Id'): r.get('Target') for r in rels.getroot()}
    return [rid2t[s.get('{%s}id' % NS['r'])] for s in pres.getroot().find('p:sldIdLst', NS)], pres, rels


def rels_of(d, part):
    p = os.path.join(d, 'ppt', os.path.dirname(part), '_rels', os.path.basename(part) + '.rels')
    return (load(p), p) if os.path.exists(p) else (None, p)


# ---------------- pick ----------------
def _dup_slide(d, part):
    """duplicate a slide part; charts are deep-copied, media/layout shared, notes dropped. returns new part"""
    ct, ctp = _ct(d)
    part = _fwd(part)
    folder, base = os.path.dirname(part), os.path.basename(part)
    name = _new_name(d, folder, 'slide', '.xml'); new = _fwd(os.path.join(folder, name))
    shutil.copy(os.path.join(d, 'ppt', part), os.path.join(d, 'ppt', new))
    rt, _ = rels_of(d, part)
    copied = {}
    if rt is not None:
        for r in list(rt.getroot()):
            t = r.get('Type', '')
            if t.endswith('/notesSlide'): rt.getroot().remove(r); continue
            if t.endswith('/chart') or t.endswith('/package') or t.endswith('/oleObject'):
                tgt = _fwd(os.path.normpath(os.path.join(folder, r.get('Target'))))
                np_ = _copy_part(d, d, tgt, ct, ct, copied)
                r.set('Target', _fwd(os.path.relpath(np_, folder or '.')))
        save(rt, os.path.join(d, 'ppt', folder, '_rels', name + '.rels'))
    root = ct.getroot(); CTNS = root.nsmap[None]
    o = etree.SubElement(root, '{%s}Override' % CTNS); o.set('PartName', '/ppt/' + new)
    o.set('ContentType', 'application/vnd.openxmlformats-officedocument.presentationml.slide+xml')
    save(ct, ctp)
    return new


def prune(d):
    """remove every part not reachable from the package root rels"""
    reach, stack = set(), ['']
    def rels_path(part):
        return os.path.join(d, os.path.dirname(part), '_rels', os.path.basename(part) + '.rels')
    while stack:
        part = stack.pop()
        rp = rels_path(part)
        if not os.path.exists(rp): continue
        for r in load(rp).getroot():
            if r.get('TargetMode') == 'External': continue
            t = r.get('Target')
            tp = t.lstrip('/') if t.startswith('/') else _fwd(os.path.normpath(os.path.join(os.path.dirname(part), t)))
            if tp not in reach and os.path.exists(os.path.join(d, tp)):
                reach.add(tp); stack.append(tp)
    removed = set()
    for root, _, fs in os.walk(d):
        for f in fs:
            rel = _fwd(os.path.relpath(os.path.join(root, f), d))
            if rel == '[Content_Types].xml' or '/_rels/' in '/' + rel or rel.startswith('_rels/'): continue
            if rel not in reach: os.remove(os.path.join(root, f)); removed.add(rel)
    for root, _, fs in os.walk(d):  # orphan rels
        for f in fs:
            if f.endswith('.rels') and os.path.basename(root) == '_rels':
                owner = _fwd(os.path.relpath(os.path.join(os.path.dirname(root), f[:-5]), d))
                if owner != '.' and not os.path.exists(os.path.join(d, owner)): os.remove(os.path.join(root, f))
    ct, ctp = _ct(d)
    for o in list(ct.getroot()):
        pn = o.get('PartName')
        if pn and pn.lstrip('/') in removed: ct.getroot().remove(o)
    save(ct, ctp)


def pick(src, out, order):
    d = unzip(src)
    files, _, _ = slide_files(d)
    seen, final = set(), []
    for n in order:
        f = files[n - 1]
        if f in seen: f = _dup_slide(d, f)
        seen.add(f); final.append(f)
    pres = load(os.path.join(d, 'ppt/presentation.xml'))
    rels = load(os.path.join(d, 'ppt/_rels/presentation.xml.rels'))
    rroot = rels.getroot()
    t2rid = {r.get('Target'): r.get('Id') for r in rroot}
    lst = pres.getroot().find('p:sldIdLst', NS)
    for s_ in list(lst): lst.remove(s_)
    used = set(); nid = 256
    for f in final:
        rid = t2rid.get(f) or _add_rel(rels, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide', f)
        el = etree.SubElement(lst, '{%s}sldId' % NS['p']); el.set('id', str(nid)); el.set('{%s}id' % NS['r'], rid)
        nid += 1; used.add(rid)
    for r in list(rroot):
        if r.get('Type', '').endswith('/slide') and r.get('Id') not in used: rroot.remove(r)
    for ext in list(pres.getroot().iter('{%s}ext' % NS['p'])):
        if any('sectionLst' in c.tag for c in ext): ext.getparent().remove(ext)
    save(pres, os.path.join(d, 'ppt/presentation.xml')); save(rels, os.path.join(d, 'ppt/_rels/presentation.xml.rels'))
    prune(d)
    rezip(d, out); shutil.rmtree(d)
    print(f'{out}: {len(final)} slides from pages {order}')


def paras(tree):
    """paragraphs in document order (shapes, groups, tables, in z-order)"""
    return [p for p in tree.getroot().iter('{%s}p' % NS['a'])]


def ptext(p):
    return ''.join(t.text or '' for t in p.iter('{%s}t' % NS['a']))


def charts_of(d, part):
    rt, _ = rels_of(d, part)
    if rt is None: return []
    rid2t = {r.get('Id'): r.get('Target') for r in rt.getroot()}
    tree = load(os.path.join(d, 'ppt', part))
    out = []
    for gf in tree.getroot().iter('{%s}chart' % NS['c']):
        t = rid2t.get(gf.get('{%s}id' % NS['r']))
        if t: out.append(_fwd(os.path.normpath(os.path.join(os.path.dirname(part), t))))
    return out


def chart_summary(d, cpart):
    t = load(os.path.join(d, 'ppt', cpart))
    res = []
    for ser in t.getroot().iter('{%s}ser' % NS['c']):
        name = ''.join(x.text for x in ser.findall('.//c:tx//c:v', NS))
        cats = [x.text for x in ser.findall('.//c:cat//c:pt/c:v', NS)]
        vals = [x.text for x in ser.findall('.//c:val//c:pt/c:v', NS)]
        res.append((name, cats, vals))
    kind = [e.tag.split('}')[1] for e in t.getroot().find('.//c:plotArea', NS) if e.tag.endswith('Chart')]
    return kind, res


def dump(deck, which=None):
    d = unzip(deck)
    files, _, _ = slide_files(d)
    for i, f in enumerate(files, 1):
        if which and i not in which: continue
        tree = load(os.path.join(d, 'ppt', f))
        print(f'===== slide {i} ({f})')
        for j, p in enumerate(paras(tree)):
            s = ptext(p)
            if s.strip(): print(f'{i}:{j}\t{s}')
        for k, c in enumerate(charts_of(d, f)):
            kind, ser = chart_summary(d, c)
            print(f'  [chart {k}] {"/".join(kind)}  {c}')
            for name, cats, vals in ser:
                print(f'     series "{name}"  cats={cats}  vals={vals}')
    shutil.rmtree(d)


# ---------------- fill ----------------
def set_para(p, text):
    runs = p.findall('a:r', NS)
    if not runs:
        flds = p.findall('a:fld', NS)
        runs = flds
    if not runs: return
    parts = text.split('||') if '||' in text else [text]
    for r in runs:
        t = r.find('a:t', NS)
        if t is not None: t.text = ''
    def put(r, s):
        t = r.find('a:t', NS)
        t.text = s
        if s != s.strip(): t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    put(runs[0], parts[0])
    if len(parts) > 1 and len(runs) > 1: put(runs[-1], parts[1])
    elif len(parts) > 1: put(runs[0], parts[0] + parts[1])
    # remove emptied runs to avoid stray formatting, keep first & last-used
    for r in runs[1:]:
        t = r.find('a:t', NS)
        if t is not None and not t.text and not (len(parts) > 1 and r is runs[-1]): p.remove(r)


def _w(s):
    return sum(2 if ord(ch) > 0x2E80 else 1 for ch in s)


def fill(deck, spec):
    warn = []
    d = unzip(deck)
    files, _, _ = slide_files(d)
    for sn, m in spec.items():
        f = files[int(sn) - 1]; path = os.path.join(d, 'ppt', f)
        tree = load(path); ps = paras(tree)
        for idx, text in m.items():
            pa = ps[int(idx)]; old = ptext(pa).strip(); new = text.replace('||', '').strip()
            if old and _w(old) > 4:
                szs = [int(r.get('sz')) for r in pa.iter('{%s}rPr' % NS['a']) if r.get('sz')]
                big = (max(szs) if szs else 0) >= 2000 or '--' in old
                if _w(new) > _w(old) * (1.0 if big else 1.15):
                    tag = '[大字/页眉,优先检查]' if big else '[正文,渲染确认]'
                    warn.append(f'  {sn}:{idx} {tag} 宽{_w(new)}>{_w(old)}  "{old[:18]}" -> "{new[:18]}"')
            set_para(ps[int(idx)], text)
        save(tree, path)
    rezip(d, deck); shutil.rmtree(d)
    print('filled', deck)
    if warn:
        big_cnt = sum(1 for w in warn if '[大字/页眉' in w)
        print(f'WIDTH WARNINGS: 共 {len(warn)} 处超宽（其中大字/页眉 {big_cnt} 处必须缩短；正文请在渲染图确认）:')
        print('\n'.join(warn))


# ---------------- chart ----------------
def col_letter(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s


def set_cache(ref_el, values, numeric):
    """rewrite c:numCache / c:strCache under ref_el"""
    cache = ref_el.find('c:numCache', NS) if numeric else ref_el.find('c:strCache', NS)
    if cache is None:
        cache = ref_el.find('c:numCache', NS) or ref_el.find('c:strCache', NS)
    if cache is None: return
    for pt in cache.findall('c:pt', NS): cache.remove(pt)
    cnt = cache.find('c:ptCount', NS)
    if cnt is not None: cnt.set('val', str(len(values)))
    for i, v in enumerate(values):
        pt = etree.SubElement(cache, '{%s}pt' % NS['c']); pt.set('idx', str(i))
        etree.SubElement(pt, '{%s}v' % NS['c']).text = str(v)
    ext = cache.find('c:extLst', NS)
    if ext is not None: cache.remove(ext); cache.append(ext)


def shift_ref(f, n):
    """Sheet1!$B$2:$B$13 -> end row adjusted to n points"""
    m = re.match(r"^(.*!)\$?([A-Z]+)\$?(\d+)(?::\$?([A-Z]+)\$?(\d+))?$", f)
    if not m: return f, None
    sh, c1, r1, c2, r2 = m.groups(); r1 = int(r1)
    if c2 is None: return f, (sh, c1, r1, c1, r1)
    if c1 == c2:  # vertical
        return f"{sh}${c1}${r1}:${c2}${r1 + n - 1}", (sh, c1, r1, c2, r1 + n - 1)
    # horizontal
    ci = sum((ord(ch) - 64) * 26 ** k for k, ch in enumerate(reversed(c1)))
    c2n = col_letter(ci + n - 1)
    return f"{sh}${c1}${r1}:${c2n}${r1}", (sh, c1, r1, c2n, r1)


def chart(deck, spec):
    try:
        import openpyxl
    except ImportError:
        openpyxl = None
    d = unzip(deck)
    files, _, _ = slide_files(d)
    for sn, lst in spec.items():
        f = files[int(sn) - 1]
        cps = charts_of(d, f)
        for item in lst:
            cpart = cps[item['chart']]; path = os.path.join(d, 'ppt', cpart)
            tree = load(path); root = tree.getroot()
            cats = item.get('cats'); series = item.get('series', []); names = item.get('names')
            writes = []
            for si, ser in enumerate(root.iter('{%s}ser' % NS['c'])):
                if si >= len(series): continue
                vals = series[si]
                if names and si < len(names):
                    tx = ser.find('c:tx/c:strRef', NS)
                    if tx is not None:
                        set_cache(tx, [names[si]], False)
                        ff = tx.find('c:f', NS)
                        if ff is not None:
                            _, cell = shift_ref(ff.text, 1); writes.append((cell, [names[si]]))
                for tag, data in (('cat', cats), ('val', vals)):
                    if data is None: continue
                    el = ser.find(f'c:{tag}', NS)
                    if el is None: continue
                    ref = el.find('c:numRef', NS)
                    numeric = ref is not None
                    if ref is None: ref = el.find('c:strRef', NS)
                    if ref is None:  # literal
                        lit = el.find('c:numLit', NS) or el.find('c:strLit', NS)
                        if lit is not None:
                            for pt in lit.findall('c:pt', NS): lit.remove(pt)
                            lit.find('c:ptCount', NS).set('val', str(len(data)))
                            for i, v in enumerate(data):
                                pt = etree.SubElement(lit, '{%s}pt' % NS['c']); pt.set('idx', str(i))
                                etree.SubElement(pt, '{%s}v' % NS['c']).text = str(v)
                        continue
                    ff = ref.find('c:f', NS)
                    if ff is not None:
                        ff.text, cell = shift_ref(ff.text, len(data)); writes.append((cell, data))
                    set_cache(ref, data, numeric and tag == 'val')
            save(tree, path)
            # embedded workbook
            rt, _ = rels_of(d, cpart)
            if openpyxl and rt is not None:
                for r in rt.getroot():
                    if r.get('Target', '').endswith('.xlsx'):
                        xp = os.path.normpath(os.path.join(d, 'ppt', os.path.dirname(cpart), r.get('Target')))
                        try:
                            wb = openpyxl.load_workbook(xp)
                            for cell, data in writes:
                                if not cell: continue
                                sh, c1, r1, c2, r2 = cell
                                ws = wb[sh.rstrip('!').strip("'")] if sh.rstrip('!').strip("'") in wb.sheetnames else wb.active
                                for i, v in enumerate(data):
                                    if c1 == c2: ws[f'{c1}{r1 + i}'] = v
                                    else:
                                        ci = sum((ord(ch) - 64) * 26 ** k for k, ch in enumerate(reversed(c1)))
                                        ws[f'{col_letter(ci + i)}{r1}'] = v
                            wb.save(xp)
                        except Exception as e:
                            print('  (workbook not updated:', e, ')')
    rezip(d, deck); shutil.rmtree(d)
    print('charts updated', deck)


# ---------------- blocks / compose ----------------
EMU = 914400
TOP = ('sp', 'grpSp', 'graphicFrame', 'pic', 'cxnSp')


def bbox(el):
    tag = el.tag.split('}')[1]
    x = None
    if tag == 'grpSp': x = el.find('p:grpSpPr/a:xfrm', NS)
    elif tag == 'graphicFrame': x = el.find('p:xfrm', NS)
    else: x = el.find('p:spPr/a:xfrm', NS)
    if x is None: return None
    off, ext = x.find('a:off', NS), x.find('a:ext', NS)
    if off is None or ext is None: return None
    return [int(off.get('x')) / EMU, int(off.get('y')) / EMU, int(ext.get('cx')) / EMU, int(ext.get('cy')) / EMU], off, ext


def top_shapes(tree):
    tree_el = tree.getroot().find('.//p:cSld/p:spTree', NS)
    return tree_el, [c for c in tree_el if c.tag.split('}')[1] in TOP]


def inside(b, r):
    cx, cy = b[0] + b[2] / 2, b[1] + b[3] / 2
    return r[0] <= cx <= r[0] + r[2] and r[1] <= cy <= r[1] + r[3]


def blocks(deck, n):
    d = unzip(deck)
    files, _, _ = slide_files(d)
    tree = load(os.path.join(d, 'ppt', files[n - 1]))
    _, shapes = top_shapes(tree)
    for i, el in enumerate(shapes):
        bb = bbox(el)
        if not bb: continue
        b = bb[0]
        txt = ''.join(t.text or '' for t in el.iter('{%s}t' % NS['a'])).replace('\n', ' ')[:40]
        kind = el.tag.split('}')[1]
        if kind == 'graphicFrame' and el.find('.//c:chart', NS) is not None: kind = 'chart'
        print(f'{i:3d} {kind:12s} x={b[0]:5.2f} y={b[1]:5.2f} w={b[2]:5.2f} h={b[3]:5.2f}  {txt}')
    shutil.rmtree(d)


def _ct(d):
    p = os.path.join(d, '[Content_Types].xml'); return load(p), p


def _new_name(d, folder, stem, ext):
    i = 1
    while os.path.exists(os.path.join(d, 'ppt', folder, f'{stem}{i}{ext}')): i += 1
    return f'{stem}{i}{ext}'


def _add_rel(rels_tree, rtype, target):
    root = rels_tree.getroot()
    ids = {r.get('Id') for r in root}
    i = 1
    while f'rIdc{i}' in ids: i += 1
    el = etree.SubElement(root, '{http://schemas.openxmlformats.org/package/2006/relationships}Relationship')
    el.set('Id', f'rIdc{i}'); el.set('Type', rtype); el.set('Target', _fwd(target))
    return f'rIdc{i}'


def _copy_part(src_d, dst_d, src_part, ct_src, ct_dst, copied):
    """copy a part (path relative to ppt/) and, recursively, its rels. returns new part path relative to ppt/"""
    src_part = _fwd(src_part)
    key = src_part
    if key in copied: return copied[key]
    folder, base = os.path.dirname(src_part), os.path.basename(src_part)
    stem = re.sub(r'\d+$', '', os.path.splitext(base)[0]); ext = os.path.splitext(base)[1]
    os.makedirs(os.path.join(dst_d, 'ppt', folder), exist_ok=True)
    with open(os.path.join(src_d, 'ppt', src_part), 'rb') as fp:
        src_bytes = fp.read()
    if folder == 'media':  # reuse identical media
        same = os.path.join(dst_d, 'ppt', src_part)
        if os.path.exists(same):
            with open(same, 'rb') as fp:
                if fp.read() == src_bytes:
                    copied[key] = src_part; return src_part
    new = _fwd(os.path.join(folder, _new_name(dst_d, folder, stem + ('c' if folder != 'media' else 'c'), ext)))
    with open(os.path.join(dst_d, 'ppt', new), 'wb') as fp:
        fp.write(src_bytes)
    copied[key] = new
    # content type
    ct_root = ct_dst.getroot(); CTNS = ct_root.nsmap[None]
    over = [o for o in ct_src.getroot() if o.get('PartName') == '/ppt/' + src_part]
    if over:
        o = etree.SubElement(ct_root, '{%s}Override' % CTNS); o.set('PartName', '/ppt/' + new); o.set('ContentType', over[0].get('ContentType'))
    else:
        e = ext.lstrip('.').lower()
        if not any(x.get('Extension', '').lower() == e for x in ct_root if x.tag.endswith('Default')):
            src_def = [x for x in ct_src.getroot() if x.tag.endswith('Default') and x.get('Extension', '').lower() == e]
            if src_def:
                o = etree.Element('{%s}Default' % CTNS); o.set('Extension', e); o.set('ContentType', src_def[0].get('ContentType')); ct_root.insert(0, o)
    # nested rels
    srels = os.path.join(src_d, 'ppt', folder, '_rels', base + '.rels')
    if os.path.exists(srels):
        rt = load(srels)
        for r in rt.getroot():
            if r.get('TargetMode') == 'External': continue
            tgt = _fwd(os.path.normpath(os.path.join(folder, r.get('Target'))))
            nt = _copy_part(src_d, dst_d, tgt, ct_src, ct_dst, copied)
            r.set('Target', _fwd(os.path.relpath(nt, folder or '.')))
        os.makedirs(os.path.join(dst_d, 'ppt', folder, '_rels'), exist_ok=True)
        save(rt, os.path.join(dst_d, 'ppt', folder, '_rels', os.path.basename(new) + '.rels'))
    return new


def compose(deck, lib, spec):
    """spec: {"<slide in DECK>": {"clear": [[x,y,w,h], ...], "blocks": [{"from": L, "region": [x,y,w,h], "to": [x,y], "scale": 1}]}}"""
    d = unzip(deck); L = unzip(lib)
    files, _, _ = slide_files(d); lfiles, _, _ = slide_files(L)
    ct_dst, ct_path = _ct(d); ct_src, _ = _ct(L)
    RNS = NS['r']
    for sn, job in spec.items():
        part = files[int(sn) - 1]; path = os.path.join(d, 'ppt', part)
        tree = load(path); spTree, shapes = top_shapes(tree)
        rels_tree, rels_path = rels_of(d, part)
        for reg in job.get('clear', []):
            for el in shapes:
                bb = bbox(el)
                if bb and inside(bb[0], reg): spTree.remove(el)
        maxid = max([int(e.get('id')) for e in tree.getroot().iter() if e.tag.endswith('}cNvPr') and e.get('id', '').isdigit()] + [1])
        copied = {}
        for blk in job.get('blocks', []):
            spart = lfiles[blk['from'] - 1]
            stree = load(os.path.join(L, 'ppt', spart)); _, sshapes = top_shapes(stree)
            srels, _ = rels_of(L, spart)
            rid2 = {r.get('Id'): r for r in srels.getroot()} if srels is not None else {}
            reg = blk['region']; to = blk.get('to', reg[:2]); sc = blk.get('scale', 1.0)
            for el in sshapes:
                bb = bbox(el)
                if not bb or not inside(bb[0], reg): continue
                new = copy.deepcopy(el)
                nb = bbox(new); b, off, ext = nb
                off.set('x', str(int((to[0] + (b[0] - reg[0]) * sc) * EMU))); off.set('y', str(int((to[1] + (b[1] - reg[1]) * sc) * EMU)))
                if sc != 1.0: ext.set('cx', str(int(b[2] * sc * EMU))); ext.set('cy', str(int(b[3] * sc * EMU)))
                for e in new.iter():
                    if e.tag.endswith('}cNvPr'): maxid += 1; e.set('id', str(maxid))
                    for an in list(e.attrib):
                        if an.startswith('{%s}' % RNS):
                            r = rid2.get(e.get(an))
                            if r is None or r.get('TargetMode') == 'External' or r.get('Type', '').endswith('/slide'):
                                if an.endswith('}id') and e.tag.endswith('hlinkClick'): e.getparent().remove(e) if e.getparent() is not None else None
                                continue
                            tgt = _fwd(os.path.normpath(os.path.join(os.path.dirname(spart), r.get('Target'))))
                            np_ = _copy_part(L, d, tgt, ct_src, ct_dst, copied)
                            e.set(an, _add_rel(rels_tree, r.get('Type'), _fwd(os.path.relpath(np_, os.path.dirname(part) or '.'))))
                spTree.append(new)
        save(tree, path); save(rels_tree, rels_path)
    save(ct_dst, ct_path)
    rezip(d, deck); shutil.rmtree(d); shutil.rmtree(L)
    print('composed', deck)


# ---------------- notes ----------------
NOTES_XML = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
 '<p:notes xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
 '<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
 '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>'
 '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/>'
 '<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="zh-CN"/></a:p></p:txBody></p:sp>'
 '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/'


def notes(deck, spec):
    """spec: {"<slide>": "notes text (\\n = new paragraph)"}; "" clears"""
    d = unzip(deck)
    files, _, prels = slide_files(d)
    master = [r.get('Target') for r in prels.getroot() if r.get('Type', '').endswith('/notesMaster')]
    ct, ctp = _ct(d)
    for sn, text in spec.items():
        part = files[int(sn) - 1]
        rt, rp = rels_of(d, part)
        if rt is None:
            rt = etree.ElementTree(etree.fromstring(b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>'))
        npart = None
        for r in rt.getroot():
            if r.get('Type', '').endswith('/notesSlide'):
                npart = _fwd(os.path.normpath(os.path.join(os.path.dirname(part), r.get('Target'))))
        if npart is None:
            if not master: print('  no notesMaster; skip slide', sn); continue
            os.makedirs(os.path.join(d, 'ppt/notesSlides/_rels'), exist_ok=True)
            npart = 'notesSlides/' + _new_name(d, 'notesSlides', 'notesSlide', '.xml')
            with open(os.path.join(d, 'ppt', npart), 'w', encoding='utf-8') as fp:
                fp.write(NOTES_XML)
            nr = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                  f'<Relationship Id="rId1" Type="{REL}notesMaster" Target="../{_fwd(master[0])}"/>'
                  f'<Relationship Id="rId2" Type="{REL}slide" Target="../{_fwd(part)}"/></Relationships>')
            with open(os.path.join(d, 'ppt/notesSlides/_rels', os.path.basename(npart) + '.rels'), 'w', encoding='utf-8') as fp:
                fp.write(nr)
            _add_rel(rt, REL + 'notesSlide', '../' + npart)
            os.makedirs(os.path.dirname(rp), exist_ok=True); save(rt, rp)
            root = ct.getroot(); o = etree.SubElement(root, '{%s}Override' % root.nsmap[None])
            o.set('PartName', '/ppt/' + npart); o.set('ContentType', 'application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml')
        npath = os.path.join(d, 'ppt', npart); nt = load(npath)
        body = None
        for sp in nt.getroot().iter('{%s}sp' % NS['p']):
            ph = sp.find('.//p:nvPr/p:ph', NS)
            if ph is not None and ph.get('type') == 'body': body = sp.find('p:txBody', NS)
        if body is None: print('  no notes body; skip slide', sn); continue
        for p_ in body.findall('a:p', NS): body.remove(p_)
        for line in (text.split('\n') if text else ['']):
            p_ = etree.SubElement(body, '{%s}p' % NS['a'])
            if line:
                r_ = etree.SubElement(p_, '{%s}r' % NS['a']); rpr = etree.SubElement(r_, '{%s}rPr' % NS['a']); rpr.set('lang', 'zh-CN')
                etree.SubElement(r_, '{%s}t' % NS['a']).text = line
        save(nt, npath)
    save(ct, ctp)
    rezip(d, deck); shutil.rmtree(d)
    print('notes set', deck)



def notes_out(deck, out):
    """export speaker notes of any deck: {"1": "text", ...}"""
    d = unzip(deck)
    files, _, _ = slide_files(d)
    res = {}
    for i, part in enumerate(files, 1):
        rt, _ = rels_of(d, part); text = ''
        if rt is not None:
            for r in rt.getroot():
                if r.get('Type', '').endswith('/notesSlide'):
                    nt = load(os.path.normpath(os.path.join(d, 'ppt', os.path.dirname(part), r.get('Target'))))
                    for sp in nt.getroot().iter('{%s}sp' % NS['p']):
                        ph = sp.find('.//p:nvPr/p:ph', NS)
                        if ph is not None and ph.get('type') == 'body':
                            text = '\n'.join(ptext(p_) for p_ in sp.iter('{%s}p' % NS['a'])).strip()
        res[str(i)] = text
    shutil.rmtree(d)
    with open(out, 'w', encoding='utf-8') as fp:
        json.dump(res, fp, ensure_ascii=False, indent=1)
    print(f'{out}: notes of {len(res)} slides')


# ---------------- check ----------------
SAMPLE_WORDS = ['康小熙', '青阳', '新零售事业部', '清北大学', '特斯拉', '蔚来', '理想L9', '小鹏', '比亚迪', '输入关键信息', 'Brand marketing',
                '生鲜物流岗', '招聘完成率', '3F女装', '星导购', '青阳PPT', 'Qing', '户外穿搭', '高端健身房', '狼性文化', '旧衣回收',
                '生鲜品类', '618大促', 'KIP整体达成', 'STPE  01', '总结报告--']

GENERIC_KEEP = {
    '工作汇报', '述职报告', '年度总结', '年终总结', '年中总结', '汇报目录', '个人简介',
    '回顾总结', '亮点呈现', '复盘不足', '工作计划', '其它附加', '其他附加',
    '感谢聆听', '谢谢观看', '工作成果展示', '核心目标与整体规划', '核心数据分析',
    'WORK REPORT', 'CONTENTS', 'ANNUAL', 'KPI达成率',
}


def _norm_txt(s):
    return re.sub(r'[\u200b\ufeff\xa0\s]+', ' ', s).strip()


def _find_library(lib=None):
    if lib and os.path.exists(lib):
        return lib
    here = os.path.dirname(os.path.abspath(__file__))
    for cand in (os.path.join(here, '..', 'assets', 'library.pptx'),
                 os.path.join(os.getcwd(), 'assets', 'library.pptx'),
                 os.path.join(os.getcwd(), 'blue-report-ppt', 'assets', 'library.pptx')):
        if os.path.exists(cand):
            return os.path.abspath(cand)
    return None


def _library_phrases(lib_path):
    """Collect template-specific phrases (>=6 chars) from library.pptx for exact leftover detection."""
    ld = unzip(lib_path)
    phrases = set()
    try:
        lfiles, _, _ = slide_files(ld)
        for lf in lfiles:
            tree = load(os.path.join(ld, 'ppt', lf))
            for p in paras(tree):
                s = _norm_txt(ptext(p))
                if len(s) >= 6 and s not in GENERIC_KEEP and not re.fullmatch(r'[\d.,+%$¥€\-\s/:：年月日万亿千百元个项人台次↑↓▲▼]+', s):
                    phrases.add(s)
    finally:
        shutil.rmtree(ld)
    return phrases


def check(deck, lib=None):
    errs = []
    d = unzip(deck)
    ct, _ = _ct(d)
    raw_over = [o.get('PartName') for o in ct.getroot() if o.get('PartName')]
    for pn in raw_over:
        if '\\' in pn: errs.append(f'backslash in content type PartName: {pn}')
    over = {pn.lstrip('/') for pn in raw_over}
    defs = {o.get('Extension', '').lower() for o in ct.getroot() if o.tag.endswith('Default')}
    for root, _, fs in os.walk(d):
        for f in fs:
            full = os.path.join(root, f); rel = _fwd(os.path.relpath(full, d))
            if f.endswith('.xml') or f.endswith('.rels'):
                try: load(full)
                except Exception as e: errs.append(f'bad xml {rel}: {e}')
            if rel != '[Content_Types].xml' and not rel.endswith('.rels') and rel not in over and f.rsplit('.', 1)[-1].lower() not in defs:
                errs.append(f'no content type: {rel}')
            if f.endswith('.rels'):
                owner_dir = os.path.dirname(os.path.dirname(rel))
                for r in load(full).getroot():
                    if r.get('TargetMode') == 'External': continue
                    t = r.get('Target')
                    if '\\' in t: errs.append(f'backslash in rel target {t} (from {rel})')
                    tp = _fwd(t).lstrip('/') if t.startswith('/') else _fwd(os.path.normpath(os.path.join(owner_dir, t)))
                    if not os.path.exists(os.path.join(d, tp)): errs.append(f'missing target {tp} (from {rel})')
    for o in over:
        if not os.path.exists(os.path.join(d, o)): errs.append(f'override without part: {o}')

    lib_path = _find_library(lib)
    lib_phrases = _library_phrases(lib_path) if lib_path else set()

    files, _, _ = slide_files(d)
    left = []
    for i, f in enumerate(files, 1):
        tree = load(os.path.join(d, 'ppt', f))
        seen_slide = set()
        for p in paras(tree):
            raw = ptext(p)
            norm = _norm_txt(raw)
            if not norm: continue
            if '||' in raw:
                errs.append(f'slide {i}: leftover "||" delimiter in "{norm[:24]}"')
            for w in SAMPLE_WORDS:
                if w in norm and w not in seen_slide:
                    left.append(f'slide {i}: "{w}"'); seen_slide.add(w)
            if lib_phrases and norm in lib_phrases and norm not in seen_slide:
                left.append(f'slide {i}: [未替换原模板文案] "{norm[:32]}"'); seen_slide.add(norm)
    shutil.rmtree(d)
    print(f'{deck}: {len(files)} slides' + (f' (compared against {os.path.basename(lib_path)})' if lib_path else ''))
    print('structure: OK' if not errs else 'STRUCTURE ERRORS:\n  ' + '\n  '.join(errs[:30]))
    print('sample copy: none left' if not left else f'LEFTOVER SAMPLE COPY ({len(left)} items):\n  ' + '\n  '.join(left[:30]))
    if errs:
        sys.exit(1)


# ---------------- render ----------------
def _find_soffice():
    office = shutil.which('soffice') or shutil.which('libreoffice')
    if office:
        return office
    for cand in ('/Applications/LibreOffice.app/Contents/MacOS/soffice',
                 r'C:\Program Files\LibreOffice\program\soffice.exe',
                 r'C:\Program Files (x86)\LibreOffice\program\soffice.exe'):
        if os.path.exists(cand):
            return cand
    return None


def _render_com(src, out_dir, stem, width=1600):
    try:
        import win32com.client
    except ImportError:
        sys.exit('缺少 pywin32：python -m pip install pywin32；或安装 LibreOffice + poppler 渲染')
    app = win32com.client.DispatchEx('PowerPoint.Application')
    deck = None
    try:
        deck = app.Presentations.Open(src, ReadOnly=True, Untitled=False, WithWindow=False)
        count = deck.Slides.Count
        if not count:
            sys.exit(f'{os.path.basename(src)} 里没有幻灯片')
        sw, sh = deck.PageSetup.SlideWidth, deck.PageSetup.SlideHeight
        height = round(width * sh / sw) if sw and sh else round(width * 9 / 16)
        pad = len(str(count))
        for i in range(1, count + 1):
            deck.Slides(i).Export(os.path.join(out_dir, f'page-{i:0{pad}d}.png'), 'PNG', width, height)
        try:
            deck.SaveAs(os.path.join(out_dir, f'{stem}.pdf'), 32)  # ppSaveAsPDF
        except Exception as exc:  # PDF 失败不影响逐页 PNG 自检
            print(f'⚠ PDF 导出失败（逐页 PNG 已生成）：{exc}', file=sys.stderr)
    finally:
        if deck is not None:
            try:
                deck.Close()
            except Exception:
                pass
        try:
            app.Quit()
        except Exception:
            pass
    return count


def render(deck, out_dir=None):
    """render deck to PDF + per-slide PNGs using LibreOffice, falling back to Windows PowerPoint/WPS COM"""
    src = os.path.abspath(deck)
    if not os.path.exists(src):
        sys.exit(f'找不到文件：{src}')
    stem = os.path.splitext(os.path.basename(src))[0]
    out_dir = os.path.abspath(out_dir) if out_dir else os.path.join(os.path.dirname(src), 'preview')
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        if re.match(r'^page-\d+\.(png|jpg|jpeg)$', f):
            os.remove(os.path.join(out_dir, f))

    office = _find_soffice()
    pdftoppm = shutil.which('pdftoppm')
    fitz = None
    if office and not pdftoppm:
        try:
            import fitz as _fitz
            fitz = _fitz
        except ImportError:
            pass

    if office and (pdftoppm or fitz):
        subprocess.run([office, '--headless', '--convert-to', 'pdf', '--outdir', out_dir, src],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pdf = os.path.join(out_dir, f'{stem}.pdf')
        if pdftoppm:
            subprocess.run([pdftoppm, '-r', '100', '-png', pdf, os.path.join(out_dir, 'page')], check=True)
            count = len([f for f in os.listdir(out_dir) if re.match(r'^page-\d+\.png$', f)])
        else:
            doc = fitz.open(pdf)
            count = len(doc)
            pad = len(str(count))
            for i, page in enumerate(doc, 1):
                page.get_pixmap(dpi=100).save(os.path.join(out_dir, f'page-{i:0{pad}d}.png'))
            doc.close()
        engine = 'LibreOffice'
    elif sys.platform == 'win32':
        print('未找到 soffice/pdftoppm，改用 PowerPoint/WPS COM 渲染', file=sys.stderr)
        count = _render_com(src, out_dir, stem)
        engine = 'PowerPoint/WPS COM'
    else:
        sys.exit('未找到 soffice / pdftoppm；非 Windows 环境请安装 LibreOffice 与 poppler（或 pymupdf）')

    print(f'{out_dir}: {count} pages rendered ({engine})')


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'pick': pick(sys.argv[2], sys.argv[3], [int(x) for x in sys.argv[4].split(',')])
    elif cmd == 'dump': dump(sys.argv[2], set(int(x) for x in sys.argv[3:]) or None)
    elif cmd == 'fill': fill(sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8')))
    elif cmd == 'blocks': blocks(sys.argv[2], int(sys.argv[3]))
    elif cmd == 'compose': compose(sys.argv[2], sys.argv[3], json.load(open(sys.argv[4], encoding='utf-8')))
    elif cmd == 'notes': notes(sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8')))
    elif cmd == 'notes-out': notes_out(sys.argv[2], sys.argv[3])
    elif cmd == 'check':
        lib_arg = sys.argv[4] if len(sys.argv) > 4 and sys.argv[3] == '--lib' else (sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '--lib' else None)
        check(sys.argv[2], lib_arg)
    elif cmd == 'chart': chart(sys.argv[2], json.load(open(sys.argv[3], encoding='utf-8')))
    elif cmd == 'render': render(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else: sys.exit(__doc__)
