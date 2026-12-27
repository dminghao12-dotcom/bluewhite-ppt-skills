"""Contract for edits made against the actual Scholar donor template."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from lxml import etree as ET

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from blueprint import build, scaffold, preview_slide, scholar_outline
from blueprint_check import check
from extended_layouts import DESIGNS
from review_deck import review
from style_library import open_deck,template_path
from template_package import NS,TemplatePackage
from template_slots import objects,frame,run_details,paragraphs


class ScholarDesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template=template_path(style='scholar')
        cls.deck=open_deck(cls.template,'scholar')

    def test_report_first_and_single_defense_track(self):
        question=scholar_outline()
        self.assertIn('这次要做什么汇报',question)
        self.assertNotIn('P18',question)
        self.assertEqual(scholar_outline('开题答辩'),scholar_outline('中期答辩'))
        tracks=('组会文献汇报','开题或中期答辩','人才竞选','科研汇报')
        for title,clue in zip(tracks,('图号','可行性','候选人','比较基准')):
            self.assertIn(title,question)
            self.assertIn(clue,scholar_outline(title))
        self.assertEqual(len(set(scholar_outline(k) for k in tracks)),4)
        self.assertIn('听众和目标',scholar_outline('其他场合'))

    def test_published_examples_keep_the_donor_header(self):
        from reports import REPORTS, source
        for key in REPORTS:
            spec=source(key)
            job=json.loads(spec.read_text(encoding='utf-8'))
            with tempfile.TemporaryDirectory() as tmp:
                target=Path(tmp)/'整稿.pptx'
                build(self.template,job,spec.parent,target)
                doc=TemplatePackage(target)
                for i,s in enumerate(job['slides'],1):
                    root=doc.add_slide(i).root
                    self.assertFalse(root.xpath('.//p:cNvPr[contains(@name,"导航")]',namespaces=NS))
                    self.assertEqual(set(objects(root)['text']),set(map(int,s['text'])))
                    if s['page']>=18 and s['page']!=33:
                        self.assertTrue(all(frame(objects(root)['text'][idx])[1]<.15 for idx in (7,8)))

    def test_original_tab_paths_and_semantic_emphasis(self):
        def xml(node):
            return ET.tostring(node,method='c14n')
        source=self.deck.add_slide(7).root
        actual=self.deck.add_slide(35).root
        donor=source.xpath('.//p:sp[p:nvSpPr/p:cNvPr/@id="18"]/p:spPr/a:custGeom',namespaces=NS)[0]
        self.assertEqual(sum(xml(shape)==xml(donor) for shape in actual.findall('.//a:custGeom',NS)),2)
        self.assertTrue(actual.findall('.//a:outerShdw',NS))
        fields=objects(actual)['text']
        self.assertEqual([r['color'] for r in run_details(paragraphs(fields[102].find('p:txBody',NS))[0])],
                         ['090909','C00000','090909'])
        self.assertEqual(len(scaffold(actual,35,'scholar')['text'][102]['runs']),3)
        for n in [18,19,20,23,24,28,31,32,34,35,37,38,39,40,41,42,43,45,46,47,49,50]:
            with self.subTest(page=n):
                page=self.deck.add_slide(n).root
                self.assertGreaterEqual(len(page.findall('.//p:grpSp',NS)),3)
                self.assertTrue(page.xpath('.//a:rPr/a:solidFill/a:srgbClr[@val="C00000"]',namespaces=NS))
                self.assertEqual(objects(page)['text'][8].find('.//a:rPr',NS).get('sz'),'3200')

    def test_semantic_table_and_standalone_agenda(self):
        root=self.deck.add_slide(40).root
        rows=objects(root)['tables'][301].findall('.//a:tr',NS)
        self.assertEqual(len(rows),10)
        self.assertEqual(len(rows[0].xpath('.//a:rPr/a:solidFill/a:srgbClr[@val="FFFF00"]',namespaces=NS)),4)
        self.assertTrue(rows[1].xpath('.//a:rPr/a:solidFill/a:srgbClr[@val="A40808"]',namespaces=NS))
        agenda=self.deck.add_slide(33).root
        self.assertEqual(set(objects(agenda)['images']),{801})
        self.assertEqual(len(agenda.xpath('.//a:t[text()="03"]',namespaces=NS)),1)
        self.assertNotIn('05',agenda.xpath('.//a:t/text()',namespaces=NS))

    def test_filled_heading_centres_and_old_manifests_fail_explicitly(self):
        data=DESIGNS['scholar'][34].manifest('scholar',34)
        data['text']['7']='10.2'
        data['text']['8']='两组外遮阳工况的实测设计'
        job={'style':'scholar','slides':[data]}
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            spec=tmp/'new.json'
            spec.write_text(json.dumps(job),encoding='utf-8')
            path=tmp/'new.pptx'
            build(self.template,job,tmp,path)
            with redirect_stdout(StringIO()):
                check(spec,path,self.template)
            fields=objects(TemplatePackage(path).add_slide(1).root)['text']
            number=frame(fields[7])
            title=frame(fields[8])
            self.assertAlmostEqual(number[0]+title[0]+title[2],40/3,places=4)
            self.assertEqual(review(path,self.template,style='scholar')['pages'][0]['template_page'],34)
            del data['text']['7']
            with self.assertRaisesRegex(ValueError,'章号'):
                build(self.template,job,tmp,tmp/'incomplete.pptx')
