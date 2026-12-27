"""Match evidence to native pages. All scores are local heuristics, never quality percentages."""
from functools import lru_cache
from itertools import combinations
from math import isfinite, log
from pathlib import Path
import json
import re

from style_library import DEFAULT, STYLES, STYLES_INDEX, open_deck, template_path, style_id
from template_slots import ASSETS, CAPTION_EDGE, frame, objects, weighted
from native_plots import STYLE_SLOTS

# Preferred reading order, not fixed report outlines. The numbers are scoped to their family.
# Tag -> cues, Scholar originals/variants, Academic originals/variants.
PURPOSE = {
 '封面': ('开场 题目 题名', [1], [3,2,1,4]),
 '目录': ('提纲 章节 过渡 导览', [2,33,5,8,12,14], [5,89]),
 '致谢': ('结束 答谢 谢谢 结尾', [17], [72,73,71]),
 '文献定位': ('原文首页 论文首页 期刊 论文概览 文献信息 论文定位', [18,48],[74,29]),
 '研究背景': ('问题提出 研究问题 选题依据 现状 需求 场景 背景 研究难题', [9,34,32,7,35],[6,16,10,8,28,7,12,17,37,42,49,50,91,88]),
 '文献比较': ('研究现状 已有研究 文献综述 前人 研究空白 文献矩阵', [22,48,29,35,9],[78,37,49,33,13,50,14]),
 '方法原理': ('原理 机制解释 原理解释 方法示意 研究方法 作用机制 机理', [10,43,21,49,38,9],[11,25,39,43,47,34,12,40,37,24,20,46,90]),
 '技术路线': ('路线图 总体方案 方法路线 路线 步骤 研究设计 方案设计', [37,28,49,43,36],[15,51,45,55,6,11,23,24,30,52,84,91]),
 '实验条件': ('设置 参数 对照设计 评价指标 实验设计 测量 研究对象 样本', [23,39,38,35,34],[79,53,25,45,67,19,8,47,90,91]),
 '主图精读': ('主图 核心结果 图表精读 主要结果 原文图 图组 论文图 结果解读', [9,10,19,42,30,21,46],[47,48,19,28,18,22,38,46,90,75,86]),
 '原图与局部': ('局部放大 局部 放大 时窗 全程 细节', [31,43,20],[21,27,20,24,38,47,87]),
 '并列对照': ('并列 对比 多组比较 双图 对照实验 前后对照 两种方案', [35,20,36,41,7],[32,33,13,31,41,35,30,26,8,76,77]),
 '分组数据': ('多组数据 分组 组间 组内 三组 比较数据 多指标', [41,51,42,13,44],[41,69,48,19,28,44,77,91]),
 '读数核对': ('对照表 指标核对 读数 数据表 样本量 热力表 明细 数据核算', [51,40,44,23,50],[69,91,48,79,44,19]),
 '可行性': ('可行性分析 研究基础 预实验 先导 预研究 前期工作 预分析', [9,10,42,44,7,50],[19,48,47,17,37,69,27,41,7,90]),
 '研究计划': ('计划进度 步骤与进度 展望 时间安排 进度 工作计划 未来 发展计划 拟开展', [15,45,28,37],[67,68,45,15,55,84,51]),
 '局限与验证': ('问题与边界 局限与讨论 局限 误差 验证 风险 应对 不足 边界', [47,29,50,44,35],[70,66,37,14,50,27,85,33]),
 '结论讨论': ('结论 总结 讨论 启示 追问', [47,50,29,42,19],[70,37,14,28,75,85,88]),
 '个人履历': ('个人情况 个人简介 基本情况 个人信息 教育经历 学术履历 履历 岗位', [3],[58,56,57]),
 '荣誉奖励': ('荣誉 证书 表彰 获奖 奖项 奖励', [4,3,6],[59,60,56,62]),
 '教学育人': ('立德树人 教学 教材 指导学生 人才培养 课程 培养 育人', [6,52,7,4],[60,63,31,33,47,43,65]),
 '代表性成果': ('个人贡献 学术贡献 贡献 创新点 代表作 成果 代表性工作', [10,9,46,7,48,51],[47,63,48,90,32,33,14,43,28,65]),
 '科研项目': ('主持项目 科研能力 课题项目 课题分工 项目分工 项目清单', [11,27,48],[52,83,53,54,64]),
 '社会服务': ('服务国家 社会贡献 推广 应用转化 学术服务 社会效益', [13,7],[31,9,60,36,42]),
 '团队平台': ('团队成员 梯队 平台 条件保障 研究条件 支撑 团队', [16,27],[65,61,64,56,52]),
 '考核经费': ('经费 财务 预算 验收 考核指标', [24,25,26],[80,81,82,68]),
}
KEYS=('scholar','academic')
INTROS={'封面','致谢','目录'}
PEOPLE={'个人履历','荣誉奖励','教学育人','科研项目','社会服务','团队平台'}
SCENES={'paper':('文献定位','研究背景','方法原理','主图精读','局限与验证','结论讨论'),
        'defense':('研究背景','文献比较','技术路线','实验条件','可行性','局限与验证','研究计划'),
        'talent':('个人履历','荣誉奖励','教学育人','代表性成果','科研项目','社会服务','团队平台','研究计划'),
        'research':('研究背景','方法原理','可行性','分组数据','局限与验证','结论讨论')}


def preference(role, style):
    return PURPOSE[role][KEYS.index(style)+1]


def infer(text):
    matches=[(len(w),r) for r,(words,_,_) in PURPOSE.items() for w in [r,*words.split()] if w in text]
    return max(matches)[1] if matches else None


def ratio(value):
    if isinstance(value,str) and ':' in value:
        a,b=value.split(':',1)
        if not float(a)>0 or not float(b)>0:
            raise ValueError('宽高应大于零')
        value=float(a)/float(b)
    r=float(value)
    if not isfinite(r) or r<=0:
        raise ValueError('图片宽高比应为有限正数')
    return r


def asset(value, root):
    """Only inspect explicitly named images. No downloads, no borrowing example figures."""
    if value is None:
        return {}
    if isinstance(value,(float,int)) or (isinstance(value,str) and re.fullmatch(r'[0-9.]+:[0-9.]+',value)):
        return {'ratio':ratio(value)}
    desc={'file':value} if isinstance(value,str) else dict(value)
    if set(desc)-{'file','ratio','fit','alt','main','slot','region'}:
        raise ValueError('图片支持 file、ratio、fit、alt、main、slot 和 region')
    if 'file' in desc:
        from PIL import Image
        name=desc['file']
        if not isinstance(name,str) or not name:raise ValueError('图片路径为空')
        file=(ASSETS/name[2:]) if name.startswith('@/') else (root/name)
        with Image.open(file) as im:
            w,h=im.size
        if 'region' in desc:
            a,b,c,d=desc['region']
            if not (0<=a<c<=1 and 0<=b<d<=1):raise ValueError('请核对原图 region 范围')
            w,h=w*(c-a),h*(d-b)
        desc['ratio']=w/h
    if 'ratio' in desc:
        desc['ratio']=ratio(desc['ratio'])
    return desc


def _integer(value,name,low=0):
    if type(value)!=int or value<low:
        raise ValueError(f'{name} 须为不小于 {low} 的整数')
    return value


def normalize(raw,base):
    if not isinstance(raw,dict):
        raise ValueError('每页需要一条材料记录')
    extra=set(raw)-{'role','goal','images','plots','tables','width','page','repeat','chapter','component','fixed_charts','stages'}
    if extra:raise ValueError('未知的选版参数 '+','.join(sorted(extra)))
    goal=raw.get('goal','')
    if not isinstance(goal,str):raise ValueError('goal 需写成一句话')
    role=raw.get('role') or infer(goal)
    if role not in PURPOSE:
        role=infer(str(role)) if role else None
    if role is None:raise ValueError('请用 reports.py roles 列出的用途明确这页要做什么')
    imgs=raw.get('images',[])
    if isinstance(imgs,int):
        if _integer(imgs,'图片数')>64:raise ValueError('单页图片过多，请按证据分组')
        imgs=[None]*imgs
    if not isinstance(imgs,list):raise ValueError('images 需要图片数量或按阅读顺序排列的数组')
    imgs=[asset(v,base) for v in imgs]
    plots=raw.get('plots',0)
    if type(plots)==int:
        if _integer(plots,'图表数')>64:raise ValueError('单页图表过多，请按证据分组')
        plots=['line']*plots
    if not isinstance(plots,list) or any(p not in ('line','scatter','bar','zoom') for p in plots):
        raise ValueError('plots 用图表数或 line、bar、scatter、zoom 数组')
    if 'zoom' in plots and (plots[0] not in ('line','scatter') or plots.count('zoom')!=1):
        raise ValueError('局部图需要全程主图，请把 line 或 scatter 放在第一项')
    for k in ('width','page','chapter','stages'):
        if k in raw:_integer(raw[k],k,1)
    if 'fixed_charts' in raw:_integer(raw['fixed_charts'],'fixed_charts')
    if 'repeat' in raw and type(raw['repeat'])!=bool:raise ValueError('repeat 应为 true 或 false')
    if 'component' in raw and not isinstance(raw['component'],str):raise ValueError('component 需要组件名')
    if 'stages' in raw and role!='研究计划':raise ValueError('仅研究计划使用 stages 阶段数')
    tabs=raw.get('tables',[])
    if not isinstance(tabs,list):raise ValueError('tables 要填完整尺寸，如 [[10,3]]，含表头')
    for v in tabs:
        if not isinstance(v,list) or len(v)!=2:raise ValueError('表格尺寸须为 [行数,列数]')
        for k in v:_integer(k,'表格行列数',1)
    return dict(raw,role=role,goal=goal,images=imgs,plots=plots,tables=sorted(tabs))


@lru_cache(maxsize=2)
def library(style):
    """Read real nested frames, masks and table sizes from the installed edition."""
    deck=open_deck(template_path(style=style),style)
    out={}
    for page,meta in STYLES_INDEX[style].items():
        found=objects(deck.add_slide(page).root)
        def slot(key,sid):
            sh=found[key][sid]
            x,y,w,h=frame(sh)
            if style=='academic' and sid in CAPTION_EDGE.get(page,{}):
                h=CAPTION_EDGE[page][sid]-y
            geom=sh.find('.//{*}prstGeom')
            return (sid,round(w/h,5),round(w*h,4),geom.get('prst') if geom is not None else 'custom',x,y)
        pics=tuple(slot('images',sid) for sid in meta['pictures'])
        dims=[]
        for table in found['tables'].values():
            rows=table.findall('.//{*}tr')
            dims.append([len(rows),len(rows[0].findall('{*}tc'))])
        pset=STYLE_SLOTS[style].get(page,())
        need=tuple(i for i in found['charts'] if i not in pset)
        fixed=tuple(slot('charts',sid) for sid in found['charts'] if sid in pset)
        out[page]=(pics,fixed,need,sorted(dims))
    return out


def match_assets(images,plots,geometry,plottable):
    """Reserve dedicated chart locations before assigning each raster exactly once."""
    pics,fixed,_,_=geometry
    if len(images)+len(plots)!=len(pics)+len(fixed) or not len(fixed)<=len(plots)<=len(plottable):
        return None
    best=None
    for slots in combinations([item for item in pics if item[0] in plottable],len(plots)-len(fixed)):
        used=sorted(slots+fixed,key=lambda it:(it[4],it[5]))
        if 'zoom' in plots:used.sort(key=lambda it:-it[2])
        left=[s for s in pics if s not in slots]
        left.sort(key=lambda s:(round(s[5],1),s[4]))
        largest=max((s[2] for s in left),default=0)
        @lru_cache(maxsize=None)
        def solve(i,free):
            if i==len(images):return 0.,()
            a=images[i]
            variants=[]
            for j in free:
                sid,r,area,mask,_,_=left[j]
                if 'slot' in a and a['slot']!=sid:continue
                if 'region' in a and mask!='rect':continue
                diff=abs(log(a['ratio']/r)) if a.get('ratio') else 0
                if a.get('main'):diff+=1.5*log(largest/area)
                rest=solve(i+1,tuple(k for k in free if k!=j))
                if rest is not None:
                    variants.append((diff+rest[0],(j,)+rest[1]))
            return min(variants) if variants else None
        ans=solve(0,tuple(range(len(left))))
        solve.cache_clear()
        if ans is None:continue
        # Small plots are hard to read. Prefer generous chart area at equal image fit.
        loss=ans[0]/max(len(images),1)+sum(max(0.,5-s[2])*.035 for s in used)
        picked=[left[j] for j in ans[1]]
        result=(loss,[v[0] for v in picked],[v[0] for v in used],
                [round(min(a['ratio']/v[1],v[1]/a['ratio']),2) if a.get('ratio') else None for a,v in zip(images,picked)])
        if best is None or result[0]<best[0]-1e-9:best=result
    return best


def rank_layouts(matches,relation,ratios,plots,width,style):
    """Legacy interactive list and the material-driven workflow share the installed geometry."""
    from academic_fit import USES
    role=relation if relation in PURPOSE else infer(relation or '')
    options=preference(role,style) if role else list(matches)
    if style=='academic' and relation in USES:
        options=list(dict.fromkeys([*USES[relation],*options]))
    rows=[]
    for n in matches:
        if n not in options:continue
        picked=()
        dist=0.
        if ratios:
            fit=match_assets([{'ratio':r} for r in ratios],['line']*(plots or 0),
                             library(style)[n],STYLE_SLOTS[style].get(n,()))
            if fit is None:continue
            dist,picked=fit[:2]
        delta=abs(STYLES_INDEX[style][n]['width']-width) if width is not None else 0
        rows.append((dist,delta,options.index(n),n,picked))
    return [(n,ids) for _,_,_,n,ids in sorted(rows)]


def candidate_rows(spec,style,kind,original=False):
    role=spec['role']
    family=STYLES_INDEX[style]
    preferred=preference(role,style)
    pool=library(style)
    rows=[]
    for n,desc in family.items():
        if original and desc.get('extended'):continue
        if spec.get('page') and n!=spec['page']:continue
        if role in INTROS:
            if n not in preferred:continue
        elif desc['group'] in ('封面','目录','致谢','结束页'):continue
        if spec.get('stages'):
            stage_counts={'academic':{45:4,67:3,84:4},'scholar':{15:3,45:3}}
            if stage_counts[style].get(n)!=spec['stages']:continue
        if role=='目录' and spec.get('chapter'):
            num=spec['chapter']
            if num>5 or n!=([2,5,8,12,14][num-1] if style=='scholar' else 5):continue
        if role not in PEOPLE and role!='代表性成果' and (style=='academic' and 56<=n<=65 or style=='scholar' and n in (3,4,6,7,11,16)) and n not in preferred and not spec.get('page'):continue
        if role!='考核经费' and desc['group'] in ('验收','经费') and not spec.get('page'):continue
        if spec.get('component') and spec['component'] not in component_tags(style,n):continue
        pictures,fixed,need,dims=pool[n]
        if dims!=spec['tables'] or len(need)!=spec.get('fixed_charts',0):continue
        fit=match_assets(spec['images'],spec['plots'],pool[n],STYLE_SLOTS[style].get(n,()))
        if fit is None:continue
        loss,img_ids,plot_ids,fills=fit
        reason=[]
        weight=0
        if n in preferred:
            weight+=48-min(28,preferred.index(n)*4)
            reason.append(role)
        elif role in PEOPLE or role in ('文献定位','考核经费'):
            if not spec.get('page'):continue
        else:reason.append('相近图位，需核对语义')
        if not desc.get('extended'):
            weight+=9;reason.append('原页')
        elif desc.get('source_pages'):
            weight+=3
        if any(w and w in spec['goal'] for w in [desc['name'],*desc.get('keywords',[])]):
            weight+=7
        if style=='scholar' and n in (9,10) and (spec['plots'] or role in ('研究背景','代表性成果','方法原理')):weight+=5
        if style=='academic' and n==8 and any(w in spec['goal'] for w in ('两项定义','两个定义','分别定义','两种定义')) and role in ('实验条件','方法原理','研究背景'):
            weight+=31
            reason.append('两项定义和两幅配图')
        if style=='academic' and n==28 and role=='方法原理' and len(spec['plots'])==1 and not spec['images']:
            weight+=54;reason.append('计算过程与同一主图的多处读数对应')
        if kind=='talent' and (style=='scholar' and n<=17 or style=='academic' and 56<=n<=65):weight+=5
        width=spec.get('width')
        if width and desc['width']:
            weight-=min(34,abs(log(width/desc['width']))*26)
            reason.append(f"约 {desc['width']} 字宽")
        if 'zoom' in spec['plots'] and n in ([31] if style=='scholar' else [21,87]):weight+=24
        if role=='并列对照' and style=='academic' and n in (21,27):weight-=15
        if any(f and f<.56 for f in fills):
            reason.append('图框比例差异大，先看缩略图')
        if plot_ids:reason.append(f'{len(plot_ids)} 张原生图表')
        if dims:reason.append('表格尺寸吻合')
        rows.append(dict(page=n,layout=desc['name'],use=desc['use'],components=component_tags(style,n),
                         donors=desc.get('source_pages',[]) if desc.get('extended') else [n],
                         family='原页' if not desc.get('extended') else '组件组合',
                         score=round(weight-32*loss,3),reasons=reason,image_slots=img_ids,
                         plot_slots=plot_ids,contain_fraction=fills))
    return sorted(rows,key=lambda x:(-x['score'],x['page']))


# Native, named component groups and their provenance. No material from a previous person is copied.
COMPONENTS={
 'scholar':{3:'个人照 履历表 月桂荣誉 证书栏',4:'荣誉编号 教材展列 双栏斜角',6:'月桂荣誉 年度成果 成果照片带 结论带',
 7:'双栏红签 侧签 师生成果',9:'侧签 问题行 主图 三联图 重点批注',10:'双引导条 代表作分区 结论带',
 11:'项目表 证明材料带',13:'侧签 转化图组 旗签结论',15:'三栏计划 红签 规划总结',16:'团队肖像 平台分工表 证明材料',
 46:'个人贡献 代表作分区',51:'双引导条 热力表 时段对照表 结论带',52:'月桂荣誉 四张照片 教学时间线 结论带'},
 'academic':{6:'证据拼图 六步流程',11:'三图 机制分支',15:'技术矩阵',25:'双图 设备与实验条件',45:'四阶段计划 双图',19:'分项读数 主图',21:'主图 局部图',27:'主图 细节图 两项判断',
 31:'三图 并列图注',32:'双栏比较',41:'三图 结论带',47:'三项发现 总览图',48:'双栏问题 数据图',58:'个人照 履历表',
 60:'荣誉 证明材料',65:'团队 平台',67:'三阶段计划',69:'读数表 三图',90:'三项发现 测量图 数据图',91:'六步流程 双表 实景图组'}
}


def component_tags(style,n):
    r=STYLES_INDEX[style][n]
    return COMPONENTS.get(style,{}).get(n,'').split() or [r['name']]


def choose(slides,kind,style='auto',original=False):
    """Dynamic programming keeps a single visual family for the whole talk."""
    families=KEYS if style=='auto' else [style_id(style)]
    choices=[];fail=[]
    for f in families:
        lanes=[candidate_rows(s,f,kind,original) for s in slides]
        missing=[str(i) for i,v in enumerate(lanes,1) if not v]
        if missing:
            fail.append(STYLES[f]['name']+' 第 '+ '、'.join(missing)+' 页')
            continue
        last={None:(0,[])}
        for s,options in zip(slides,lanes):
            nxt={}
            for row in options:
                label=row['page']
                def cost(prev):
                    if s.get('repeat') or s['role'] in INTROS:return 0
                    return 16 if label==prev else 0
                nxt[label]=max(((total+row['score']-cost(prev),seq+[row]) for prev,(total,seq) in last.items()),key=lambda v:v[0])
            last=nxt
        score,seq=max(last.values(),key=lambda v:v[0])
        if f==('scholar' if kind=='talent' else 'academic'):score+=5
        choices.append((score,f,seq,lanes))
    if not choices:
        raise ValueError('以下页面没有满足全部条件的版式：'+'；'.join(fail)+'。核对图数、图表数、表格行列和指定页。请勿补假图或丢弃材料。')
    _,f,seq,lanes=max(choices,key=lambda x:x[0])
    plan=[]
    for i,(s,win,opts) in enumerate(zip(slides,seq,lanes),1):
        if win!=opts[0]:win=dict(win,reasons=win['reasons']+['避免相邻页重复'])
        plan.append(dict(slide=i,goal=s['goal'],role=s['role'],stages=s.get('stages'),chosen=win,
                         alternatives=[v for v in opts if v['page']!=win['page']][:2],feasible=len(opts)))
    return {'style':f,'scene':kind,'original_only':original,
            'searched':{k:sum(not original or not m.get('extended') for m in STYLES_INDEX[k].values()) for k in families},
            'pages':plan}


def materialize(brief,folder,kind,style='auto',original=False,preview=False):
    """Build a content plan in the selected layout, with no sample data or donor images."""
    from reports import start
    from blueprint import scaffold
    import shutil
    path=Path(brief).resolve()
    raw=json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(raw,dict) or not isinstance(raw.get('slides'),list) or not raw['slides']:
        raise ValueError('请填写非空 slides 数组。')
    if set(raw)-{'title','style','slides','original_only'}:raise ValueError('选版清单只接受 title、style、slides、original_only')
    if any(not isinstance(v,dict) for v in raw['slides']):raise ValueError('每页需要一条材料记录')
    if type(raw.get('original_only',False))!=bool:raise ValueError('original_only 应为 true 或 false')
    if style=='auto':style=raw.get('style','auto')
    if style=='auto' and any('page' in s or any(isinstance(x,dict) and 'slot' in x for x in (s.get('images') if isinstance(s.get('images'),list) else [])) for s in raw['slides']):
        raise ValueError('指定原页号或图位时需要同时指定风格')
    specs=[]
    for i,row in enumerate(raw['slides'],1):
        try:specs.append(normalize(row,path.parent))
        except (ValueError,KeyError,TypeError,OSError) as exc:raise ValueError(f'第 {i} 页：{exc}') from exc
    plan=choose(specs,kind,style,original or raw.get('original_only',False))
    selected=plan['style'];directory=Path(folder)
    nums=[r['chosen']['page'] for r in plan['pages']]
    deck=open_deck(template_path(style=selected),selected)
    start(kind,folder,','.join(map(str,nums)),selected)
    guide=json.loads((directory/'guide.json').read_text(encoding='utf-8'))
    content={'style':selected,'title':raw.get('title',''),'slides':[]}
    for i,(s,item) in enumerate(zip(specs,plan['pages'])):
        fit=item['chosen'];num=fit['page']
        sd=scaffold(deck.add_slide(num).root,num,selected)
        if 'active' in sd:sd['active']=s.get('chapter',0)
        for j,(sid,img) in enumerate(zip(fit['image_slots'],s['images']),1):
            if img.get('file'):
                file=img['file']
                source=(ASSETS/file[2:]) if file.startswith('@/') else path.parent/file
                target=f'media/{i+1:02d}-{j:02d}'+source.suffix.lower()
                shutil.copyfile(source,directory/target)
                sd['images'][sid]={'file':target,**{k:v for k,v in img.items() if k in ('fit','alt','region')}}
                if 'region' not in img:sd['images'][sid].setdefault('fit','cover' if selected=='academic' and num==9 else 'contain')
        for sid,kind_ in zip(fit['plot_slots'],s['plots']):
            for key in ('images','charts'):
                sd.get(key,{}).pop(sid,None)
                if not sd.get(key):sd.pop(key,None)
            pl=sd.setdefault('plots',{})
            pl[sid]={'kind':kind_,'x':[],'series':[{'name':'','values':[]}],'x_title':'','y_title':'','source':''} if kind_!='zoom' else {'zoom_of':fit['plot_slots'][0],'window':[]}
        content['slides'].append(sd)
        guide[i]['selection']=item
    for name,value in [('content',content),('guide',guide),('selection',plan)]:
        (directory/(name+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if preview:preview_candidates(plan,directory)
    return plan


def preview_candidates(plan,folder):
    """Static proof for the author. Never an alternative user-facing selector."""
    from finish import reference_images
    from PIL import Image
    import io,base64
    f=plan['style']
    ids=list(dict.fromkeys(a['page'] for r in plan['pages'] for a in [r['chosen'],*r['alternatives']]))
    images=reference_images(template_path(style=f),ids,'auto',f)
    out=Path(folder)/'候选原页'
    out.mkdir()
    for row in plan['pages']:
        nums=[a['page'] for a in [row['chosen'],*row['alternatives']]]
        sheet=Image.new('RGB',(810*len(nums)+8,466),'#e4e7eb')
        for i,n in enumerate(nums):
            with Image.open(io.BytesIO(base64.b64decode(images[n]))) as im:
                im.thumbnail((802,450));sheet.paste(im,(8+i*810,8))
        sheet.save(out/(f"{row['slide']:02d} "+' '.join('P'+str(n) for n in nums)+'.jpg'),quality=91)


def review_draft(source,kind,folder,preview=False,brief=None,*,previous=None):
    """Look for alternatives using actual material, never rewrite the evaluated draft."""
    from style_library import load_job,job_style
    source=Path(source).resolve()
    job=load_job(source);style=job_style(job)
    root=source.parent
    catalog=STYLES_INDEX[style]
    intents=None;original=False
    if previous or brief:
        data=previous or json.loads(Path(brief).read_text(encoding='utf-8-sig'))
        original=data.get('original_only',False)
        intents=data['pages'] if previous else data['slides']
        if len(intents)!=len(job['slides']):
            raise ValueError('选版材料和成稿的页数不同，请先按现有顺序更新 brief。')
    plan={'style':style,'scene':kind,'original_only':original,'searched':{style:sum(not original or not m.get('extended') for m in catalog.values())},'pages':[]}
    def flat(v):
        if isinstance(v,dict):return ''.join(map(flat,v.values()))
        if isinstance(v,list):return ''.join(map(flat,v))
        return str(v or '')
    for i,slide in enumerate(job['slides'],1):
        n=slide['page'];meta=catalog[n];header='92' if style=='academic' else '8'
        goal=flat(slide.get('text',{}).get(header,'')) or meta['name']
        role=infer(goal)
        if meta['group'] in ('致谢','结束页','封面','目录'):
            role='致谢' if meta['group']=='结束页' else meta['group']
        elif not role or role in INTROS:
            role=infer(meta['name'])
            if not role:
                options=[(preference(r,style).index(n),r) for r in PURPOSE if n in preference(r,style)]
                role=min(options)[1] if options else '主图精读'
        mats=slide.get('images',{})
        pls=slide.get('plots',{})
        images=[asset(d,root) for d in mats.values()]
        plots=[d.get('kind','line') for d in pls.values()]
        if len(pls)==2 and any('zoom_of' in d for d in pls.values()):
            plots=[next(d['kind'] for d in pls.values() if 'kind' in d),'zoom']
        if 'zoom' in plots:role='原图与局部'
        elif n in (41,69) and len(images)+len(plots)==3:
            role='读数核对' if n==69 else '分组数据'
        elif n==66 and style=='academic':role='局限与验证'
        elif n==19 and '筛选' in goal:role='实验条件'
        if intents:
            item=intents[i-1]
            role=item.get('role') or infer(item.get('goal','')) or role
            if role not in PURPOSE:raise ValueError(f'第 {i} 页的 role 无法识别，请用 reports.py roles 查询')
            goal=item.get('goal') or goal
        geometry=library(style)[n]
        fixed=len(geometry[2])
        plots+=['bar']*(max(0,len(slide.get('charts',{}))-fixed))
        spec=dict(goal=goal,role=role,images=images,plots=plots,tables=geometry[3],fixed_charts=fixed,
                  width=round(weighted(flat(slide.get('text',{}))+flat(slide.get('tables',{})))))
        if style=='scholar' and n in (2,5,8,12,14):spec['chapter']=[2,5,8,12,14].index(n)+1
        if intents and item.get('stages'):spec['stages']=item['stages']
        rows=candidate_rows(spec,style,kind,original)
        used=next((r for r in rows if r['page']==n),None)
        if not used:
            used={'page':n,'layout':meta['name'],'use':meta['use'],'components':component_tags(style,n),
                  'reasons':['原清单自选，另核语义和图表位置']}
        plan['pages'].append(dict(slide=i,role=role,goal=goal,chosen=used,
            actual_images=list(mats),actual_plots=list(pls),recommended=rows[0]['page'] if rows else None,
            alternatives=[r for r in rows if r['page']!=n][:2],feasible=len(rows)))
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=False)
    (folder/'selection.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    if preview:preview_candidates(plan,folder)
    return plan


def show_plan(plan):
    print(STYLES[plan['style']]['name'],'检索版式',sum(plan['searched'].values()),'页')
    for row in plan['pages']:
        winner=row['chosen']
        print(f"{row['slide']:02d} {row['role']}　P{winner['page']} {winner['layout']}",
              '　备选',' '.join('P'+str(r['page']) for r in row['alternatives']) or '无',
              '　推荐 P'+str(row['recommended']) if row.get('recommended') and row['recommended']!=winner['page'] else '')
