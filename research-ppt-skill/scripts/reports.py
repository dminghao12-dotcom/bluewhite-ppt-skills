"""Run the four self-contained Scholar examples, or create an empty job for new material."""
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


def source(key):
    if key not in REPORTS:
        raise ValueError('请从四种汇报中选择一种')
    return ASSETS / 'reports' / (key + '.json')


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


def start(key, folder, pages=None):
    from blueprint import scaffold,parse_pages,read_slots
    from style_library import STYLES_INDEX,load_job,open_deck,template_path
    sample=load_job(source(key))
    catalog=STYLES_INDEX['scholar']
    available={s['page']:s for s in sample['slides']}
    order=parse_pages(pages,'scholar') if pages else [s['page'] for s in sample['slides']]
    if not order:
        raise ValueError('请选至少一个版式')
    draft={'style':'scholar','title':'','slides':[]}
    guide=[]
    deck=open_deck(template_path(style='scholar'),'scholar')
    for number,n in enumerate(order,1):
        ref=available.get(n)
        root=deck.add_slide(n).root
        slots=read_slots(root,n,'scholar')
        new=scaffold(root,n,'scholar') if ref is None else _new_slide(ref)
        draft['slides'].append(new)
        texts={k:{'reference':ref['text'].get(str(k),v['original']) if ref else v['original'],
                  'approx_widths':v['widths']} for k,v in slots['text'].items()}
        figures={k:{'ratio':v['aspect'],'accepts_plot':v.get('plot',False)}
                 for k,v in slots['images'].items() if v['role']=='content'}
        caption={k:rows[0] for k,rows in ref.get('tables',{}).items()} if ref else {}
        guide.append(dict(slide=number, page=n, layout=catalog[n]['name'], use=catalog[n]['use'],
                          example_text=texts, figures=figures, table_headers=caption))
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    (folder/'media').mkdir()
    for filename,data in [('content.json',draft),('guide.json',guide)]:
        (folder/filename).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'{REPORTS[key]}　{len(order)} 页填写清单 → {folder/"content.json"}')
    print('guide.json 仅供对照位置。把新图放入 media 目录，按本次材料填写正文、来源和讲稿。')
    return draft


def example(key, folder, render=False):
    from finish import finish
    from style_library import load_job
    target=Path(folder)/key
    title=REPORTS[key]
    job=load_job(source(key))
    target.mkdir(parents=True,exist_ok=True)
    path=target/(title+'.pptx')
    report=finish(source(key),path,None,notes=True,no_render=not render)
    if [p['template_page'] for p in report['pages']]!=[s['page'] for s in job['slides']]:
        raise ValueError(f'{title} 的页序和版式与清单不符')
    if not path.with_suffix('.docx').is_file() or (render and not path.with_suffix('.pdf').is_file()):
        raise ValueError(f'{title} 交付文件不全')
    return path


def main():
    cli=argparse.ArgumentParser(description='学者红整稿。先确认用途，再按材料和时长选页。')
    cmds=cli.add_subparsers(dest='mode')
    cmds.add_parser('list',help='列出四份可复现的整稿')
    demo=cmds.add_parser('demo',help='复现样稿并附讲稿，可选择输出 PDF')
    demo.add_argument('kind',help='中文名称、英文标识或 all')
    demo.add_argument('-o','--out',type=Path,required=True)
    demo.add_argument('--render',action='store_true',help='调用本机 LibreOffice 或 Windows PowerPoint 生成 PDF 和逐页对照')
    create=cmds.add_parser('start',help='新建不含示例内容的可填写清单和图文位置说明')
    create.add_argument('kind')
    create.add_argument('-o','--out',type=Path,required=True)
    create.add_argument('--pages',help='按本次报告需要调整版式顺序，如 1,34,40,41,17')
    args=cli.parse_args()
    if args.mode in (None,'list'):
        if args.mode is None:
            print('这次要做什么汇报？是组会文献汇报、开题或中期答辩、人才竞选，还是科研汇报？')
            return
        for k,label in REPORTS.items():
            job=json.loads(source(k).read_text(encoding='utf-8'))
            print(k,label,job['title'],str(len(job['slides']))+' 页')
        return
    if args.mode=='start':
        start(get_key(args.kind),args.out,args.pages)
        return
    keys=list(REPORTS) if args.kind in ('all','全部') else [get_key(args.kind)]
    for key in keys:
        target=args.out/key/REPORTS[key]
        if any(target.with_suffix(ext).exists() for ext in ('.pptx','.pdf','.docx')) or (target.parent/(target.name+'-review')).exists():
            raise ValueError('输出目录已有同名文件，请保留原稿并使用新的输出目录。')
    for key in keys:
        print(example(key,args.out.resolve(),args.render),flush=True)


if __name__=='__main__':
    try:
        main()
    except ImportError as exc:
        sys.exit(f'缺少依赖，先在当前环境运行 python -m pip install -r "{ROOT/"requirements.txt"}"。{exc}')
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,subprocess.SubprocessError,BadZipFile) as exc:
        sys.exit(f'未完成制稿，{exc}')
