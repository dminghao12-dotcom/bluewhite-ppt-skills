"""Compose Scholar variants from the verified presentation's own editable objects.

A source is a (slide number, shape id) pair. No donor text, logos, original
research images or external links are carried into the new content slots.
"""
from contextlib import contextmanager
from copy import deepcopy

from lxml import etree as ET

from template_package import A, P, R, NS, _bytes, _xml, _rels, _target, _link, _rels_path
from template_slots import EMU, weighted, paragraphs, EMBED

W = 12.26
X = .535
RED = 'A40808'
KEY = 'C00000'
NAVY = '002060'
INK = '090909'
WHITE, GOLD = 'FFFFFF','FFFF00'
BOLD, MED, HEAVY = ['思源黑体 CN '+s for s in ('Bold','Medium','Heavy')]


def _run(s):
    if isinstance(s,list):
        return [_run(item) for item in s]
    if '*' not in s:
        return s
    assert s.count('*')%2==0, s
    return {'runs':s.split('*')}


def _text(item):
    if isinstance(item,list):
        return ''.join(map(_text,item))
    return ''.join(item['runs']) if isinstance(item,dict) else item


class Page:
    """Keep the teaching example and the empty slot plan derived from the same objects."""
    def __init__(self, n, base, section, title, use):
        self.name,self.group,self.keywords=base.name,base.group,base.keywords
        self.use,self.n,self.title,self.chapter=use,n,title,section
        self.ops=[]
        self.data={'page':n,'text':{}}
        self.sources=set()
        self.plots=[]
        self.decor=[]
        self.pics=[]
        self.counter=100
        if n==33:
            self.agenda()
            return
        self.copy(7,2)
        # A true pair of centred number/title fields in a native group.
        num_box,title_box=heading_boxes(section,title)
        with self.grouped('章节与页题'):
            self.t(section,*num_box,'num',sid=7)
            self.t(title,*title_box,'title',sid=8)

    def manifest(self,style,n):
        assert style=='scholar' and n==self.n
        return deepcopy(self.data)

    def profile(self,style,n):
        words=sum(weighted(_text(v)) for v in self.data['text'].values())
        tables=[]
        for rows in self.data.get('tables',{}).values():
            words+=sum(weighted(cell) for row in rows for cell in row)
            tables.append(f'原生表格 {len(rows)} 行 {len(rows[0])} 列')
        return dict(page=n,name=self.name,group=self.group,use=self.use,extended=True,
                    pictures=self.pics,plots=self.plots,decor=self.decor,ignore=[],
                    keywords=list(self.keywords),width=round(words),native='、'.join(tables),
                    source_pages=sorted(self.sources))

    @contextmanager
    def grouped(self,name):
        self.ops.append(('begin',name))
        yield
        self.ops.append(('end',))

    def copy(self,page,id,*box,decor=None):
        self.sources.add(page)
        if decor:
            self.decor.append(decor)
        self.ops.append(('copy',(page,id),box,decor))

    def t(self,value,x,y,w,h,role='body',size=None,align=None,*,sid=None,space=None):
        if sid is None:
            self.counter+=1
            sid=self.counter
        assert str(sid) not in self.data['text']
        self.data['text'][str(sid)] = _run(value)
        self.sources.add(ROLES[role][0])
        self.ops.append(('type',sid,(x,y,w,h),role,size,align,space))

    def figure(self,figure,x,y,w,h,plot=False,fit='contain',edge=True):
        sid=201+len(self.pics)
        self.pics.append(sid)
        if plot or isinstance(figure,dict):
            self.plots.append(sid)
        if isinstance(figure,dict):
            self.data.setdefault('plots',{})[str(sid)]=deepcopy(figure)
        else:
            file=figure if figure.startswith('@/') else '@/images/'+figure+'.jpg'
            self.data.setdefault('images',{})[str(sid)]={'file':file,'fit':fit}
        self.ops.append(('photo',sid,(x,y,w,h),edge))
        self.sources.add(7 if edge else 9)

    def table(self,rows,x,y,widths,h,accent=2,pt=16):
        assert all(len(r)==len(widths) for r in rows)
        sid=301+len(self.data.get('tables',{}))
        self.data.setdefault('tables',{})[str(sid)]=rows
        self.ops.append(('table',sid,(x,y,sum(widths),h),widths,accent,pt))
        self.sources.add(11)

    def lead(self,tag,body,y=1.09):
        with self.grouped('研究主题与提要'):
            self.copy(7,10,1.35,y,11.44,.92)
            self.copy(7,12,.54,y+.074,1.618,.755)
            self.t(tag.split('/'),.587,y+.02,1.48,.811,'white',20,space=99)
            self.t(body,2.37,y+.016,10.13,.89,'lead',20,space=119)

    def double(self,a,b):
        with self.grouped('研究与成果'):
            self.copy(10,9)
            for i,(key,body) in enumerate((a,b)):
                y=1.24+.60*i
                self.copy(10,11 if i==0 else 18)
                self.copy(10,17 if i==0 else 21)
                self.t(key,.715,y-.04,1.125,.54,'white',23)
                self.t(body,2.34,y-.05,10.26,.54,'lead',19)

    def question(self,label,body,y=2.105):
        self.t(label+'　*'+body+'*',.54,y,12.24,.53,'question')

    def statement(self,txt,y=1.09,h=1.21,pt=20):
        with self.grouped('研究依据'):
            self.copy(15,73,X,y,W,h)
            self.t(txt,.735,y+.035,11.87,h-.07,'square',pt,space=114)

    def panel(self,x,y,w,h,text=None,tabwidth=None):
        self.copy(7,16,x,y,w,h)
        if text:
            self.plate(text,x+w/2,y,tabwidth or min(w-.39,3.86))

    def plate(self,text,cx,y,w):
        with self.grouped('斜签栏题'):
            self.copy(7,18,cx-w/2,y-.22,w,.44)
            self.t(text,cx-w/2+.07,y-.24,w-.14,.48,'white',20)

    def seal(self,text,cx,y,width=2.42):
        with self.grouped('原稿卷轴栏题'):
            self.copy(4,45,cx-width*.46,y+.405,width*.92,.214)
            self.copy(4,30,cx-width/2,y,width,.472)
            self.t(text,cx-width/2+.03,y-.025,width-.06,.52,'white',20)

    def numbered(self,i,txt,x,y,w,h,pt=18):
        with self.grouped('编号解读'):
            top=y+(h-.48)/2
            self.copy(4,32,x,top,.48,.48)
            self.t(str(i).zfill(2),x-.01,top,.50,.48,'ord',17)
            self.copy(4,43,x+.538,top+.115,.25,.25)
            self.t(txt,x+.905,y,w-.905,h,'body',pt,space=114)

    def inset(self,txt,x,y,w,h,pt=17,role='bullet'):
        with self.grouped('证据说明'):
            self.copy(10,31,x,y,w,h)
            self.t(txt,x+.102,y+.015,w-.204,h-.03,role,pt,space=110)

    def cap(self,text,x,y,w,h=.44,pt=17):
        with self.grouped('图注'):
            self.copy(9,70,x,y,w,h)
            self.t(text,x+.034,y,w-.068,h,'red',pt)

    def arrow(self,x,y,vertical=False):
        self.copy(9,74 if vertical else 89,x,y,.24,.20)

    def foot(self,txt,mode='gold',tag=''):
        with self.grouped('结论与适用范围'):
            if mode=='gold':
                self.copy(10,25)
                self.t(txt,.665,6.476,12.0,.568,'gold',23)
            elif mode=='plain':
                self.t(txt,.56,6.524,12.22,.57,'red',23)
            elif mode=='flag':
                for k in (24,19,25):
                    self.copy(13,k)
                self.t(tag.split('/'),.73,5.875,1.18,.966,'red',23,space=100)
                self.t(txt,2.07,5.992,10.53,1.02,'flag',21,space=116)
            elif mode=='stripe':
                self.copy(15,100,decor=801)
                self.copy(15,15)
                self.t(txt,.51,6.09,12.07,.91,'stripe',19,space=114)
            else:
                raise ValueError(mode)

    def agenda(self):
        # Copy the real title band. The three entries retain the native
        # translucent background, separator and chapter number.
        self.copy(2,135,decor=801)
        self.copy(2,14,0,0,4.316,7.5)
        self.sources.add(2)
        self.ops.append(('contents',))
        self.data['text']['47']='CONTENTS'
        for i,txt in enumerate(['采光与遮阳','测点与计算','结果与验证']):
            y=1.44+1.88*i
            with self.grouped('目录项'):
                self.copy(2,101,5.60,y,6.80,.85)
                self.copy(2,104,7.12,y+.14,.0,.57)
                self.t(str(i+1).zfill(2),5.83,y+.044,1.05,.74,'tocnum',31)
                self.t(txt,7.51,y+.044,4.52,.74,'toc',30,'l')

# Donor of the native text frame/paragraph; size, default colour, highlighted
# colour, and alignment. Shape properties and bullets come from the source.
ROLES={
 'title': (7,8,32,RED,RED,'ctr'),
 'num': (4,7,32,RED,RED,'ctr'),
 'lead':(7,11,20,INK,KEY,'l'),
 'body':(7,23,18,INK,KEY,'l'),
 'center':(7,30,18,INK,KEY,'ctr'),
 'white':(7,19,20,WHITE,GOLD,'ctr'),
 'ord':(4,33,18,WHITE,GOLD,'ctr'),
 'square':(11,11,20,INK,KEY,'l'),
 'bullet':(10,32,16,INK,KEY,'l'),
 'check':(15,95,18,INK,KEY,'l'),
 'red':(7,17,22,RED,KEY,'ctr'),
 'blue':(13,11,23,NAVY,KEY,'ctr'),
 'question':(9,16,23,RED,NAVY,'ctr'),
 'gold':(10,26,23,GOLD,WHITE,'ctr'),
 'flag':(13,27,21,WHITE,GOLD,'l'),
 'stripe':(15,16,19,WHITE,GOLD,'l'),
 'tocnum':(2,102,32,RED,RED,'ctr'),
 'toc':(2,103,32,RED,RED,'l'),
}

def _locate(el):
    for query in ['p:grpSpPr/a:xfrm','p:spPr/a:xfrm','p:xfrm']:
        t=el.find(query,NS)
        if t is not None:
            return t
    raise ValueError('组件未找到原生坐标')

def _place(el,box):
    if not box:
        return
    t=_locate(el)
    for name,attrs,vals in [('off',('x','y'),box[:2]),('ext',('cx','cy'),box[2:])]:
        part=t.find('a:'+name,NS)
        for key,value in zip(attrs,vals):
            part.set(key,str(round(value*EMU)))


def _retype(body,val,role,size=None,align=None,spacing=None):
    _,_,pt,main,highlight,alignment=ROLES[role]
    pr=body.find('a:bodyPr',NS)
    pr.attrib.clear()
    for node in list(pr):
        pr.remove(node)
    pr.attrib.update(dict(anchor='ctr',wrap='square',lIns='0',rIns='0',tIns='0',bIns='0'))
    ET.SubElement(pr,'{'+A+'}noAutofit')
    old=paragraphs(body)[0]
    for p in list(body):
        if p.tag=='{'+A+'}p':
            body.remove(p)
    for item in val if isinstance(val,list) else [val]:
        p=ET.SubElement(body,'{'+A+'}p')
        src=old.find('a:pPr',NS)
        pp=deepcopy(src) if src is not None else ET.Element('{'+A+'}pPr')
        p.append(pp)
        pp.set('algn',align or alignment)
        for el in list(pp):
            if ET.QName(el).localname in ('lnSpc','spcBef','spcAft','defRPr','tabLst'):
                pp.remove(el)
        bullet=pp.find('a:buChar',NS) is not None
        if not bullet:
            pp.set('marL','0')
            pp.set('indent','0')
            if pp.find('a:buNone',NS) is None:
                ET.SubElement(pp,'{'+A+'}buNone')
        sp=ET.Element('{'+A+'}lnSpc')
        ET.SubElement(sp,'{'+A+'}spcPct',val=str((spacing or 105)*1000))
        pp.insert(0,sp)
        for j,value in enumerate(item.get('runs') if isinstance(item,dict) else [item]):
            emph=j%2==1
            r=ET.SubElement(p,'{'+A+'}r')
            rp=ET.SubElement(r,'{'+A+'}rPr',lang='zh-CN',sz=str(round(100*(size or pt))))
            color=highlight if emph else main
            ET.SubElement(ET.SubElement(rp,'{'+A+'}solidFill'),'{'+A+'}srgbClr',val=color)
            face=HEAVY if role=='title' else MED if role in ('body','center','bullet','check') and not emph else BOLD
            if role in ('title','num'):
                rp.set('b','1')
            for fam in ('latin','ea','cs'):
                font=face
                if fam=='latin' and role in ('num','ord','tocnum'):
                    font='Arial Black' if role=='num' else 'Times New Roman'
                ET.SubElement(rp,'{'+A+'}'+fam,typeface=font)
            ET.SubElement(r,'{'+A+'}t').text=value


class Renderer:
    def __init__(self,deck):
        self.deck=deck
        self.sources={}
        for n in (2,3,4,6,7,9,10,11,13,15,16):
            path=deck._order[n-1]
            root=_xml(deck._parts[path])
            elements={int(nv.get('id')):nv.getparent().getparent() for nv in root.findall('.//p:cNvPr',NS)}
            self.sources[n]=(root,elements,{r.get('Id'):_target(path,r) for r in _rels(deck._parts,path)})

    def clone(self,source,box=None,sid=None,keep_media=False):
        n,k=source
        el=deepcopy(self.sources[n][1][k])
        _place(el,box)
        for i,nv in enumerate(el.findall('.//p:cNvPr',NS)):
            self.next_id+=1
            nv.set('id',str(sid if i==0 and sid is not None else self.next_id))
            nv.set('name',f'原页{n} 组件{k} · {nv.get("id")}')
            for attr in ('title','descr'):
                nv.attrib.pop(attr,None)
            for ext in list(nv):
                nv.remove(ext)
        for link in el.xpath('.//a:stCxn|.//a:endCxn|.//a:hlinkClick|.//a:hlinkHover',namespaces=NS):
            link.getparent().remove(link)
        if keep_media:
            for node in el.iter():
                for key,old in node.attrib.items():
                    if key.startswith('{'+R+'}'):
                        target=self.sources[n][2][old]
                        if not target.startswith('ppt/media/'):
                            raise ValueError('非装饰性关联')
                        node.set(key,_link(self.rels,'image','../'+target[4:]))
        return el

    def copy(self,source,box,sid):
        el=self.clone(source,box,sid,sid is not None)
        if any((t.text or "").strip() for t in el.findall(".//a:t",NS)):
            raise ValueError(f'原页文字不能作为装饰复用 {source}')
        self.parent.append(el)

    def contents(self):
        el=self.clone((2,44))
        off=_locate(el).find('a:off',NS)
        off.set('x',str(int(off.get('x'))+round(.01*EMU)))
        label=next(s for s in el.findall('.//p:sp',NS) if s.find('.//a:t',NS) is not None)
        label[0][0].set('id','47')
        self.parent.append(el)

    def begin(self,name):
        # Transforms use the same coordinates as their children. Tight bounds
        # keep moving and rescaling a block in PowerPoint predictable.
        el=self.clone((7,12))
        for x in list(el)[2:]:
            el.remove(x)
        el[0][0].set('name',name)
        self.parent.append(el)
        self.parent=el

    def end(self):
        coords=[]
        for child in list(self.parent)[2:]:
            xf=_locate(child)
            off=xf.find('a:off',NS)
            ext=xf.find('a:ext',NS)
            x,y,w,h=int(off.get('x')),int(off.get('y')),int(ext.get('cx')),int(ext.get('cy'))
            coords.append((x,y,x+w,y+h))
        x=min(v[0] for v in coords)
        y=min(v[1] for v in coords)
        w=max(v[2] for v in coords)-x
        h=max(v[3] for v in coords)-y
        t=_locate(self.parent)
        for node in ('off','chOff'):
            t.find('a:'+node,NS).attrib.update(dict(x=str(x),y=str(y)))
        for node in ('ext','chExt'):
            t.find('a:'+node,NS).attrib.update(dict(cx=str(w),cy=str(h)))
        self.parent=self.parent.getparent()

    def type(self,sid,box,role,size,align,space):
        el=self.clone(ROLES[role][:2],box,sid)
        el[0][0].set('name',{'title':'页标题','num':'页标题编号'}.get(role, f'学者红文字 {sid}'))
        _retype(el.find('p:txBody',NS),self.design.data['text'][str(sid)],role,size,align,space)
        self.parent.append(el)

    def photo(self,sid,box,edge):
        el=self.clone((7,25) if edge else (9,5122),box,sid)
        fill=el.find('p:blipFill',NS)
        fill.clear()
        # The artwork used in a sample is injected by the standard fill pass.
        # A neutral, existing media resource is used for the unfilled frame.
        donor=self.sources[7][1][25].find('p:blipFill/a:blip',NS).get(EMBED)
        target=self.sources[7][2][donor]
        rid=_link(self.rels,'image','../'+target[4:])
        ET.SubElement(fill,'{'+A+'}blip',{EMBED:rid})
        ET.SubElement(ET.SubElement(fill,'{'+A+'}stretch'),'{'+A+'}fillRect')
        el[0][0].set('name',f'证据图 {sid}')
        self.parent.append(el)

    def table(self,sid,box,widths,accent,pt):
        rows=self.design.data['tables'][str(sid)]
        obj=self.clone((11,10),box,sid)
        tbl=obj.find('.//a:tbl',NS)
        grid=tbl.find('a:tblGrid',NS)
        grid.clear()
        for w in widths:
            ET.SubElement(grid,'{'+A+'}gridCol',w=str(round(w*EMU)))
        originals=tbl.findall('a:tr',NS)
        for r in originals:
            tbl.remove(r)
        for i,row in enumerate(rows):
            tr=ET.SubElement(tbl,'{'+A+'}tr',h=str(round(EMU*box[3]/len(rows))))
            cells=originals[0 if not i else 1+(i-1)%2].findall('a:tc',NS)
            for j,value in enumerate(row):
                colored=j==accent
                cell=deepcopy(cells[2 if colored else 1])
                tr.append(cell)
                cp=cell.find('a:tcPr',NS)
                cp.attrib.update(dict(marL='35560',marR='35560',marT='0',marB='0',anchor='ctr'))
                body=cell.find('a:txBody',NS)
                _retype(body,value,'gold' if i==0 else 'red' if colored else 'lead',
                        min(pt+2,19) if i==0 else pt,'ctr',100)
                for t in body.findall('a:p/a:r/a:rPr',NS):
                    t.find('a:latin',NS).set('typeface','Times New Roman')
                    t.set('b','1')
        self.parent.append(obj)

    def append(self,design):
        self.design=design
        self.next_id=1000
        source=2 if design.n==33 else 7
        src=self.deck._order[source-1]
        self.root=deepcopy(self.sources[source][0])
        self.rels=_rels(self.deck._parts,src)
        for rel in list(self.rels):
            if not rel.get('Type').endswith('/slideLayout'):
                self.rels.remove(rel)
        for x in self.root.xpath('./p:timing|./p:transition|./p:cSld/p:extLst',namespaces=NS):
            x.getparent().remove(x)
        self.parent=self.root.find('p:cSld/p:spTree',NS)
        for el in list(self.parent)[2:]:
            self.parent.remove(el)
        for action,*args in design.ops:
            getattr(self,action)(*args)
        name='ppt/slides/extension%d.xml'%design.n
        self.deck._order.append(name)
        self.deck._parts[name]=_bytes(self.root)
        self.deck._parts[_rels_path(name)]=_bytes(self.rels)


def heading_boxes(number, title):
    """Keep the original 32 pt pair centred as the two fields change length."""
    nw=max(.99, weighted(number)*.30+.25)
    tw=weighted(title)*32/72+.26
    if nw+tw+.16 > 11.94 or len(number)>6:
        raise ValueError('学者红页题或章号过长，请保留短题并将解释放入正文')
    left=(40/3-tw-nw-.16)/2
    return [(left,.095,nw,.68),(left+nw+.16,.095,tw,.68)]


def recenter(root,values=None):
    for el in root.findall('p:cSld/p:spTree/p:grpSp',NS):
        if el[0][0].get('name')=='章节与页题':
            group=el
            break
    else:
        return
    items=list(group)[2:]
    if len(items)!=2 or [v[0][0].get('id') for v in items]!=['7','8']:
        raise ValueError('学者红标题分组与模板不符')
    labels=[''.join(v.xpath('.//a:t/text()',namespaces=NS)) for v in items] if values is None else values
    boxes=heading_boxes(*labels)
    for el,box in zip(items,boxes):
        _place(el,box)
    # Child transforms are in slide coordinates, matching the XML produced by end().
    xf=_locate(group)
    lo,hi=(_locate(el) for el in items)
    left=int(lo.find('a:off',NS).get('x'))
    right=int(hi.find('a:off',NS).get('x'))+int(hi.find('a:ext',NS).get('cx'))
    for name in ('off','chOff'):
        xf.find('a:'+name,NS).set('x',str(left))
    for name in ('ext','chExt'):
        xf.find('a:'+name,NS).set('cx',str(right-left))
