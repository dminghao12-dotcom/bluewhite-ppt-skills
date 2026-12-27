"""Run the self-contained Scholar and Academic examples, or create an empty job for new material."""
import argparse
import json
from pathlib import Path
import sys
import subprocess
from zipfile import BadZipFile

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
REPORTS = {
    'paper': '组会文献汇报',
    'defense': '开题或中期答辩',
    'talent': '人才竞选',
    'research': '科研汇报',
}


# The original academic PowerPoint has 73 pages. Preserve its page numbers.
# Alternatives share a purpose, never a coordinate system or sample data.
BLUE_ORIGINALS = (
    ('开场', (1,2,3,4)),
    ('提纲', (5,)),
    ('主图、来源与多组证据', (6,7,10,16,18,20,22,23,24,27,38,46,47)),
    ('两组观察或案例', (8,12,13,21,26,32,33,35,40)),
    ('问题与研究依据', (14,28,29,34,42,49,50)),
    ('并列分类或方案', (9,30,31,41,52)),
    ('方法与机理', (11,15,25,36,37,39,43,51,53,54,55)),
    ('数据与逐项核算', (19,44,48,69)),
    ('候选人和团队', (56,57,58,59,60,61,62,63,64,65)),
    ('进展和下一阶段', (17,45,66,67,68,70)),
    ('致谢', (71,72,73)),
)


def original_guidance(n, catalog):
    """Preserve the meaning of the original page and its actual picture count."""
    from academic_fit import reasons
    from native_plots import STYLE_SLOTS
    for purpose,pages in BLUE_ORIGINALS:
        if n not in pages:
            continue
        def entry(i):
            meta=catalog[i]
            return dict(page=i,layout=meta['name'],use=meta['use'],
                        pictures=len(meta['pictures']),native=meta.get('native',''),
                        plot_slots=list(STYLE_SLOTS['academic'].get(i,())),relations=reasons(i))
        return dict(purpose=purpose,original=n,relations=reasons(n),
                    alternatives=[entry(i) for i in pages if i!=n])
    return None


def source(key, style='scholar'):
    from style_library import style_id
    if key not in REPORTS:
        raise ValueError('请从四种汇报中选择一种')
    root = ASSETS / 'reports'
    if style_id(style) == 'academic':
        root = root / 'academic'
    return root / (key + '.json')


def get_key(topic):
    from blueprint import scholar_outline
    if topic in REPORTS:
        return topic
    title = scholar_outline(topic).splitlines()[0]
    for name, label in REPORTS.items():
        if label == title:
            return name
    raise ValueError('请使用 paper、defense、talent、research 或对应的中文汇报名称。')


def _empty(value):
    """Keep intentional run boundaries, paragraph counts and merged cells."""
    if isinstance(value, list):
        return [_empty(v) for v in value]
    if isinstance(value, dict):
        return {'runs': ['' for _ in value['runs']]}
    return None if value is None else ''


def _new_slide(example):
    # Drafts deliberately contain no borrowed conclusions, person, figures, values,
    # notes or citations. An agent must supply the current user's evidence.
    item = {'page': example['page'], 'notes': '',
            'text': {k:_empty(v) for k,v in example['text'].items()}}
    if 'active' in example:
        # The blue agenda uses the same page with five different highlights.
        item.update(active=example['active'],keep_text=list(example['keep_text']))
    if example.get('tables'):
        item['tables'] = {k:_empty(v) for k,v in example['tables'].items()}
    for k,pic in example.get('images',{}).items():
        fit = pic.get('fit','contain') if isinstance(pic,dict) else 'contain'
        item.setdefault('images',{})[k] = {'file':'', 'fit':fit}
    for k,plot in example.get('plots',{}).items():
        if 'zoom_of' in plot:
            spec = {'zoom_of':plot['zoom_of'],'window':[]}
        else:
            spec = {'kind':plot['kind'], 'x_title':'', 'y_title':'','source':''}
            if 'file' in plot:
                spec.update(file='', x_column='', columns=[])
            else:
                spec.update(x=[],series=[{'name':'','values':[]}])
        item.setdefault('plots',{})[k]=spec
    return item


def brief_template(key,folder,style='auto',original=False):
    from layout_search import SCENES
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    data=dict(title='',style=style,original_only=original,
              slides=[dict(role=r,goal='',images=[],plots=[],tables=[]) for r in ('封面',*SCENES[key],'致谢')])
    (folder/'brief.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('已生成用途草稿 brief.json。按材料合并、删除或添加观点，填写各页实际图表，再用 start --brief 指向该文件并指定新的输出目录。')
    return data


def start(key, folder, pages=None, style='scholar', *, example_order=False):
    if not pages and not example_order:
        return brief_template(key,folder,style)

    from blueprint import scaffold,parse_pages,read_slots
    from style_library import STYLES_INDEX,load_job,open_deck,template_path,style_id
    style=style_id(style)
    sample=load_job(source(key,style))
    catalog=STYLES_INDEX[style]
    available={}
    for slide in sample['slides']:
        available.setdefault(slide['page'],[]).append(slide)
    occurrences={}
    order=parse_pages(pages,style) if pages else [s['page'] for s in sample['slides']]
    if not order:
        raise ValueError('请选至少一个版式')
    draft={'style':style,'title':'','slides':[]}
    guide=[]
    deck=open_deck(template_path(style=style),style)
    for number,n in enumerate(order,1):
        variants=available.get(n,[])
        index=occurrences.get(n,0)
        ref=variants[index % len(variants)] if variants else None
        occurrences[n]=index+1
        root=deck.add_slide(n).root
        slots=read_slots(root,n,style)
        new=scaffold(root,n,style) if ref is None else _new_slide(ref)
        if style=='academic' and n==5 and 'active' in new:
            new['active']=0 if order.count(5)==1 else index%5+1
        draft['slides'].append(new)
        texts={k:{'reference':ref['text'].get(str(k),v['original']) if ref else v['original'],
                  'approx_widths':v['widths']} for k,v in slots['text'].items()}
        figures={k:{'ratio':v['aspect'],'accepts_plot':v.get('plot',False)}
                 for k,v in slots['images'].items() if v['role']=='content'}
        caption={k:rows[0] for k,rows in ref.get('tables',{}).items()} if ref else {}
        guide.append(dict(slide=number, page=n, layout=catalog[n]['name'], use=catalog[n]['use'],
                          example_text=texts, figures=figures, table_headers=caption))
        if style=='academic' and n<=73:
            if ref:
                for image_id,pic in ref.get('images',{}).items():
                    if isinstance(pic,dict) and 'region' in pic:
                        figures[int(image_id)]['detail_note']='按新原图选局部范围。不要沿用示例的裁切坐标。'
            guide[-1]['blue_template']=original_guidance(n,catalog)
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    (folder/'media').mkdir()
    for filename,data in [('content.json',draft),('guide.json',guide)]:
        (folder/filename).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'{REPORTS[key]}　{len(order)} 页填写清单 → {folder/"content.json"}')
    print('guide.json 仅供对照位置。把新图放入 media 目录，按本次材料填写正文、来源和讲稿。')
    return draft


def example(key, folder, render=False, style='scholar'):
    from finish import finish
    from style_library import load_job
    target=Path(folder)/key
    title=REPORTS[key]
    job=load_job(source(key,style))
    target.mkdir(parents=True,exist_ok=True)
    path=target/(title+'.pptx')
    report=finish(source(key,style),path,None,notes=True,no_render=not render)
    if [p['template_page'] for p in report['pages']]!=[s['page'] for s in job['slides']]:
        raise ValueError(f'{title} 的页序和版式与清单不符')
    if not path.with_suffix('.docx').is_file() or (render and not path.with_suffix('.pdf').is_file()):
        raise ValueError(f'{title} 交付文件不全')
    return path


def main():
    cli=argparse.ArgumentParser(description='学者红和学术蓝整稿。先确认用途，再按材料和时长选页。')
    cmds=cli.add_subparsers(dest='mode')
    listing=cmds.add_parser('list',help='列出各类整稿和页数')
    cases=cmds.add_parser('cases',help='按实际材料重选版式，重建首页三份稿和逐页讲稿')
    cases.add_argument('kind',help='paper、defense、talent、中文场合或 all')
    cases.add_argument('-o','--out',type=Path,required=True)
    cases.add_argument('--render',action='store_true',help='同时导出 PDF 和逐页对照')
    demo=cmds.add_parser('demo',help='复现样稿并附讲稿，可选择输出 PDF')
    demo.add_argument('kind',help='中文名称、英文标识或 all')
    demo.add_argument('-o','--out',type=Path,required=True)
    demo.add_argument('--render',action='store_true',help='调用本机 LibreOffice 或 Windows PowerPoint 生成 PDF 和逐页对照')
    create=cmds.add_parser('start',help='新建不含示例内容的可填写清单和图文位置说明')
    create.add_argument('kind')
    create.add_argument('-o','--out',type=Path,required=True)
    plan=create.add_mutually_exclusive_group()
    plan.add_argument('--brief',type=Path,help='逐页用途、读图关系与材料清单，自动检索原页')
    plan.add_argument('--example-order',action='store_true',help='明确要求沿用随包整稿顺序时使用')
    create.add_argument('--preview',action='store_true',help='渲染所选原页和相邻候选的静态对照')
    create.add_argument('--original-only',action='store_true',help='仅用两份原模版本身的页型')
    cmds.add_parser('roles',help='列出两套可按用途查找的版式')
    review=cmds.add_parser('match',help='按现有清单的真实原图与数据复核选页')
    review.add_argument('kind')
    review.add_argument('content',type=Path)
    review.add_argument('--brief',type=Path,help='以同一顺序的逐页材料为准，核对实际图片和数据')
    review.add_argument('-o','--out',type=Path,required=True)
    review.add_argument('--preview',action='store_true')
    plan.add_argument('--pages',help='按本次报告需要调整版式顺序，如 1,34,40,41,17')
    for cmd in (demo,listing):
        cmd.add_argument('--style',default='both' if cmd is listing else 'scholar',
                         help='学者红 / scholar、学术蓝 / academic，或 both 同时选择两套')
    create.add_argument('--style',default=None,help='学者红、学术蓝。材料清单默认比较两套并统一风格。')
    args=cli.parse_args()
    if args.mode is None:
        print('这次要做什么汇报？是组会文献汇报、开题或中期答辩、人才竞选，还是科研汇报？')
        return
    from style_library import STYLES,style_id
    if args.mode=='cases':
        from case_reports import make_cases
        make_cases(args.kind,args.out.resolve(),args.render)
        return
    if args.mode in ('start','match','roles'):
        from layout_search import PURPOSE,review_draft,materialize,show_plan,preference
        if args.mode=='roles':
            for r in PURPOSE:
                print(r,'学者红',','.join(map(str,preference(r,'scholar'))),'学术蓝',','.join(map(str,preference(r,'academic'))))
            return
        kind=get_key(args.kind)
        if args.mode=='match':
            show_plan(review_draft(args.content,kind,args.out,args.preview,args.brief))
        elif args.brief:
            show_plan(materialize(args.brief,args.out,kind,args.style or 'auto',args.original_only,args.preview))
        elif args.pages or args.example_order:
            if args.original_only or args.preview:
                raise ValueError('--original-only 和 --preview 请搭配 --brief。已有稿可用 match --preview。')
            start(kind,args.out,args.pages,args.style or 'scholar',example_order=args.example_order)
        else:
            brief_template(kind,args.out,args.style or 'auto',args.original_only)
        return
    styles=['scholar','academic'] if args.style=='both' else [style_id(args.style)]
    if args.mode=='list':
        for style in styles:
            for k,label in REPORTS.items():
                job=json.loads(source(k,style).read_text(encoding='utf-8'))
                print(STYLES[style]['name'],k,label,job['title'],str(len(job['slides']))+' 页')
        return
    keys=list(REPORTS) if args.kind in ('all','全部') else [get_key(args.kind)]
    jobs=[(style,key,args.out/style if len(styles)>1 else args.out)
          for style in styles for key in keys]
    for style,key,directory in jobs:
        target=directory/key/REPORTS[key]
        if any(target.with_suffix(ext).exists() for ext in ('.pptx','.pdf','.docx')) or (target.parent/(target.name+'-review')).exists():
            raise ValueError('输出目录已有同名文件，请保留原稿并使用新的输出目录。')
    for style,key,directory in jobs:
        print(example(key,directory.resolve(),args.render,style),flush=True)


if __name__=='__main__':
    try:
        main()
    except ImportError as exc:
        sys.exit(f'缺少依赖，先在当前环境运行 python -m pip install -r "{ROOT/"requirements.txt"}"。{exc}')
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,subprocess.SubprocessError,BadZipFile) as exc:
        sys.exit(f'未完成制稿，{exc}')
