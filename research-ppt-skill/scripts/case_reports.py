"""Reproduce the three public examples, including a fresh layout search from the actual material."""
from pathlib import Path
import json
import shutil

BASE=Path(__file__).resolve().parents[1]/'assets'
# These counts check the release fixtures only. They do not govern the length of a new talk.
CASES={
    'paper':('academic','上海口袋绿地的降温距离',10,6),
    'defense':('academic','考虑放电间隔的锂离子电池容量预测',10,6),
    'talent':('scholar','医学图像教学与学习评价（模拟）',12,5),
}


def check_case(key):
    from layout_search import choose, normalize
    from style_library import load_job, job_style
    if key not in CASES:
        raise ValueError('新版样稿支持 paper、defense、talent 或 all')
    family,title,count,charts=CASES[key]
    folder=BASE/'cases'/key
    brief=json.loads((folder/'brief.json').read_text(encoding='utf-8'))
    job=load_job(folder/'content.json')
    if not (folder/'preview.jpg').is_file() or len(job['slides'])!=count or len(brief['slides'])!=count:
        raise ValueError(f'{title} 的逐页清单或预览不完整')
    if any('page' in s for s in brief['slides']):
        raise ValueError('自检样例须从材料检索，不能预填版式号')
    specs=[normalize(item,folder) for item in brief['slides']]
    plan=choose(specs,key,brief.get('style','auto'),brief.get('original_only',False))
    if plan['style']!=family or job_style(job)!=family:
        raise ValueError(f'{title} 的选版风格与示例不一致')
    for i,(entry,s) in enumerate(zip(plan['pages'],job['slides']),1):
        picked=entry['chosen']
        if picked['page']!=s['page'] or any(set(map(int,s.get(k,{})))!=set(picked[v])
                   for k,v in (('images','image_slots'),('plots','plot_slots'))):
            raise ValueError(f'{title} 第 {i} 页的版式或图表位置与定稿不符')
        for item in [*s.get('images',{}).values(), *s.get('plots',{}).values()]:
            raw=item.get('file') if isinstance(item,dict) else item
            if not raw:continue
            resolve_asset(folder,raw)
    if sum(len(s.get('plots',{})) for s in job['slides'])!=charts:
        raise ValueError(f'{title} 图表数量与示例不符')
    return job,brief,plan


def resolve_asset(folder,raw):
    """Public fixtures may refer only to that case's media and the packaged talent pictures."""
    if not isinstance(raw,str) or '\\' in raw:
        raise ValueError('示例资料需使用包内相对路径')
    if raw.startswith('@/reports/media/'):
        root=BASE/'reports/media'
        name=raw[len('@/reports/media/'):]
    elif raw.startswith('media/'):
        root=folder/'media'
        name=raw[len('media/'):]
    else:
        raise ValueError('示例只能使用包内资料')
    source=root/name
    if (not name or Path(name).name!=name or not source.is_file()
            or source.resolve()!=source or source.suffix.lower() not in ('.jpg','.png','.csv')):
        raise ValueError('示例中引用的图或数据文件缺失，请重装同版本技能目录')
    return source


def prepare_case(key,target):
    """Export an independent, editable project. Keep the installed files read-only."""
    job,brief,plan=check_case(key)
    folder=BASE/'cases'/key
    target=Path(target)
    target.mkdir(parents=True,exist_ok=False)
    media=target/'media'
    media.mkdir()
    def copy(raw):
        src=resolve_asset(folder,raw)
        dest=media/src.name
        if not dest.exists():shutil.copyfile(src,dest)
        return 'media/'+src.name
    for slide in job['slides']:
        for field in ('images','plots'):
            for value in slide.get(field,{}).values():
                if value.get('file'):value['file']=copy(value['file'])
    for slide in brief['slides']:
        for i,img in enumerate(slide.get('images',[])):
            if isinstance(img,str):slide['images'][i]=copy(img)
            elif img.get('file'):img['file']=copy(img['file'])
    for csv in ('模拟读图评分.csv','模拟跨校复核.csv','补充表1_样地强度与距离.csv','all_discharges.csv'):
        if (folder/'media'/csv).is_file():copy('media/'+csv)
    for name,data in [('brief',brief),('selection',plan),('content',job)]:
        (target/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return target/'content.json'


def make_cases(kind,out,render=False):
    from reports import get_key
    from finish import finish
    keys=list(CASES) if kind in ('all','全部') else [get_key(kind)]
    if any(k not in CASES for k in keys):raise ValueError('首页新稿支持文献汇报、开题答辩或人才竞选')
    if any((out/k).exists() for k in keys):raise ValueError('同名项目已存在，请指定新的样稿输出目录')
    for k in keys:
        family,title,count,charts=CASES[k]
        project=out/k
        source=prepare_case(k,project)
        dest=project/(title+'.pptx')
        result=finish(source,dest,None,notes=True,no_render=not render)
        plots=[c for p in result['pages'] for c in p['charts']]
        if (len(result['pages'])!=count or len(plots)!=charts or any(not c['embedded'] for c in plots)
                or not dest.with_suffix('.docx').is_file()
                or (render and not dest.with_suffix('.pdf').is_file())):
            raise ValueError(f'{title} 缺少讲稿、图表工作簿或指定的预览文件')
        print(f'{title}　{count} 页　{charts} 张可编辑图表　{dest}',flush=True)
