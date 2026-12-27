"""按蓝白原页的证据关系和图框择页，给整稿提供可复查的提示。"""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from math import isfinite, log
from pathlib import Path

from template_slots import ASSETS, frame, objects

# These are ranked starting points, not a sequence or minimum slide count.
USES = {
    '原图与局部': (21,27,20,24,38,46,47),
    '并列对照': (32,33,13,31,41,36,30,35,8),
    '分组数据': (41,69,19,48,28,44),
    '读数核对': (69,48,19,28,44),
    '机制解释': (37,34,11,43,39,25,55,36,47),
    '步骤与进度': (45,67,68,15,14,55,51,70),
    '个人贡献': (65,58,56,32,33,60,63,64,59),
    '问题与边界': (70,66,14,15,49,50,29,28),
}
STRUCTURAL = {1,2,3,4,5,71,72,73}


def reasons(n):
    return [label for label, ids in USES.items() if n in ids]


def parse_ratios(raw):
    if not raw:
        return []
    try:
        def parse(part):
            a,b=part.split(':')
            a,b=float(a),float(b)
            if not (0<a and 0<b and isfinite(a) and isfinite(b) and 0<a/b and isfinite(a/b)):
                raise ValueError
            return a/b
        result=[parse(p) for p in raw.replace('，',',').split(',')]
    except (ValueError, ZeroDivisionError,OverflowError):
        raise ValueError('按宽高比填写图片比例，例如 16:9,4:3。') from None
    return result


def assign(ratios, slots, plot_ids, plots):
    """Assign each picture once while reserving separate chart-capable slots.
    Minimize the sum of absolute log aspect differences for a contain fit.
    """
    ids=sorted(slots)
    if len(ratios)+plots!=len(ids) or plots>len(plot_ids):
        return None

    @lru_cache(None)
    def best(i, remaining):
        if i==len(ratios):
            return (0,()) if set(remaining)<=set(plot_ids) else None
        choices=[]
        for j,sid in enumerate(remaining):
            tail=best(i+1, remaining[:j]+remaining[j+1:])
            if tail is None:
                continue
            diff=abs(log(ratios[i])-log(slots[sid]))
            choices.append((tail[0]+diff,(sid,)+tail[1]))
        return min(choices) if choices else None

    return best(0,tuple(ids))


def rank(matches, relation, ratios, plots, width, catalog, plot_map, deck=None):
    """Filter only on explicit requirements. Preserve legacy list() otherwise."""
    options=USES[relation] if relation else tuple(matches)
    rows=[]
    for n in matches:
        if n>73 or n not in options:
            continue
        order=options.index(n)
        chosen=()
        distance=0
        if ratios:
            shapes=objects(deck.add_slide(n).root)['images']
            slots={sid:frame(shapes[sid])[2]/frame(shapes[sid])[3]
                   for sid in catalog[n]['pictures']}
            assignment=assign(ratios,slots,plot_map.get(n,()),plots or 0)
            if not assignment:
                continue
            distance,chosen=assignment
        width_diff=abs(catalog[n]['width']-width) if width is not None else 0
        rows.append((distance,width_diff,order,n,chosen))
    return [(n,chosen) for _,_,_,n,chosen in sorted(rows)]


def assess(job, base, rows):
    """Advisory checks only. Do not count charts as prose or demand filler text."""
    warnings=[]
    seen=defaultdict(set)
    by_page=defaultdict(list)
    cache={}
    def warn(code,nums,explanation):
        warnings.append(dict(code=code,level='warning',pages=sorted(nums),message=explanation))

    for i,(slide,row) in enumerate(zip(job['slides'],rows),1):
        n=slide['page']
        by_page[n].append(i)
        if n in STRUCTURAL or n>73:
            continue
        images=slide.get('images',{})
        plots=slide.get('plots',{})
        body=row.get('body_text',{})
        ratio=body.get('relative')
        if ratio is not None and ratio<.65 and not (plots or slide.get('tables') or slide.get('charts')):
            warn('thin_body',[i],f'正文约为原页的 {ratio:.0%}。先核对原图、图注和解释是否互相支持。如果内容少，换用主图更大的原页。')
        for picture in images.values():
            name=picture if isinstance(picture,str) else picture['file']
            path=(ASSETS/name[2:]) if name.startswith('@/') else Path(base)/name
            if path not in cache:
                cache[path]=sha256(path.read_bytes()).hexdigest()
            seen[cache[path]].add(i)
        if n==21 and len(plots)==2 and not any('zoom_of' in v for v in plots.values()):
            xs=[v.get('x') for v in plots.values()]
            if all(xs) and xs[0]!=xs[1]:
                warn('independent_plots',[i],'两个横轴对应不同实验。P21 的小图用于解释主图。并列实验可用 P32，三组同指标对照可用 P41。')
        if n==41 and len(plots)==3:
            bounds=[p.get('y_bounds') for p in plots.values()]
            if len({p.get('y_title') for p in plots.values()})==1 and (not all(bounds) or any(x!=bounds[0] for x in bounds)):
                warn('panel_scales',[i],'三幅图的纵轴名称相同，请核对单位并按需要统一显示范围。')
        if n==69 and plots:
            if len(plots)==3 and len({p.get('y_title') for p in plots.values()})==1:
                scales=[p.get('y_bounds') for p in plots.values()]
                if not all(scales) or any(x!=scales[0] for x in scales):
                    warn('panel_scales',[i],'表旁三图用于分组比较，请核对三图刻度是否一致。')
        if len(plots)==1 and n in (19,28):
            p=next(iter(plots.values()))
            if p.get('kind')=='scatter' and 0<len(p.get('x',[]))<=5:
                warn('few_points',[i],'整幅主图只有少量散点。若还有同一指标的其他试验，可在 P41 并列，保留每组原始数值。')
    if len(by_page[5])>1:
        warn('repeat_agenda',by_page[5],'多次使用五章目录。短答辩可只保留开头的总览，active 设为 0。正式分章有需要时可保留高亮。')
    for pages in sorted({tuple(sorted(p)) for p in seen.values() if len(p)>=3}):
        warn('image_reuse',pages,'同一张图片在这些页面反复出现。若没有新增解读，保留首次对照，其余页面可换为读数、细节或方法。')
    return warnings
