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
from style_library import STYLES, STYLES_INDEX, open_deck, style_id, template_path
from template_package import NS, TemplatePackage, _rels, _target, _xml, _references
from template_slots import objects, paragraphs

NEW = ('project', 'scholar', 'journal')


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
        if key=='project' and n==17:
            rows = objects(slide.root)['tables'][k].findall('.//a:tr',NS)
            for i,row in enumerate(rows):
                for j,cell in enumerate(row.findall('a:tc',NS)):
                    if not cell.get('vMerge') and not cell.get('hMerge') and job['tables'][k][i][j] is None:
                        job['tables'][k][i][j] = '1.20'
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
        self.assertEqual([len(STYLES_INDEX[k]) for k in NEW], [20,17,59])
        for key in NEW:
            self.assertEqual(style_id(STYLES[key]['name']),key)
            for n,row in STYLES_INDEX[key].items():
                for label in [row['name'], *row['keywords']]:
                    self.assertEqual(parse_pages(label,key),[n])
            self.assertEqual(len(candidates(style=key)),len(STYLES_INDEX[key]))
        self.assertEqual(parse_pages('3,学术贡献,3','scholar'),[3,10,3])
        for bad in ['1','61-65','0','60-2']:
            with self.assertRaises(ValueError):
                parse_pages(bad,'journal')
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
            images=reference_images(self.require('journal'),[50,13,50],'powerpoint')
        renderer.assert_called_once()
        self.assertEqual(list(images),[50,13])
        self.assertEqual([b64decode(images[n]) for n in (50,13,50)],[bytes([1]),bytes([2]),bytes([1])])

    def test_theme_and_brand(self):
        for key,page,sid in [('project',3,41),('scholar',9,8),('journal',13,3)]:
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
                    if key=='journal':
                        self.assertNotIn('ppt/media/image1.png',result._parts)
                        self.assertNotIn('ppt/media/image2.svg',result._parts)
                    if key=='scholar':
                        self.assertNotIn('ppt/media/image4.png',result._parts)
                    if key=='project':
                        self.assertNotIn(b'id="8" name="',result._parts['ppt/slideLayouts/slideLayout1.xml'])

    def test_mismatch_and_empty_graph(self):
        with self.assertRaisesRegex(ValueError,'指纹'):
            template_path(self.require('project'),'scholar')
        path = self.require('journal')
        job = {'style':'journal','slides':[{'page':52,'keep_charts':[20]}]}
        with tempfile.TemporaryDirectory() as tmp, self.assertRaisesRegex(ValueError,'plots'):
            build(path,job,Path(tmp),Path(tmp)/'wrong.pptx')

    def test_simulation_examples(self):
        for key in NEW:
            with self.subTest(style=key), tempfile.TemporaryDirectory() as tmp:
                path = ROOT/'assets'/f'room-{key}.json'
                job = json.loads(path.read_text(encoding='utf-8'))
                doc = self.verify(self.require(key),path,job,Path(tmp)/'demo.pptx')
                if key == 'journal':
                    charts = [_xml(data) for part,data in doc._parts.items()
                              if part.startswith('ppt/charts/chart') and part.endswith('.xml')]
                    self.assertEqual(len(charts),2)
                    self.assertEqual(sorted(len(c.findall('.//c:ser/c:yVal/c:numRef/c:numCache/c:pt',NS)) for c in charts), [146,1730])
                    for c in charts:
                        axis = c.findall('.//c:valAx',NS)[-1]
                        self.assertEqual(axis.find('c:majorUnit',NS).get('val'),'2')
                        self.assertEqual(axis.find('c:numFmt',NS).get('formatCode'),'0')
