"""Maintainer build of the slim offline ZIP. Requires Node and sharp only at packaging time."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

from pack_skill import ROOT, PREFIX, FILES, MATERIAL
from scholar_pages import HEAT_MEDIA
from style_library import DEFAULT, STYLES, EDITION_DIGESTS, ORIGINAL_INDEX
from template_package import CSU_LOGO, TemplatePackage, _bytes, _target, _xml, _references, _rels
from template_slots import objects, picture_fill



def encode(folder, jobs):
    tasks = []
    for index, (data, kind) in enumerate(jobs):
        src = folder / str(index)
        src.write_bytes(data)
        tasks.append((str(src),kind))
    manifest = folder/'jobs.json'
    manifest.write_text(json.dumps(tasks),encoding='utf-8')
    if tasks:
        subprocess.run(['node',str(ROOT/'scripts/encode_lite.cjs'),str(manifest)],check=True)
    for src,kind in tasks:
        file, = folder.glob(Path(src).name+'.*')
        yield file.suffix, file.read_bytes()


def sample_media(path):
    # Only shrink content slots aggressively. Headers, masks and backgrounds are shared.
    deck = TemplatePackage(path)
    roles = {}
    for n, meta in ORIGINAL_INDEX[DEFAULT].items():
        slide = deck.add_slide(n)
        refs = {r.get('Id'):_target(slide._source,r) for r in slide._rels}
        for sid, shape in objects(slide.root)['images'].items():
            for elem in picture_fill(shape).iter():
                for attr, rid in elem.attrib.items():
                    if attr.endswith('}embed') and rid in refs:
                        roles.setdefault(refs[rid],set()).add(sid in meta['pictures'])
    return {name for name, kinds in roles.items() if kinds == {True}}


def template(path, key, folder):
    expected = STYLES[key]['digest'] if key == DEFAULT else EDITION_DIGESTS[key]
    if path.resolve()!=path or sha256(path.read_bytes()).hexdigest()!=expected:
        raise ValueError(f'模板与发布版不符，{key}')
    samples = sample_media(path) if key == DEFAULT else set()
    with ZipFile(path) as z:
        parts = {name:z.read(name) for name in z.namelist() if not name.endswith('/')}
    names = [n for n,b in parts.items() if n.startswith('ppt/media/') and len(b)>4000
             and n.endswith(('.png','.jpeg','.jpg','.gif')) and sha256(b).hexdigest()!=CSU_LOGO]
    jobs = [(parts[n], 'sample' if n in samples else 'decor') for n in names]
    renamed = {}
    for n,(ext,b) in zip(names,encode(folder,jobs)):
        if len(b)>=len(parts[n]):
            continue
        name = str(Path(n).with_suffix(ext).as_posix())
        if name!=n:
            if name in parts:
                raise ValueError('duplicate image part')
            renamed[n.rsplit('/',1)[1]]=name.rsplit('/',1)[1]
            del parts[n]
        parts[name]=b
    # The static fallback in the image fill already contains the effect. Drop
    # embedded HD Photo editing backups, including their XML and relationships.
    for n in list(parts):
        if n.endswith('.wdp'):
            del parts[n]
        elif n.endswith('.rels'):
            root=_xml(parts[n])
            for r in list(root):
                target=r.get('Target','')
                base=target.rsplit('/',1)[-1]
                if target.endswith('.wdp'):
                    root.remove(r)
                elif base in renamed and '/media/' in target:
                    r.set('Target',target[:-len(base)]+renamed[base])
            parts[n]=_bytes(root)
        elif n.endswith('.xml') and b'imgProps' in parts[n]:
            root=_xml(parts[n])
            for element in root.findall('.//{http://schemas.microsoft.com/office/drawing/2010/main}imgProps'):
                ext=element.getparent()
                ext.getparent().remove(ext)
            parts[n]=_bytes(root)
    for name, blob in parts.items():
        if not name.endswith('.xml') or name=='[Content_Types].xml':
            continue
        refs = _references(_xml(blob))
        rels = _rels(parts, name)
        if not refs.issubset({r.get('Id') for r in rels}):
            raise ValueError(f'图片引用无效，{key}/{name}')
        for r in rels:
            if r.get('TargetMode')!='External' and _target(name, r) not in parts:
                raise ValueError(f'附件缺失，{key}/{name}')
    out=BytesIO()
    with ZipFile(out,'w',ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in parts.items():
            z.writestr(n,b)
    return out.getvalue()


def compact():
    for name in FILES+['LITE.md']:
        p=ROOT/name
        if p.resolve()!=p or not p.is_file():
            raise ValueError(f'路径不安全或文件缺失，{name}')
    digests={}
    for key in STYLES:
        name='assets/'+STYLES[key]['file'] if key==DEFAULT else 'assets/editions/'+key+'.pptx'
        with tempfile.TemporaryDirectory() as t:
            data=template(ROOT/name,key,Path(t))
        digests[key]=sha256(data).hexdigest()
        yield name,data
    # Retain academic labels and every numeric sample. Reduce only
    # the classroom/thermal artwork, never the source charts or paper figures.
    thermal=[]
    for rel in MATERIAL:
        path=ROOT/'assets'/'showcase'/rel
        if path.resolve()!=path or not path.is_file():
            raise ValueError(f'缺少版式示例资料：{rel}')
        if rel in HEAT_MEDIA:
            thermal.append((path.read_bytes(),'illustration'))
        else:
            yield 'assets/evidence/'+rel,path.read_bytes()
    with tempfile.TemporaryDirectory() as t:
        for rel,(ext,blob) in zip(HEAT_MEDIA,encode(Path(t),thermal)):
            if ext!='.jpeg':
                raise ValueError('示意图片压缩格式错误')
            yield 'assets/evidence/'+rel[:-4]+'.jpg',blob
    photos=[f for f in FILES if f.startswith('assets/images/')]
    with tempfile.TemporaryDirectory() as t:
        jobs=[((ROOT/f).read_bytes(),'tutorial') for f in photos]
        for f,(ext,b) in zip(photos,encode(Path(t),jobs)):
            yield (f,b) if ext==Path(f).suffix or (ext=='.jpeg' and f.endswith('.jpg')) else (f,(ROOT/f).read_bytes())
    for name in FILES:
        if name in photos:
            continue
        data=(ROOT/name).read_bytes()
        if name in ('assets/scholar-thermal.json','assets/scholar-cases.json'):
            story=data.decode('utf-8')
            for figure in HEAT_MEDIA:
                story=story.replace('@/showcase/'+figure,'@/evidence/'+figure[:-4]+'.jpg')
            data=story.replace('@/showcase/','@/evidence/').encode('utf-8')
        elif name=='scripts/style_library.py':
            if data.count(b'LITE_DIGESTS = {}')!=1:
                raise ValueError('无法写入轻量包模板指纹')
            data=data.replace(b'LITE_DIGESTS = {}', ('LITE_DIGESTS = '+repr(digests)).encode())
        elif name in ('README.md','INSTALL.md'):
            data=(ROOT/'LITE.md').read_bytes()
        yield name,data


def pack_lite(out):
    if out.exists() or out.is_symlink():
        raise ValueError('输出已存在')
    out.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        target=Path(tmp)/'skill.zip'
        with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=9) as z:
            for name,blob in compact():
                z.writestr(PREFIX+name,blob)
                if len(blob)>150000:
                    print(name,z.getinfo(PREFIX+name).compress_size,flush=True)
        with ZipFile(target) as z:
            if z.testzip():
                raise ValueError('压缩包校验失败')
        target.rename(out)
    print(out,out.stat().st_size)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('-o','--out',type=Path,required=True)
    pack_lite(cli.parse_args().out)
