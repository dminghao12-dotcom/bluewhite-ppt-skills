"""双风格扩展版式。只在内存中装入，沿用各自原件的母版、标题装饰和原生对象接口。"""
from copy import deepcopy
from scholar_pages import red_designs
from scholar_native import Renderer
from dataclasses import dataclass, field
from functools import lru_cache
from hashlib import sha256

from lxml import etree as ET

from template_package import (A, P, R, NS, _bytes, _link, _rels, _rels_path, _xml)
from template_slots import ASSETS, EMU, weighted

BASE = {'scholar': 17, 'academic': 73}
PRIMARY = tuple(BASE)
RESERVE = {'scholar': {5, 8, 12, 14}, 'academic': {9, 57, 59, 62}}
SOURCE = {'academic': 21}
# Content is intentionally part of each design. The gallery and CLI sample use
# these examples, but plan() always returns empty, editable fields.
@dataclass
class Layout:
    name: str
    group: str
    use: str
    title: str
    keywords: tuple = ()
    elements: list = field(default_factory=list)
    chapter: str = '1.1'

    def text(self, value, x, y, width, height, role='body', pt=None, align=None):
        self.elements.append(('text', (x,y,width,height), value, role, pt, align))

    def image(self, example, x, y, width, height, *, plot=False, fit='contain'):
        self.elements.append(('image',(x,y,width,height), example, plot or isinstance(example,dict), fit))

    def table(self, rows, x, y, widths, height, numeric=(), pt=16):
        if not all(len(row) == len(widths) for row in rows):
            raise ValueError(f'{self.name} 表格列数不符')
        self.elements.append(('table',(x,y,sum(widths),height),rows,widths,numeric,pt))

    def lead(self, label, statement):
        self.text(label, .54,1.18,1.88,.61,'tab')
        self.text(statement,2.47,1.18,10.32,.61,'lead')

    def result(self, statement, solid=True):
        self.text(statement,.54,6.58,12.25,.64,'result' if solid else 'takeaway')

    def point(self,x,y,w,label,body,h=1.38):
        self.text(label,x,y,w,.43,'sub')
        self.text(body,x,y+.48,w,h-.48,'body')

    def manifest(self, style, n):
        text = {'90':self.chapter,'92':self.title}
        data = dict(page=n,text=text)
        nt,ni,nb = 100,200,300
        for kind,box,value,*args in self.elements:
            if kind=='text':
                nt+=1
                text[str(nt)] = value
            elif kind=='image':
                ni+=1
                if isinstance(value,dict):
                    data.setdefault('plots',{})[str(ni)] = deepcopy(value)
                else:
                    data.setdefault('images',{})[str(ni)] = dict(file=f'@/images/{value}.jpg',fit=args[1])
            else:
                nb+=1
                data.setdefault('tables',{})[str(nb)] = deepcopy(value)
        return data

    def profile(self, style, n):
        spec = self.manifest(style,n)
        imgs = [e for e in self.elements if e[0]=='image']
        plots = [201+i for i,e in enumerate(imgs) if e[3]]
        words = list(spec['text'].values())
        native = []
        for table in spec.get('tables',{}).values():
            native.append(f'原生表格 {len(table)} 行 {len(table[0])} 列')
            words.extend(c for row in table for c in row)
        return dict(name=self.name,group=self.group,use=self.use,page=n,extended=True,
                    keywords=list(self.keywords),pictures=list(range(201,201+len(imgs))),
                    decor=[],ignore=[],native='、'.join(native),plots=plots,
                    width=round(sum(map(weighted,words))))

def _el(parent, namespace, tag, **attrs):
    return ET.SubElement(parent, '{'+namespace+'}'+tag, {k:str(v) for k,v in attrs.items()})

def _transform(parent,box,namespace=A):
    x,y,w,h = (round(v*EMU) for v in box)
    xf = _el(parent,namespace,'xfrm')
    _el(xf,A,'off', x=x, y=y)
    _el(xf,A,'ext',cx=w,cy=h)

def _object(tree,kind,sid,name):
    el = _el(tree,P,kind)
    nv = {'pic':'Pic','sp':'Sp','graphicFrame':'GraphicFrame'}[kind]
    props = _el(el,P,'nv'+nv+'Pr')
    _el(props,P,'cNvPr',id=sid,name=name)
    _el(props,P,'cNv'+nv+'Pr')
    _el(props,P,'nvPr')
    return el

def _fill(parent,color):
    if color:
        _el(_el(parent,A,'solidFill'),A,'srgbClr',val=color)
    else:
        _el(parent,A,'noFill')

def _paragraph(parent,value,align,face,pt,bold,color,anchor='ctr',inset=0):
    body=_el(parent,P if parent.tag.endswith('}sp') else A,'txBody')
    form=_el(body,A,'bodyPr',anchor=anchor,wrap='square',lIns=int(inset*EMU),rIns=int(inset*EMU),tIns=0,bIns=0)
    _el(form,A,'noAutofit')
    _el(body,A,'lstStyle')
    par=_el(body,A,'p')
    pp=_el(par,A,'pPr',algn=align,marL=0,indent=0)
    _el(_el(pp,A,'lnSpc'),A,'spcPct',val=100000)
    _el(pp,A,'buNone')
    run=_el(par,A,'r')
    props=_el(run,A,'rPr',sz=round(pt*100),lang='zh-CN',b=int(bold))
    _fill(props,color)
    for family in ['latin','ea','cs']:
        _el(props,A,family,typeface=face)
    _el(run,A,'t').text=value

class NativePage:
    def __init__(self,deck,style,number,design):
        self.ink='164690'
        self.dark='123D77'
        self.tint='EFF5FC'
        self.hair='BBCEE5'
        self.body=self.bold='微软雅黑'
        self.deck=deck
        src=deck._order[SOURCE[style]-1]
        self.root=_xml(deck._parts[src])
        self.rels=_rels(deck._parts,src)
        for rel in list(self.rels):
            if not rel.get('Type').endswith('/slideLayout'):
                self.rels.remove(rel)
        self.tree=self.root.find('p:cSld/p:spTree',NS)
        # Use the blue original’s numbered tab and associated layout.
        for el in list(self.tree)[4:]:
            self.tree.remove(el)
        for el in self.root.xpath('./p:timing|./p:transition|./p:cSld/p:extLst',namespaces=NS):
            el.getparent().remove(el)
        spec=design.manifest(style,number)
        for el in list(self.tree)[2:]:
            sid=el[0][0].get('id')
            nodes=el.findall('.//a:t',NS)
            nodes[0].text=spec['text'][sid]
            for other in nodes[1:]:
                other.text=''
            if sid=='92':
                el.find('p:spPr/a:xfrm/a:ext',NS).set('cx',str(round(10.9*EMU)))
        counts={'text':100,'image':200,'table':300}
        for kind,box,value,*args in design.elements:
            counts[kind]+=1
            {'text':self.label,'image':self.picture,'table':self.table}[kind](counts[kind],box,value,*args)

    def label(self,sid,box,value,role,pt,align):
        # Keep the blue section bands.
        white='FFFFFF'
        formats={
            'title':(32,self.ink,None,True,'ctr'),
            'tab':(18,white,self.ink,True,'ctr'),
            'head':(18,self.ink,self.tint,True,'ctr'),
            'lead':(18,'25282C',self.tint,False,'l'),
            'sub':(20,self.ink,None,True,'l'),
            'body':(17,'202329',None,False,'l'),
            'note':(15,'4E5662',None,False,'l'),
            'caption':(16,self.dark,self.tint,False,'ctr'),
            'measure':(34,self.ink,None,True,'l'),
            'result':(20,white,self.ink,True,'ctr'),
            'takeaway':(20,self.ink,None,True,'ctr'),
            'question':(24,self.dark,None,True,'l'),
            'ordinal':(24,white,self.ink,True,'ctr')}
        size,color,fill,bold,alignment=formats[role]
        face=self.bold if bold else self.body
        obj=_object(self.tree,'sp',sid,'Title' if role=='title' else f'{role} {sid}')
        props=_el(obj,P,'spPr')
        _transform(props,box)
        _el(_el(props,A,'prstGeom',prst='rect'),A,'avLst')
        _fill(props,fill)
        _fill(_el(props,A,'ln'),None)
        _paragraph(obj,value,align or alignment,face,pt or size,bold,color,
                   anchor='t' if role=='body' else 'ctr',inset=.12 if fill else 0)

    def picture(self,sid,box,example,plot,fit):
        # The private source frame of a plot is also a usable image slot.
        sample='sunlit' if isinstance(example,dict) else example
        part,blob,ratio=_illustration(sample)
        self.deck._images[part]=blob
        rid=_link(self.rels,'image','../'+part.split('/',1)[1])
        obj=_object(self.tree,'pic',sid,f'研究图 {sid}')
        fill=_el(obj,P,'blipFill')
        _el(fill,A,'blip',**{'{'+R+'}embed':rid})
        scale=ratio/(box[2]/box[3])
        sides=('l','r') if (scale>1)==(fit=='cover') else ('t','b')
        amount=1-1/scale if sides[0]=='l' else 1-scale
        _el(fill,A,'srcRect',**{k:round(amount*50000) for k in sides})
        _el(_el(fill,A,'stretch'),A,'fillRect')
        props=_el(obj,P,'spPr')
        _transform(props,box)
        _el(_el(props,A,'prstGeom',prst='rect'),A,'avLst')

    def table(self,sid,box,rows,widths,numeric,pt):
        obj=_object(self.tree,'graphicFrame',sid,f'数据表 {sid}')
        _transform(obj,box,P)
        table=_el(_el(_el(obj,A,'graphic'),A,'graphicData',uri=A.rsplit('/',1)[0]+'/table'),A,'tbl')
        _el(table,A,'tblPr',firstRow=1,bandRow=0)
        grid=_el(table,A,'tblGrid')
        for w in widths:
            _el(grid,A,'gridCol',w=round(w*EMU))
        for i,row in enumerate(rows):
            tr=_el(table,A,'tr',h=round(box[3]*EMU/len(rows)))
            for j,value in enumerate(row):
                cell=_el(tr,A,'tc')
                key=i==0 or j==0
                _paragraph(cell,value,'r' if j in numeric else 'l',self.bold if key else self.body,pt,
                           key,'FFFFFF' if not i else self.dark if j==0 else '202329')
                props=_el(cell,A,'tcPr',marL=110000,marR=110000,marT=18000,marB=18000,anchor='ctr')
                for edge in ('lnL','lnR','lnT','lnB'):
                    ln=_el(props,A,edge,w=8400)
                    _fill(ln,'FFFFFF' if i==0 or edge in ('lnL','lnR') else self.hair)
                _fill(props,self.ink if i==0 else self.tint if i%2==0 else 'FFFFFF')

@lru_cache(maxsize=3)
def _illustration(name):
    from io import BytesIO
    from PIL import Image
    blob=(ASSETS/'images'/(name+'.jpg')).read_bytes()
    with Image.open(BytesIO(blob)) as im:
        ratio=im.width/im.height
    return 'ppt/media/user-'+sha256(blob).hexdigest()+'.jpg',blob,ratio

def extend_deck(deck,style):
    if style not in PRIMARY:
        return
    if len(deck._order)!=BASE[style]:
        raise ValueError('原件页数变化，无法安全装入扩展版式')
    if style=='scholar':
        renderer=Renderer(deck)
        for design in DESIGNS[style].values():
            renderer.append(design)
        return
    for n,design in DESIGNS[style].items():
        page=NativePage(deck,style,n,design)
        name=f'ppt/slides/extension{n}.xml'
        deck._order.append(name)
        deck._parts[name]=_bytes(page.root)
        deck._parts[_rels_path(name)]=_bytes(page.rels)

CLASSROOM='教学假设，西向教室外遮阳，shading-defense.json 第 6 页的九个测点，非现场观测。'
TRACE='教学模拟，room-trace.csv，间隔 5 分钟，前 6 小时包含第 6 小时整的读数。'
IDS=['A1','A2','A3','B1','B2','B3','C1','C2','C3']
OPEN=[1200,1250,1000,800,750,700,500,450,400]
CLOSED=[600,550,520,560,480,504,440,369,360]
DROP=[round(100*(a-b)/a) for a,b in zip(OPEN,CLOSED)]

def bars(x,series,y='照度 (lx)',xlabel='测点',source=CLASSROOM):
    return dict(kind='bar',x=x,x_title=xlabel,y_title=y,source=source,
                series=[dict(name=k,values=v) for k,v in series.items()])

CHANGE=bars(IDS,{'降幅':DROP},'降幅 (%)')
AFTER=bars(IDS,{'展开后':CLOSED})
PAIR=bars(IDS,{'收起':OPEN,'展开':CLOSED})
CURVE=dict(kind='line',file='@/room-trace.csv',x_column='时间',columns=['参考','估计'],
           x_title='时间 (h)',y_title='室温 (℃)',source=TRACE)

def common_pages():
    # Shared slots keep the same IDs in both families except for the native heading.
    d=Layout('论文首页与研究定位','文献','左侧放论文首页或图文摘要，右侧交代出处、研究对象和核心问题。','西向教室的窗外遮阳',
             ('论文首页','文献导读','图文摘要','组会精读'))
    d.image('sunlit',.54,1.26,6.08,4.96)
    d.text('西向教室的外遮阳设计',6.96,1.22,5.81,.66,'question',24)
    d.text('课程设计报告，教学假设案例',6.97,2.00,5.78,.49,'note',16)
    d.point(6.97,2.91,5.73,'研究对象','西向教室里九张课桌的桌面照度。按离窗距离分为窗侧、中区和内侧。',1.58)
    d.point(6.97,4.76,5.73,'研究问题','展开窗外百叶后，窗侧照度会降低多少？内侧还剩多少照度？',1.65)
    d.result('先读每个座位的照度变化，再看展开百叶后各处的照度。',False)
    yield d

    d=Layout('主图与三点批注','文献','主图占左侧三分之二，右边逐项说明对象、关键读数和解释边界。','九个座位的照度变化',
             ('一图三点精读','逐项解读','主图批注'))
    d.image(CHANGE,.53,1.44,8.0,4.8)
    for i,(label,s) in enumerate([('01   读图方法','A、B、C 依次代表窗侧、中区和内侧，每组有三个座位。'),('02   最大降幅','窗侧中排 A2 从 1,250 lx 降到 550 lx，降幅为 56%。'),('03   判断边界','照度变化只能说明桌面明暗，眩光感受还需单独调查。')]):
        d.point(8.88,1.28+i*1.79,3.91,label,s,1.70)
    d.result('在这组教学假设中，窗侧三处的降幅均高于中区和内侧。')
    yield d

    d=Layout('双图精读','文献','并排展示两幅原图或图表，下方分别注明统计口径和主要读数。','降幅与剩余照度',
             ('双图精讲','双图精读对照'))
    for i,(title,spec,summary) in enumerate([('相对降幅',CHANGE,'A2 的降幅最大，接近收起时照度的六成。'),('展开后的桌面照度',AFTER,'C3 的照度最低，展开后仅为 360 lx。')]):
        x=.54+i*6.24
        d.text(title,x,1.2,6.0,.56,'tab')
        d.image(spec,x,1.94,6,3.55)
        d.text(summary,x,5.66,6,.65,'body',16,'ctr')
    d.result('教学算例中，降幅最大的座位与遮阳后最暗的座位分属不同区域。',False)
    yield d

    d=Layout('四图分区判读','文献','两行两列，每幅图紧邻一句解释，适合按面板顺序拆解论文。','从遮阳场景到测点读数',
             ('四图精读','四联图','图组精读'))
    for i,(label,text,image) in enumerate([
        ('A   午后西晒','观察靠窗课桌上的直射光斑。','sunlit'),
        ('B   展开百叶','在相同视角下核对受光区域。','shaded'),
        ('C   叶片构造','记录叶片角度和窗外遮挡。','louvers'),
        ('D   窗侧降幅','三个测点中，A2 的降幅最大。',bars(IDS[:3],{'降幅':DROP[:3]},'降幅 (%)'))]):
        x=.54+6.25*(i%2)
        y=1.34+2.62*(i//2)
        d.image(image,x,y,3.75,2.19,plot=True)
        d.text(label,x+3.94,y+.12,2.10,.51,'sub',17)
        d.text(text,x+3.94,y+.83,2.05,1.30,'body',16)
    d.result('前三幅为场景示意，柱图取自三个窗侧座位的教学假设。',False)
    yield d

    d=Layout('文献证据矩阵','文献','按材料逐行比较研究对象、证据和不足，将未解问题放在表下。','哪些证据能支持遮阳判断？',
             ('文献综述','证据矩阵','研究现状'))
    d.lead('资料范围','课程设计报告中的场景示意、测点假设和验证计划')
    d.table([['材料','比较对象','能回答的问题','仍缺少的证据'],
             ['场景示意','百叶收起与展开','哪些座位可能受到直射光？','现场的光斑位置'],
             ['构造示意','叶片与窗框','需要记录哪些安装参数？','实际叶片角度'],
             ['测点算例','九张课桌','各处照度分别下降多少？','同条件下的实测值'],
             ['验证计划','窗侧与内侧','如何排除天空变化的影响？','同步室外照度记录']],
            .54,2.16,[2.1,2.9,4.2,3.05],3.84)
    d.result('现场复测时，需同步记录室外照度和百叶状态。')
    yield d

    d=Layout('参数与实验条件','方法','左侧原生参数表，右侧一幅场景或装置图并附解释。','教室照度的测量条件',
             ('实验设置','实验条件','参数表'))
    d.table([['条件','设定或记录方法'],['测点','三列三排，共九张课桌'],['测量面','各测点的同一桌面位置'],['遮阳状态','收起、展开各记录一次'],['室内照明','两次记录保持一致'],['室外条件','同步测量室外照度']],
            .54,1.37,[1.88,4.54],4.89)
    d.image('louvers',7.29,1.36,5.5,3.19,plot=True)
    d.point(7.29,4.87,5.5,'叶片角度','每次调整后记录角度，保留窗框和叶片的相对位置，方便重复测量。',1.54)
    d.result('以上为教学实验设计，尚未开展现场测量。',False)
    yield d

    d=Layout('考核指标对照','验收','逐行核对任务书、完成情况和证据位置，区分已交付与待验证。','外遮阳方案的验收进度',
             ('结题考核','验收表','考核指标','任务书'))
    d.lead('核对范围','本次只检查方案设计和计算材料，现场验证单独列项。')
    d.table([['考核项','任务书要求','目前完成情况','核对依据'],
             ['测点设置','覆盖三个区域','每区选取三个测点','测点编号表'],
             ['工况对照','比较两种状态','九组假设读数已配对','照度记录表'],
             ['照度核算','逐点计算相对降幅','已复核九项计算','计算清单'],
             ['现场验证','复测相同位置','尚未测量','未取得测量记录'],
             ['使用反馈','调查眩光感受','尚未调查','未取得调查记录']],
            .54,2.11,[2.04,3.39,4.0,2.82],4.08)
    d.result('模拟验收中，计算资料已齐备，现场效果仍待验证。',False)
    yield d

    d=Layout('经费收支总表','经费','展示预算、到账、实际支出与余额，侧栏解释待支事项。','外遮阳试验经费收支',
             ('经费汇总','收支总表','经费执行'))
    d.text('模拟项目收支（万元）',.55,1.29,7.44,.52,'sub')
    d.table([['经费来源','预算','到账','支出','余额'],['课题拨款','12.00','10.00','8.50','1.50'],['单位配套','6.00','6.00','4.20','1.80'],['合计','18.00','16.00','12.70','3.30']],
            .55,2.03,[2.23,1.48,1.48,1.48,1.48],3.65,(1,2,3,4))
    d.text('3.30 万元',9.37,1.75,3.37,.83,'measure',32)
    d.text('已到账资金余额',9.38,2.64,3.35,.52,'sub',18)
    d.text('课题拨款还差 2 万元。安排现场测试时，应先核对可用余额。',9.38,3.52,3.36,2.09,'body')
    d.result('本表按到账额减实际支出计算余额。所有金额均为教学假设。',False)
    yield d

    d=Layout('经费预算明细','经费','按科目分列预算、支出、差额和原因，金额右对齐。','项目预算与实际支出',
             ('经费明细','预算执行','支出明细'))
    d.text('分项支出（万元，模拟数据）',.54,1.18,12.25,.52,'sub',19)
    d.table([['科目','预算','已支出','预算差额','差额说明'],
             ['测量设备','7.00','6.50','0.50','照度计采购价格低于预算'],
             ['样窗及材料','4.50','4.00','0.50','部分构件沿用现有材料'],
             ['现场测试','3.00','0.80','2.20','第二轮测试尚未开展'],
             ['数据处理','2.00','1.20','0.80','待复测后整理全年记录'],
             ['差旅','1.50','0.20','1.30','现场行程尚未执行完毕'],
             ['合计','18.00','12.70','5.30','含未到账的 2 万元']],
            .54,1.93,[2.4,1.65,1.76,1.93,4.51],4.29,(1,2,3),15.5)
    d.result('预算差额为 5.30 万元，其中已到账可用的资金为 3.30 万元。')
    yield d

    d=Layout('三课题分工','项目','横向比较三个小组的任务、交付件和共同目标。','三个小组如何分工？',
             ('课题分工','任务分解','项目分工'))
    d.lead('共同目标','用同一套测点编号连接窗外构造、照度记录和座位反馈。')
    for i,(name,item,detail,out) in enumerate([
        ('建筑组','确定试验工况','核对窗户朝向，固定叶片角度，并记录室内照明状态。','窗户构造及工况记录'),
        ('测量组','采集照度数据','在相同课桌位置重复测量，逐一记录时间和室外照度。','配对测量数据'),
        ('分析组','核对各区差异','按测点计算相对降幅，并将照度变化与使用反馈分开报告。','分区结果及局限')]):
        x=.54+i*4.16
        d.text(name,x,2.25,3.93,.61,'tab')
        d.text(item,x,3.24,3.93,.52,'sub',20,'ctr')
        d.text(detail,x+.16,4.00,3.61,1.67,'body')
        d.text(out,x,5.83,3.93,.65,'caption')
    d.text('三组资料均按日期、工况和测点编号归档。',.54,6.76,12.25,.42,'note',15,'ctr')
    yield d

    d=Layout('四阶段技术路线','方法','从左到右按顺序排四个阶段，每步分别交代具体操作和产出。','外遮阳效果的验证步骤',
             ('四步流程','实验流程','四阶段路线'))
    d.text('每次只改变百叶状态，保持课桌位置与室内照明不变',.54,1.33,12.25,.68,'question',23,'ctr')
    for i,(name,body,out) in enumerate([
        ('布置测点','按离窗距离和所在排数，给九张课桌编号。','测点平面图'),
        ('记录基准','收起百叶，测量桌面照度及室外照度。','基准记录'),
        ('复测照度','展开百叶，在相同位置重复两项测量。','配对读数'),
        ('逐点核算','用照度差除以基准值，比较各区的降幅。','分区对照表')]):
        x=.54+i*3.12
        d.text('%02d'%(i+1),x,2.32,2.87,.78,'measure',34)
        d.text(name,x,3.22,2.87,.53,'tab')
        d.text(body,x+.04,4.06,2.8,1.38,'body',16)
        d.text(out,x,5.66,2.87,.58,'caption')
    d.result('若两次测量的室外光照差异过大，应另选时段复测。',False)
    yield d

    d=Layout('研究局限与验证','讨论','每行对应一条局限、可能影响及补充验证办法。','哪些情况会改变遮阳判断？',
             ('研究局限','问题与展望','改进措施'))
    for x,w,t in [(.54,2.31,'影响因素'),(3.07,4.5,'对结论的影响'),(7.8,4.99,'下一步验证')]:
        d.text(t,x,1.31,w,.61,'tab')
    for i,(k,issue,action) in enumerate([
        ('天空变化','前后室外光照不同，可能高估或低估遮阳效果。','同步记录室外照度，只比较光照条件相近的时段。'),
        ('测点范围','九个座位无法代表所有朝向和窗型的教室。','在另一间朝向相同的教室重复测量，再扩展到其他朝向。'),
        ('主观感受','桌面照度没有直接反映学生视野中的眩光。','按座位收集眩光反馈，与对应时段的照度记录配对。')]):
        y=2.24+i*1.52
        d.text(k,.54,y,2.31,1.11,'head')
        d.text(issue,3.11,y+.08,4.41,1.15,'body')
        d.text(action,7.84,y+.08,4.92,1.15,'body')
    yield d

    d=Layout('整幅主图','结果','一张宽图独占正文，保留图例及坐标，图下只写一句判断。','各测点遮阳前后的桌面照度',
             ('通栏大图','单图展示','横向大图'))
    d.image(PAIR,.64,1.26,12.05,5.05)
    d.result('教学算例中，内侧后排 C3 的降幅最小，展开后的照度也最低。',False)
    yield d

    d=Layout('主曲线与局部窗口','结果','左侧完整时间序列，右侧放大同源区间，下方对应具体读数。','启动误差集中在前六小时',
             ('局部窗口','主图放大','时序放大'))
    for x,w,t,curve,c in [(.54,7.47,'全程 72 小时',CURVE,'启动时，估计值比参考值低 2.40 ℃。'),
                          (8.31,4.48,'启动后 6 小时',{'zoom_of':201,'window':[0,6]},'第 6 小时，两者相差 0.06 ℃。')]:
        d.text(t,x,1.27,w,.57,'head')
        d.image(curve,x,1.99,w,3.86)
        d.text(c,x,6.00,w,.54,'sub',17,'ctr')
    d.text('教学模拟每 5 分钟记录一次室温，右图选取左图开头的 73 个读数。',.54,6.78,12.25,.4,'note',15,'ctr')
    yield d

    d=Layout('研究问题与创新','背景','左侧展示研究场景，右侧交代局限、改动与可检验预期。','全班平均值能反映每个座位吗？',
             ('科学问题','研究缺口','创新设计'))
    d.text('如果只报告平均降幅，会漏掉哪些座位？',.54,1.45,12.25,.78,'question',27,'ctr')
    d.image('shaded',.56,2.57,5.77,3.32)
    for i,(t,b) in enumerate([('现有局限','全班均值会掩盖靠窗与内侧座位的差异。'),('设计改动','逐点保留遮阳前后的照度，同时报告相对降幅。'),('可检验预期','降幅最大的座位，未必是遮阳后照度最低的位置。')]):
        y=2.50+i*1.29
        d.text(t,6.7,y,1.71,.54,'tab',16)
        d.text(b,8.65,y,4.14,1.19,'body')
    d.result('算例采用假设值，实际降幅需在同一位置测量两次才能确定。',False)
    yield d

    d=Layout('三节导览','目录','短报告按三个问题展开，右侧预告关键证据。','教室外遮阳研究提纲',('三章目录','简短目录','三节提纲'))
    for i,(t,b) in enumerate([('西晒与遮阳','窗边的直射光落在哪里？'),('不同座位的照度','哪张课桌的照度降幅最大？'),('现场复测计划','如何区分天气和百叶的作用？')]):
        y=1.72+1.66*i
        d.text('%02d'%(i+1),.64,y,.92,.92,'ordinal')
        d.text(t,1.88,y-.06,4.72,.54,'sub',21)
        d.text(b,1.88,y+.57,4.92,.69,'body',16)
    d.image('louvers',6.96,1.49,5.82,5.31,fit='cover')
    yield d


def _designs():
    blue=dict(enumerate(common_pages(),BASE['academic']+1))
    tags={}
    counts={}
    for row in blue.values():
        sec=tags.setdefault(row.group,len(tags)+1)
        counts[sec]=counts.get(sec,0)+1
        row.chapter=f'{sec}.{counts[sec]}'
    # Pair the purpose only. Never reuse the blue coordinates, typography
    # or text-slot assignments in a Scholar slide.
    catalog={n-56:row for n,row in blue.items()}
    catalog.update({
        34: Layout('研究场景与关键追问', '背景', "", "", ('场景引入', '研究动机')),
        35: Layout('改造前后同视角', '方法', "", "", ('改造前后', '前后对照', '方案对比')),
        36: Layout('三图并列与短评', '方法', "", "", ('三图对照', '三图短评', '三幅证据')),
        37: Layout('研究路线矩阵', '方法', "", "", ('技术路线', '方法矩阵', '三列技术路线')),
        38: Layout('数值定义与计算示例', '方法', "", "", ('指标定义', '计算示例', '数值推导')),
        39: Layout('分区样本与编号', '方法', "", "", ('样本分组', '测点分布')),
        40: Layout('原始读数与核算', '结果', "", "", ('读数表', '数据表', '表格')),
        41: Layout('三指标同口径对照', '结果', "", "", ('三图并列', '三项指标', '分组柱图')),
        42: Layout('主结果与两项读数', '结果', "", "", ('极值比较', '主结果')),
        43: Layout('方法图逐项解读', '方法', "", "", ('方法图', '单图精读', '结构解读')),
        44: Layout('全程误差与时段统计', '结果', "", "", ('曲线与统计表', '时间序列', '误差分析')),
        45: Layout('三阶段复测时间表', '计划', "", "", ('时间轴', '实验计划', '三阶段计划')),
        46: Layout('代表作与个人贡献', '贡献', "", "", ('贡献说明', '代表作详解', '成果归属')),
        47: Layout('结论与适用边界', '讨论', "", "", ('讨论边界', '结论与限制')),
        48: Layout('文献与成果清单', '贡献', "", "", ('论文清单', '成果清单', '参考文献', '专利清单')),
        49: Layout('双路径汇合', '方法', "", "", ('并行验证', '双路径', '证据汇合')),
        50: Layout('答辩问题与补充证据', '答辩', "", "", ('问答', '补充证据', '答疑')),
    })
    return {'scholar':red_designs(catalog),'academic':blue}


DESIGNS=_designs()
