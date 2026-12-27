"""按风格选择科研原页，保留原生文字、图表、分组和版式。"""
import argparse
import json
import re
from pathlib import Path
import sys

from template_package import NS
from academic_fit import STRUCTURAL, USES, parse_ratios
from layout_search import PURPOSE, rank_layouts
from scholar_native import recenter
from extended_layouts import DESIGNS, PRIMARY, RESERVE
from style_library import ORIGINAL_INDEX, featured
from native_plots import STYLE_SLOTS, attach
from style_library import DEFAULT, STYLES, STYLES_INDEX, job_style, open_deck, style_id, template_path, load_job, validate_job
from plot_data import resolve_plots
from template_slots import (protect_original_figures, PALETTE, activate, text_plan, frame, objects, paragraphs,
                            paragraph_text, run_details, set_image, set_table, set_text, weighted)

FILENAME, DIGEST = STYLES[DEFAULT]['file'], STYLES[DEFAULT]['digest']
INDEX = ORIGINAL_INDEX[DEFAULT]  # existing academic API
KEEP = {'text':'keep_text', 'images':'keep_images', 'charts':'keep_charts', 'tables':'keep_tables'}
CHART_LAYOUT = {(44, 5):(3, 12), (48, 8):(1, 9), (68, 75):(1, 2), (68, 77):(1, 2), (68, 79):(1, 2)}


def palette(style):
    if style == DEFAULT:
        return PALETTE
    accents = {
        'scholar': ('0563C1',)*5,
    }
    return dict(PALETTE, tx2='44546A', dk2='44546A', accent1=STYLES[style]['color'],
                **{f'accent{i}':v for i,v in enumerate(accents[style],2)})


def density(root, ignore=()):
    slots = objects(root)
    chunks = [paragraph_text(p) for sid, sh in slots['text'].items() if sid not in ignore
              for p in paragraphs(sh.find('p:txBody', NS))]
    chunks += [''.join(t.text or '' for t in el.findall('.//a:t', NS)) for el in slots['tables'].values()]
    return round(sum(weighted(c) for c in chunks))


def read_slots(root, n, style=DEFAULT):
    """只读检查文字框和图片净尺寸。空的 run 属性由原稿段落或母版继承。"""
    profile = STYLES_INDEX[style][n]
    colors = palette(style)
    slots = objects(root)
    result = dict(style=style, page=n, name=profile['name'], use=profile['use'], density=density(root, profile['ignore']))
    for key, shapes in slots.items():
        result[key] = {}
        for sid, sh in shapes.items():
            box = frame(sh)
            record = {'box_in': [round(x, 3) for x in box]}
            if sid in STYLE_SLOTS[style].get(n, ()):
                record['plot'] = True
            if key == 'text':
                if sid in profile['ignore']:
                    continue
                pp = paragraphs(sh.find('p:txBody', NS))
                record.update(original=[paragraph_text(p) for p in pp],
                              widths=[weighted(paragraph_text(p)) for p in pp],
                              runs=[run_details(p, colors) for p in pp])
                body = sh.find('p:txBody/a:bodyPr', NS)
                if body is not None:
                    record['wrap'] = body.get('wrap','square')
                    record['insets_pt'] = [round(int(body.get(key, default))/12700,2) for key,default in
                                           [('lIns',91440),('tIns',45720),('rIns',91440),('bIns',45720)]]
                record['spacing'] = [[(x.tag.split('}')[-1],x.get('val')) for x in
                    p.xpath('./a:pPr/a:lnSpc/*',namespaces=NS)] for p in pp]
            elif key == 'images':
                record.update(role='content' if sid in profile['pictures'] else 'decor',
                              aspect=round(box[2]/box[3], 3),
                              mask=sh.find('p:spPr/a:prstGeom', NS).get('prst') if
                              sh.find('p:spPr/a:prstGeom', NS) is not None else 'custom')
            elif key == 'tables':
                record['cell_runs'] = [[[run_details(p, colors) for p in paragraphs(cell.find('a:txBody',NS))]
                                        for cell in row.findall('a:tc',NS)] for row in sh.findall('.//a:tbl/a:tr',NS)]
                record['merged_continuations'] = [[i,j] for i,row in enumerate(sh.findall('.//a:tbl/a:tr',NS),1)
                    for j,cell in enumerate(row.findall('a:tc',NS),1)
                    if cell.get('vMerge') in ('true','1') or cell.get('hMerge') in ('true','1')]
                record['cells'] = [[''.join(t.text or '' for t in cell.findall('.//a:t', NS))
                                    for cell in row.findall('a:tc', NS)] for row in sh.findall('.//a:tbl/a:tr', NS)]
            else:
                record['series'], record['categories'] = CHART_LAYOUT[n,sid]
            result[key][sid] = record
    return result


def scaffold(root, n, style=DEFAULT):
    source = objects(root)
    colors = palette(style)
    job = {'page':n, 'text':{}, 'notes':''}
    if style == DEFAULT and n == 5:
        job.update(active=1, keep_text=[53,59,65,71,78,81,82])
    meta = STYLES_INDEX[style][n]
    for sid, sh in source['text'].items():
        if sid in job.get('keep_text', []) or sid in meta['ignore']:
            continue
        parts = [text_plan(p, colors) for p in paragraphs(sh.find('p:txBody', NS))]
        job['text'][sid] = parts[0] if len(parts) == 1 else parts
    for sid in meta['pictures']:
        cover = (style == DEFAULT and n == 9)
        job.setdefault('images', {})[sid] = {'file':'', 'fit':'cover' if cover else 'contain'}
    for sid, sh in source['tables'].items():
        rows = []
        for row in sh.findall('.//a:tbl/a:tr', NS):
            cells = []
            for cell in row.findall('a:tc', NS):
                pp = paragraphs(cell.find('a:txBody',NS))
                parts = [text_plan(p,colors) for p in pp]
                cells.append(parts if len(parts)>1 else parts[0] if parts else None)
            rows.append(cells)
        job.setdefault('tables', {})[sid] = rows
    for sid in source['charts']:
        series, count = CHART_LAYOUT[n,sid]
        job.setdefault('charts', {})[sid] = dict(categories=[''] * count,
            series=[{'name':'', 'values':[None]*count} for _ in range(series)])
    return job


def _ids(data, allowed, kind):
    if not isinstance(data, (dict, list)):
        raise ValueError(f'{kind} 的 ID 应为数字')
    result = set()
    for raw in data:
        if re.fullmatch('[1-9][0-9]*', str(raw)) and int(raw) in allowed and int(raw) not in result:
            result.add(int(raw))
        else:
            raise ValueError(f'{kind} 形状 ID {raw} 错误或重复，可用 {sorted(allowed)}')
    return result


def _fill(page, spec, base, messages, style=DEFAULT):
    n = spec['page']
    meta = STYLES_INDEX[style][n]
    slots = objects(page.root)
    unknown = set(spec) - {'page','notes','active','plots','heat',*KEEP,*KEEP.values()}
    if unknown:
        raise ValueError(f'未知字段 {sorted(unknown)}')
    if style == 'scholar' and meta.get('extended') and n != 33:
        labels = {str(k) for k in spec.get('text', {})} | {str(k) for k in spec.get('keep_text', [])}
        if '8' in labels and '7' not in labels:
            raise ValueError('学者红章号 #7 和标题 #8 分开填写。')
    plots = spec.get('plots', {})
    if not isinstance(plots, dict):
        raise ValueError('plots 应按原图框 ID 填写')
    plot_ids = _ids(plots, STYLE_SLOTS[style].get(n, ()), 'plots')
    if 'active' in spec:
        if style != DEFAULT or n != 5:
            raise ValueError('active 只用于学术蓝第 5 页')
        activate(page.root, spec['active'])
    # 模板作者的辅助数字有相应形状和填色，只清掉字，保留背景和几何。
    for sid in meta['ignore']:
        for node in slots['text'][sid].findall('p:txBody//a:t', NS):
            node.text = ''
    protect_original_figures(page.root, style, n, spec.get('images', {}))
    for kind, lookup in slots.items():
        items = spec.get(kind, {})
        kept = spec.get(KEEP[kind], [])
        if not isinstance(items, dict) or not isinstance(kept, list):
            raise ValueError(f'{kind} 应为对象，{KEEP[kind]} 应为 ID 数组')
        ids = _ids(items, lookup, kind)
        retain = _ids(kept, lookup, KEEP[kind])
        skip = set(meta['ignore'] if kind=='text' else meta['decor'] if kind=='images' else [])
        if style != DEFAULT and kind == 'images':
            skip = set(lookup) - set(meta['pictures'])
            if (ids & skip) - set(meta['decor']):
                raise ValueError('标识请通过顶层 logo 指定')
        converted = plot_ids & set(lookup) if kind in ('images', 'charts') else set()
        if converted & (ids | retain):
            raise ValueError(f'图框 {sorted(converted & (ids | retain))} 已在 plots 使用，不能重复填入 {kind} 或保留')
        missing = set(lookup) - ids - retain - skip - converted
        if ids & retain:
            raise ValueError(f'{kind} 同一对象不能既替换又保留：{sorted(ids & retain)}')
        if missing:
            raise ValueError(f'{kind} 缺少 {sorted(missing)}，请提供材料或在 {KEEP[kind]} 逐项确认沿用')
        for raw, value in items.items():
            sid = int(raw)
            sh = lookup[sid]
            label = f'{kind}#{sid}'
            if kind == 'text':
                if sid in skip:
                    raise ValueError(f'{label} 为隐藏辅助文字')
                set_text(sh.find('p:txBody', NS), value, label, messages)
            elif kind == 'images':
                set_image(page, sh, value, base, 0, academic=style==DEFAULT and n<=73)
            elif kind == 'charts':
                page.set_chart(sid, value)
                if n == 68:
                    field = {75:82, 77:85, 79:88}[sid]
                    a, b = value['series'][0]['values']
                    shown = ''.join(slots['text'][field].find('p:txBody', NS).itertext()).strip()
                    if min(a,b)<0 or a+b == 0 or not shown.endswith('%') or abs(float(shown[:-1])-100*a/(a+b)) > 0.50001:
                        raise ValueError(f'饼图 #{sid} 与百分比文字 #{field} 不一致')
            else:
                set_table(sh, value, label, messages)
    if 'heat' in spec:
        from component_pages import apply_heat
        if not isinstance(spec['heat'],dict):raise ValueError('heat 须是表格编号与热力范围的映射')
        apply_heat(page.root,spec,style)
    for raw, data in resolve_plots(plots,base).items():
        sid = int(raw)
        sh = slots['images'].get(sid)
        if sh is None:
            sh = slots['charts'][sid]
        attach(page, n, sid, sh, data, style)
    if style == 'scholar' and meta.get('extended'):
        recenter(page.root)
    if spec.get('notes'):
        page.set_notes(spec['notes'])


def preview_slide(deck, n, style):
    """Show filled, de-identified references. Scaffolds always start from the clean native template."""
    page = deck.add_slide(n)
    design = DESIGNS.get(style, {}).get(n)
    if design:
        _fill(page, design.manifest(style,n), None, [], style)
    elif style in STYLES_INDEX:
        from template_slots import ASSETS
        sample=None
        if style=='scholar' and n<=17:
            sample=load_job(ASSETS/'reports/talent.json')['slides'][n-1]
        elif n in (51,52,90,91) and STYLES_INDEX[style][n].get('extended'):
            bundle=json.loads((ASSETS/'reports/components.json').read_text(encoding='utf-8'))
            sample=next(s for s in bundle[style] if s['page']==n)
        if sample is not None:
            _fill(page, sample, ASSETS, [], style)
    return page


def build(template, job, base, out):
    validate_job(job)
    if Path(out).exists():
        raise ValueError('输出文件已存在，请另取文件名')
    style = job_style(job)
    catalog = STYLES_INDEX[style]
    deck = open_deck(template_path(template, style), style, job.get('logo'), base)
    deck.title = job.get('title') or Path(out).stem
    report = []
    for index, spec in enumerate(job['slides'], 1):
        n = spec.get('page')
        page = deck.add_slide(n)
        orig = density(page.root, catalog[n]['ignore'])
        fit = style=='academic' and n<=73 and n not in STRUCTURAL
        if fit:
            omit=set(catalog[n]['ignore'])|{90,92}
            body_original=density(page.root,omit)
        messages = []
        try:
            _fill(page, spec, base, messages, style)
        except (KeyError, TypeError, ValueError, OSError) as exc:
            raise ValueError(f'第 {index} 页（原版 P{n}）：{exc}') from exc
        current = density(page.root, catalog[n]['ignore'])
        content = catalog[n]['group'] not in ('封面','目录','过渡','致谢','结束页')
        if content and orig and not fit and not 0.75 <= current/orig <= 1.16:
            messages.append(f'总字宽为原稿的 {current/orig:.0%}，请检查信息密度')
        report.append(dict(slide=index, page=n, original=orig, actual=current, messages=messages))
        if fit:
            body_actual=density(page.root,omit)
            report[-1]['body_text']=dict(original=body_original,actual=body_actual,
                       relative=round(body_actual/body_original,4) if body_original else None)
            if body_original and body_actual>body_original*1.16:
                messages.append('正文比原页更密，请检查末行和图注。')
    deck.save(out)
    return report


def candidates(query='', images=None, width=None, style=DEFAULT, include_all=False):
    """Find pages by the evidence on one slide. Never infer a whole deck from its topic."""
    if (images is not None and images < 0) or (width is not None and width < 0):
        raise ValueError('图数和字宽不能为负数')
    terms = query.strip().casefold().split()
    rows = []
    for row in STYLES_INDEX[style].values():
        if not include_all and row['page'] in RESERVE.get(style, ()):
            continue
        if images is not None and len(row['pictures']) != images:
            continue
        names = [row['name'], *row['keywords']]
        text = ' '.join([*names, row['use'], row.get('native',''), row['group']]).casefold()
        if all(token in text for token in terms):
            exact = query.strip() in names
            difference = 0 if width is None else abs(row['width']-width)
            rows.append((not exact, difference, row['page']))
    return [page for _, _, page in sorted(rows)]


def parse_pages(raw, style=DEFAULT):
    """Combine original page IDs, ranges and unambiguous content labels, preserving order."""
    catalog = STYLES_INDEX[style]
    result = []
    for item in re.split('[,，]', raw):
        part = item.strip()
        if re.fullmatch(r'\d+(?:-\d+)?', part):
            x, sep, y = part.partition('-')
            a, b = int(x), int(y) if sep else int(x)
            if not min(catalog) <= a <= b <= max(catalog):
                raise ValueError(f"{STYLES[style]['name']}页码应在 {min(catalog)}–{max(catalog)}，范围请按升序写")
            result.extend(range(a, b+1))
            continue
        if not part:
            raise ValueError('请提供每页要表达的内容或原页号，例如 3,三图对照,技术路线,72')
        matches = candidates(part,style=style,include_all=True)
        exact = [n for n in matches if part in [catalog[n]['name'], *catalog[n]['keywords']]]
        matches = exact or matches
        if not matches:
            raise ValueError(f'没有匹配“{part}”的原页，请用 list 查找版式')
        if len(matches) != 1:
            choices = '、'.join(f"{n} {catalog[n]['name']}" for n in matches)
            raise ValueError(f'“{part}”对应多页，请按图文内容指定页号：{choices}')
        result.append(matches[0])
    return result


def _dump(data, out):
    value = json.dumps(data, ensure_ascii=False, indent=2)
    if out is None:
        print(value)
    else:
        out.parent.mkdir(exist_ok=True, parents=True)
        with out.open('x', encoding='utf-8') as f:
            f.write(value+'\n')


def scholar_outline(kind=''):
    """Read the matching discussion guide. The user's material determines the slide count."""
    guide = (Path(__file__).resolve().parents[1]/'references'/'report-types.md').read_text(encoding='utf-8')
    question = next(line[2:] for line in guide.splitlines() if line.startswith('> '))
    topic = kind.strip()
    if not topic:
        return question
    aliases = {
        '组会文献汇报': ('组会','文献汇报','文献精读','论文组会','组会文献','论文精读'),
        '开题或中期答辩': ('开题','开题报告','开题答辩','中期','中期答辩','中期汇报','开题或中期','开题/中期答辩'),
        '人才竞选': ('人才申报','人才答辩','长江学者答辩','人才项目答辩'),
        '科研汇报': ('科研','研究汇报','科研进展','课题进展','项目结题','科研进展汇报'),
    }
    for title, names in aliases.items():
        if topic == title or topic in names:
            section = guide.split('\n## '+title+'\n',1)[1].split('\n## ',1)[0].strip()
            return title+'\n\n'+section
    return '请说明这次汇报的听众和目标，再按材料安排内容。'+question


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest='command', required=True)
    commands.add_parser('styles', help='显示风格和可用版式')
    outline = commands.add_parser('outline', help='先确认学者红的汇报场合，再查相应的组织方式')
    outline.add_argument('kind', nargs='?', default='', help='组会文献汇报、开题或中期答辩、人才竞选、科研汇报')
    listing = commands.add_parser('list', help='按图文内容、图位和字宽查找原页')
    listing.add_argument('--all',action='store_true',help='包括其他目录状态和备用页')
    listing.add_argument('query', nargs='?', default='', help='例如 技术路线、柱状图、表格')
    listing.add_argument('--images', type=int, help='只显示内容图位数相符的版式，装饰不计')
    listing.add_argument('--width', type=int, help='按与预估文字宽度的接近程度排序')
    listing.add_argument('--plots', type=int, help='指定要在原页容纳的可编辑科研图表数')
    listing.add_argument('--relation',choices=tuple(dict.fromkeys([*USES,*PURPOSE])),help='按要讲的内容和证据关系检索两套版式')
    listing.add_argument('--ratios',help='按顺序列出本页全部图片宽高比，例 16:9,4:3。另需原生图时加 --plots')
    for name in ('inspect','plan','build','sample'):
        p = commands.add_parser(name, help=dict(inspect='查看图位、文字与字号', plan='生成可填写 JSON',
                build='按 JSON 生成新文件', sample='原样抽页比对，不用于正式汇报')[name])
        p.add_argument('--template', type=Path)
        p.add_argument('-o', '--out', type=Path, required=name in ('build','sample'))
        if name == 'build':
            p.add_argument('content', type=Path)
            p.add_argument('--report', type=Path)
        else:
            p.add_argument('pages', help='按内容或页号选页，例如 3,技术路线,三图对照,72，可重复')
    for name in ('list','inspect','plan','sample','build'):
        commands.choices[name].add_argument('--style', help='学者红或学术蓝，也可用英文标识')
    args = cli.parse_args()
    if args.command == 'outline':
        print(scholar_outline(args.kind))
        return
    if args.command == 'styles':
        for style in PRIMARY:
            cfg = STYLES[style]
            try:
                template_path(style=style)
                state = '就绪'
            except ValueError as exc:
                state = str(exc)
            cc = STYLES_INDEX[style]
            label = '推荐'
            print(f"{cfg['name']}  {style}  {label} {len(featured(style))} 种  P{min(cc)}–{max(cc)}  {state}  {cfg['description']}")
        return
    data = load_job(args.content) if args.command == 'build' else {}
    style = style_id(args.style) if args.style else job_style(data)
    if 'style' in data and job_style(data) != style:
        raise ValueError('清单风格与命令行不一致，请核对原页号')
    if args.command == 'build' and style != DEFAULT and 'style' not in data:
        raise ValueError('请先在清单顶层写明 style，避免套错原页')
    catalog = STYLES_INDEX[style]
    if args.command == 'list':
        matched = candidates(args.query, args.images, args.width, style, args.all)
        if args.plots is not None:
            if args.plots < 1:
                raise ValueError('--plots 应为正整数')
            matched = [n for n in matched if len(STYLE_SLOTS[style].get(n,())) >= args.plots]
        placements={}
        if args.relation or args.ratios:
            placements=dict(rank_layouts(matched,args.relation,parse_ratios(args.ratios),args.plots,args.width,style))
            matched=list(placements)
        if not matched:
            raise ValueError('没有符合条件的版式，请调整关键词或拆分页内材料。')
        for n in matched:
            row = catalog[n]
            slots = ','.join(map(str,STYLE_SLOTS[style].get(n,())))
            extra = f'  可绘图 #{slots}' if slots else ''
            if placements.get(n):
                extra+='  按给图顺序填入 '+', '.join('#'+str(i) for i in placements[n])
            print(f"{n:02d}  {row['name']}  {len(row['pictures'])} 图  约 {row['width']} 字宽{extra}  "
                  f"{row.get('native', '')}  {row['use']}")
        return
    template = template_path(args.template,style)
    if args.command in ('build','sample'):
        if args.out.suffix.lower() != '.pptx':
            raise ValueError('输出文件名应以 .pptx 结尾')
        if getattr(args,'report',None) and args.report.resolve() == args.out.resolve():
            raise ValueError('检查报告与 PPTX 不能共用同一路径')
        if args.out.exists() or getattr(args, 'report', None) and args.report.exists():
            raise ValueError('目标文件已存在，请指定新文件名以保留原稿')
        args.out.parent.mkdir(parents=True, exist_ok=True)
    if args.command == 'build':
        report = build(template, data, args.content.resolve().parent, args.out)
        for r in report:
            for msg in r['messages']:
                print(f"  第 {r['slide']} 页（P{r['page']}） {msg}")
        if args.report:
            _dump(report, args.report)
        print(f'{len(report)} 页已生成 → {args.out}')
        return
    seq = parse_pages(args.pages,style)
    deck = open_deck(template,style)
    if args.command == 'sample':
        for n in seq:
            preview_slide(deck,n,style)
        deck.save(args.out)
        print(f'{len(seq)} 页原版样张 → {args.out}')
        return
    if args.command == 'inspect':
        _dump([read_slots(deck.add_slide(n).root,n,style) for n in seq], args.out)
    else:
        plan = dict(title='', slides=[scaffold(deck.add_slide(n).root,n,style) for n in seq])
        if style != DEFAULT:
            plan['style'] = style
        _dump(plan, args.out)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        sys.exit(f'未完成：{exc}')
