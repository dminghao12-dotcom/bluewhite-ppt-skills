"""Exercise every page in the three optional reference libraries when present."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'scripts'))
from blueprint import build, candidates, parse_pages, read_slots, scaffold
from blueprint_check import check
from native_plots import STYLE_SLOTS
from pack_skill import pack
from review_deck import review
from style_library import STYLES, STYLES_INDEX, featured, open_deck, style_id, template_path
from template_package import NS, TemplatePackage, _rels, _target, _xml, _references
from template_slots import objects, paragraphs

NEW = ('scholar',)


def fill(value):
    if isinstance(value,list):
        return [fill(v) for v in value]
    if isinstance(value,dict):
        return dict(runs=['例']*len(value['runs']))
    return None if value is None else '测试'


def fixture(slide, n, key, plots=True):
    job = scaffold(slide.root,n,key)
    job['text'] = {k:fill(v) for k,v in job['text'].items()}
    job['notes'] = f'核对第 {n} 页'
    for k,vals in job.get('tables',{}).items():
        job['tables'][k] = fill(vals)
    for sid in job.get('images',{}):
        job['images'][sid] = '@/images/sunlit.jpg'
    for sid in STYLE_SLOTS[key].get(n,()):
        if not plots and sid in job.get('images',{}):
            continue
        job.get('images',{}).pop(sid,None)
        job.setdefault('plots',{})[sid] = dict(kind='bar',x=['甲','乙'],x_title='方案',y_title='次数',
            series=[dict(name='频数',values=[2,4])],source='功能测试')
    return job


class StyleTests(unittest.TestCase):
    def require(self,style):
        try:
            return template_path(style=style)
        except ValueError as e:
            if '未找到' in str(e):
                self.skipTest(str(e))
            raise

    def test_catalog(self):
        self.assertEqual([len(STYLES_INDEX[k]) for k in NEW], [50])
        for key in NEW:
            self.assertEqual(style_id(STYLES[key]['name']),key)
            for n,row in STYLES_INDEX[key].items():
                for label in [row['name'], *row['keywords']]:
                    self.assertEqual(parse_pages(label,key),[n])
            self.assertEqual(candidates(style=key),featured(key))
            self.assertEqual(candidates(style=key,include_all=True),list(STYLES_INDEX[key]))
        self.assertEqual(parse_pages('3,学术贡献,3','scholar'),[3,10,3])
        for bad in ['51','61-65','0','60-2']:
            with self.assertRaises(ValueError):
                parse_pages(bad,'scholar')
        with self.assertRaises(ValueError):
            style_id('红蓝')
        with self.assertRaises(ValueError):
            pack(Path('never.zip'),styles=True,public=True)

    def test_reference_images_render_unique_pages_in_requested_order(self):
        from unittest.mock import patch
        from base64 import b64decode
        from finish import reference_images
        def fake_render(path, folder, engine, width):
            self.assertEqual(engine,'powerpoint')
            self.assertEqual(len(TemplatePackage(path)._order), 2)
            for i in (1,2):
                (folder/f'slide-{i:02d}.png').write_bytes(bytes([i]))
        with patch('finish.render',side_effect=fake_render) as renderer:
            images=reference_images(self.require('academic'),[50,13,50],'powerpoint')
        renderer.assert_called_once()
        self.assertEqual(list(images),[50,13])
        self.assertEqual([b64decode(images[n]) for n in (50,13,50)],[bytes([1]),bytes([2]),bytes([1])])

    def test_theme_and_brand(self):
        for key,page,sid in [('scholar',9,8)]:
            with self.subTest(style=key):
                template = self.require(key)
                doc = open_deck(template,key)
                slots = read_slots(doc.add_slide(page).root,page,key)
                run = slots['text'][sid]['runs'][0][0]
                self.assertEqual(run['color'],STYLES[key]['color'])
                self.assertTrue(run['pt'])
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp)/'job.json'
                    out = path.with_suffix('.pptx')
                    first = min(STYLES_INDEX[key])
                    raw = dict(style=key,logo='@/images/forecast.png',
                               slides=[fixture(doc.add_slide(i),i,key) for i in (first,page)])
                    path.write_text(json.dumps(raw),encoding='utf-8')
                    self.verify(template,path,raw,out)
                    with ZipFile(out) as archive:
                        self.assertTrue(any(p.startswith('ppt/media/user-') and p.endswith('.png') for p in archive.namelist()))

    def verify(self,template,path,raw,out):
        build(template,raw,path.parent,out)
        with redirect_stdout(StringIO()):
            check(path,out,template)
        result = review(out,template,style=raw['style'],job=raw,base=path.parent)
        self.assertEqual([r['template_page'] for r in result['pages']], [r['page'] for r in raw['slides']])
        self.assertFalse([f for f in result['findings'] if f['level']=='error'])
        built = TemplatePackage(out)
        for name,blob in built._parts.items():
            if not name.endswith('.xml') or name=='[Content_Types].xml':
                continue
            rels = _rels(built._parts,name)
            refs = _references(_xml(blob))
            self.assertTrue(refs.issubset({r.get('Id') for r in rels}),(name,refs))
            for rel in rels:
                self.assertIn(_target(name,rel),built._parts)
        return built

    def test_full_cycle(self):
        for key in NEW:
            with self.subTest(style=key):
                template = self.require(key)
                deck = open_deck(template,key)
                jobs = []
                for n,row in STYLES_INDEX[key].items():
                    slide = deck.add_slide(n)
                    slots = read_slots(slide.root,n,key)
                    self.assertEqual(slots['density'],row['width'])
                    self.assertEqual(set(slots['images']),set(row['pictures']+row['decor']))
                    jobs.append(fixture(slide,n,key))
                with tempfile.TemporaryDirectory() as tmp:
                    p = Path(tmp)/'job.json'
                    raw = dict(style=key,slides=jobs+[jobs[-1]])
                    p.write_text(json.dumps(raw),encoding='utf-8')
                    result = self.verify(template,p,raw,p.with_suffix('.pptx'))
                    if key=='scholar':
                        self.assertNotIn('ppt/media/image4.png',result._parts)

    def test_reject_unavailable_styles_and_mismatched_source(self):
        with self.assertRaisesRegex(ValueError,'指纹'):
            template_path(self.require('academic'),'scholar')
        for bad in ('journal','project','组会蓝','结题蓝'):
            with self.assertRaisesRegex(ValueError,'学者红或学术蓝'):
                style_id(bad)

    def test_simulation_examples(self):
        for key in NEW:
            with self.subTest(style=key), tempfile.TemporaryDirectory() as tmp:
                path = ROOT/'assets'/f'room-{key}.json'
                job = json.loads(path.read_text(encoding='utf-8'))
                doc = self.verify(self.require(key),path,job,Path(tmp)/'demo.pptx')
