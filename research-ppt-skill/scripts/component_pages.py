"""Curated arrangements of editable groups from specific, verified original pages."""
from copy import deepcopy
from math import isfinite
from lxml import etree as ET
from template_package import A,P,NS,_bytes,_xml,_rels_path,_rels
from template_slots import EMU
from scholar_native import _place, recenter
from extended_layouts import _el, _object, _transform, _fill, _paragraph


def entry(page, source, title, group, use, pictures, plots, width, **kw):
    return dict(page=page,source_pages=[source],extended=True,name=title,group=group,
                keywords=[title],use=use,width=width,ignore=kw.get('ignore',[]),decor=kw.get('decor',[]),
                native=kw.get('native',''),pictures=pictures,plots=plots)


PAGES={
 'scholar': {
  51:entry(51,10,'贡献分析与双表','贡献','沿用 P10 双引导条和结论带。左表 7×5，中部摘要表 3×4，右侧放验证图或原生图表。',
           [6148],[6148],298,native='7×5、3×4 两张表，含表头'),
  52:entry(52,6,'育人荣誉与四幅照片','育人','保留 P6 两组月桂、右侧三条教学记录和底部结论带，四张成果照片可逐一替换。',
           [91,801,802,803],[],262,decor=[106])},
 'academic': {
  90:entry(90,47,'三项发现与图解数据','结果与讨论','沿用 P47 三组配图和竖标题。右列上方放宽图或测量示意，下方放主数据图。',
           [31,43,44,801,53],[53],152),
  91:entry(91,6,'现场图组与两张读数表','背景与问题','沿用 P6 六步流程与图组，左表 3×4，右表 6×5，适合对应照片和观测值。',
           [55,57,56,42,44],[],294,ignore=[6,36,39,41,45,52,53,60],native='3×4、6×5 两张表，含表头')}
}


def _get(root,sid):
    return root.find(f'.//p:cNvPr[@id="{sid}"]',NS).getparent().getparent()


def _split(root,old,new,box):
    source=_get(root,old)
    node=deepcopy(source)
    props=node[0][0]
    props.set('id',str(new));props.set('name','独立图位 '+str(new))
    for k in ('descr','title'):props.attrib.pop(k,None)
    for sub in list(props):props.remove(sub)
    _place(node,box)
    source.addnext(node)
    return node


def _table(root,sid,box,rows,cols,pt,red=False):
    """Keep text and figures separate. Sizes include native table headers."""
    image=_get(root,sid)
    tree=image.getparent()
    f=_object(tree,'graphicFrame',sid,'读数表 '+str(sid))
    image.addprevious(f);tree.remove(image)
    _transform(f,box,P)
    tbl=_el(_el(_el(f,A,'graphic'),A,'graphicData',uri=A.rsplit('/',1)[0]+'/table'),A,'tbl')
    _el(tbl,A,'tblPr',firstRow=0,bandRow=0)
    grid=_el(tbl,A,'tblGrid')
    head,tint,font=('A40808','FAEDEA','思源黑体 CN Medium') if red else ('164690','EAF2FA','微软雅黑')
    for j in range(cols):
        _el(grid,A,'gridCol',w=round(box[2]*EMU*(1.28 if j==0 else 1)/(cols+.28)))
    for i in range(rows):
        tr=_el(tbl,A,'tr',h=round(box[3]*EMU/rows))
        for j in range(cols):
            tc=_el(tr,A,'tc')
            value=('分组' if not j else '指标'+str(j)) if not i else ('第'+str(i)+'组' if not j else '数值')
            _paragraph(tc,value,'ctr',font,pt,i==0 or j==0,'FFFFFF' if not i else head if not j else '122339')
            pr=_el(tc,A,'tcPr',marL=0,marR=0,marT=0,marB=0,anchor='ctr')
            for b in ('lnL','lnR','lnT','lnB'):_fill(_el(pr,A,b,w=9250),'FFFFFF')
            _fill(pr,head if not i else tint if i%2==0 or not j else 'FFFFFF')


def install(deck,style):
    for n,meta in PAGES[style].items():
        if len(deck._order)+1!=n:raise ValueError('原库与组件页索引不一致')
        src=deck._order[meta['source_pages'][0]-1]
        root=_xml(deck._parts[src])
        rels=_rels(deck._parts,src)
        for o in root.xpath('./p:timing|./p:transition|./p:cSld/p:extLst',namespaces=NS):
            o.getparent().remove(o)
        if style=='scholar':
            header=_get(root,7).getparent()
            if header.tag==f'{{{P}}}grpSp':
                header[0][0].set('name','章节与页题')
                recenter(root)
        if n==51:
            for sid in (27,28):
                sh=_get(root,sid);sh.getparent().remove(sh)
            _table(root,6146,(.675,2.83,3.57,3.30),7,5,12,True)
            _table(root,6150,(4.36,5.02,4.31,.855),3,4,12,True)
            _place(_get(root,36),(4.36,5.882,4.31,.352))
        elif n==52:
            for i in range(3,0,-1):_split(root,91,800+i,(.70+3*i,4.507,2.91,1.414))
            _place(_get(root,91),(.70,4.507,2.91,1.414))
        elif n==90:
            _split(root,53,801,(8.247,2.46,4.36,1.824))
            _place(_get(root,53),(8.235,4.41,4.386,2.63))
        elif n==91:
            for sid,x in [(55,.592),(57,2.35),(56,4.108)]:
                _place(_get(root,sid),(x,1.981,1.64,1.266))
            _place(_get(root,42),(6.21,1.396,2.06,1.57))
            _place(_get(root,44),(8.384,1.396,2.089,1.57))
            _table(root,46,(.754,4.455,4.995,1.126),3,4,12.5)
            _table(root,37,(6.21,3.995,4.30,1.574),6,5,11)
        name=f'ppt/slides/combination{n}.xml'
        deck._order.append(name)
        deck._parts[name]=_bytes(root)
        deck._parts[_rels_path(name)]=_bytes(rels)


def shade_table(shape,rows,limits,style):
    """Opt-in shared numeric scale. Do not encode headers, units or missing entries as zero."""
    if not isinstance(limits,list) or len(limits)!=2 or not all(type(x) in (int,float) and isfinite(x) for x in limits) or limits[0]>=limits[1]:
        raise ValueError('热力表需明确给出同单位的 [下限, 上限]')
    palette=((255,242,225),(151,14,25)) if style=='scholar' else ((239,246,255),(16,64,135))
    done=0
    for i,tr in enumerate(shape.findall('.//a:tbl/a:tr',NS)[1:],1):
        for j,cell in enumerate(tr.findall('a:tc',NS)[1:],1):
            v=rows[i][j]
            if v in ('','—','–',None):continue
            try:value=float(str(v).strip().replace(',','').rstrip('%'))
            except ValueError:raise ValueError(f'热力表第 {i+1} 行第 {j+1} 列需填数字或破折号') from None
            if not limits[0]<=value<=limits[1]:raise ValueError('热力表范围没有覆盖所有数值')
            k=(value-limits[0])/(limits[1]-limits[0]);done+=1
            rgb=''.join(f'{round(a+(b-a)*k):02X}' for a,b in zip(*palette))
            pr=cell.find('a:tcPr',NS)
            if pr is None:pr=_el(cell,A,'tcPr')
            def paint(target,color):
                for node in list(target):
                    if ET.QName(node).localname in ('noFill','solidFill','gradFill','pattFill','blipFill','grpFill'):target.remove(node)
                _fill(target,color)
                if target.tag.endswith('rPr'):target.insert(0,target[-1])
            paint(pr,rgb)
            for pr in cell.findall('a:txBody/a:p/a:r/a:rPr',NS):
                paint(pr,'FFFFFF' if k>.60 else '111827')
    if not done:raise ValueError('热力表没有可比较的数字')


def apply_heat(root,spec,style):
    for sid,limits in spec.get('heat',{}).items():
        table=spec.get('tables',{}).get(sid)
        if not table:raise ValueError('热力表需要对应的 tables 数值')
        shade_table(_get(root,sid),table,limits,style)
