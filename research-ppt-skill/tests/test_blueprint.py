"""End-to-end tests for the 73-page academic template, using a local reference copy."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

from lxml import etree as ET
from pptx import Presentation

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE/'scripts'))
from blueprint import INDEX, build, candidates, parse_pages, read_slots, scaffold, template_path
from blueprint_check import check
from template_package import TemplatePackage, NS
from template_slots import ASSETS, objects, picture_fill, set_image, EMBED


class BlueprintTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.template = template_path()
        except ValueError as exc:
            if '未找到' in str(exc):
                raise unittest.SkipTest(str(exc))
            raise

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name)/'测试 output.pptx'

    def test_full_index(self):
        deck = TemplatePackage(self.template)
        self.assertEqual(list(INDEX), list(range(1,74)))
        text_count = 0
        for n, meta in INDEX.items():
            root = deck.add_slide(n).root
            spec = read_slots(root,n)
            self.assertEqual(meta['width'], spec['density'])
            for keyword in meta['keywords']:
                self.assertEqual(parse_pages(keyword), [n])
            text_count += len(spec['text'])
            self.assertEqual(set(meta['pictures'] + meta['decor']), set(spec['images']))
            self.assertEqual(set(meta['pictures']), set(scaffold(root,n).get('images', {})))
            self.assertFalse(set(meta['ignore']).intersection(spec['text']))
        self.assertEqual(text_count, 993)
        self.assertEqual(sum(len(v['pictures']) for v in INDEX.values()), 200)

    def test_choose_by_content_across_the_entire_template(self):
        self.assertEqual(parse_pages('3，目录,三图对照,技术路线,柱状图,表格,四项难点,致谢'),
                         [3,5,31,15,48,69,70,72])
        self.assertEqual(parse_pages('单图精读,技术路线,56,三图对照,单图精读,71-72'),
                         [28,15,56,31,28,71,72])
        self.assertEqual(candidates('原生图表', images=2), [48])
        self.assertEqual(candidates('表格', images=1), [79])
        self.assertEqual(candidates(images=3, width=INDEX[31]['width'])[0], 31)
        with self.assertRaisesRegex(ValueError, '对应多页'):
            parse_pages('双图')
        with self.assertRaisesRegex(ValueError, '没有匹配'):
            parse_pages('不存在的版式')

    def test_old_labels_do_not_select_layouts(self):
        sample = ASSETS / 'reading-practice.json'
        job = json.loads(sample.read_text(encoding='utf-8'))
        self.assertNotIn('scene', job)
        job['scene'] = 'defense'
        report = build(self.template, job, ASSETS, self.out)
        self.assertEqual([r['page'] for r in report], [s['page'] for s in job['slides']])
        with redirect_stdout(StringIO()):
            check(sample, self.out, self.template)

    def test_complete_examples(self):
        for name in ('forest-study','shading-defense','reading-practice'):
            with self.subTest(name=name):
                path = ASSETS/(name+'.json')
                job = json.loads(path.read_text(encoding='utf-8'))
                out = self.out.with_name(name+'.pptx')
                rpt = build(self.template,job,ASSETS,out)
                self.assertEqual(len(rpt),len(job['slides']))
                with redirect_stdout(StringIO()):
                    check(path, out, self.template)
                deck = Presentation(out)
                self.assertEqual(deck.core_properties.title, job['title'])
                self.assertTrue(all(slide.has_notes_slide for slide in deck.slides))
                with ZipFile(out) as z:
                    self.assertNotIn('ppt/media/image1.png',z.namelist())

    def test_moved_agenda_and_repeated_page(self):
        agenda = json.loads((ASSETS/'forest-study.json').read_text(encoding='utf-8'))['slides'][1]
        data = dict(slides=[dict(agenda,active=i) for i in (5,2,1,3,4)])
        p = self.out.with_suffix('.json')
        p.write_text(json.dumps(data),encoding='utf-8')
        build(self.template,data,ASSETS,self.out)
        with redirect_stdout(StringIO()):
            check(p,self.out,self.template)
        deck = TemplatePackage(self.out)
        for i, index in enumerate([74,55,49,61,67],1):
            page = deck.add_slide(i)
            node = page.root.xpath(f'.//p:sp[p:nvSpPr/p:cNvPr/@id="{index}"]', namespaces=NS)[0]
            self.assertEqual(node.find('p:spPr/a:solidFill/a:schemeClr',NS).get('val'),'accent1')

    def test_different_crops_and_shape_fill(self):
        deck = TemplatePackage(self.template)
        for number in (31,35,39):
            page = deck.add_slide(number)
            pics = objects(page.root)['images']
            ids = []
            for sid in INDEX[number]['pictures']:
                shape = pics[sid]
                set_image(page, shape, '@/images/sunlit.jpg', ASSETS)
                fill = picture_fill(shape)
                ids.append(fill.find('a:blip',NS).get(EMBED))
                if number == 31:
                    self.assertTrue(fill.find('a:srcRect',NS).attrib)
                if shape.tag.endswith('}sp'):
                    self.assertTrue(fill.find('a:stretch/a:fillRect',NS).attrib)
            self.assertEqual(len(set(ids)), len(ids))

    def test_reject_missing_content_and_wrong_styles(self):
        d = json.loads((ASSETS/'forest-study.json').read_text(encoding='utf-8'))
        d['slides'] = d['slides'][:1]
        d['slides'][0]['text']['2'] = '只有一段'
        with self.assertRaisesRegex(ValueError, '段落'):
            build(self.template,d,ASSETS,self.out)
        del d['slides'][0]['text']['2']
        with self.assertRaisesRegex(ValueError,'缺少'):
            build(self.template,d,ASSETS,self.out)
        self.assertFalse(self.out.exists())
        with self.assertRaisesRegex(ValueError,'指纹'):
            template_path(ASSETS/'forest-study.json')

    def test_detect_changed_font(self):
        src = ASSETS/'shading-defense.json'
        job = json.loads(src.read_text(encoding='utf-8'))
        build(self.template,job,ASSETS,self.out)
        edited = self.out.with_name('改字号.pptx')
        with ZipFile(self.out) as z, ZipFile(edited,'w') as w:
            for part in z.namelist():
                blob = z.read(part)
                if part=='ppt/slides/slide1.xml':
                    node = ET.fromstring(blob)
                    node.find('.//a:rPr', NS).set('sz','4600')
                    blob = ET.tostring(node)
                w.writestr(part,blob)
        with redirect_stdout(StringIO()), self.assertRaisesRegex(ValueError, '文字样式'):
            check(src,edited,self.template)


if __name__ == '__main__':
    unittest.main()
