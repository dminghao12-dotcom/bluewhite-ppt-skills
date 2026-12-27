"""Exercise the complete recommended catalog, native objects and template page numbers."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from extended_layouts import DESIGNS, BASE, PRIMARY, RESERVE
from blueprint import build, candidates, parse_pages, read_slots, scaffold
from blueprint_check import check
from native_plots import STYLE_SLOTS
from review_deck import review
from style_library import STYLES_INDEX, ORIGINAL_INDEX, open_deck, featured, template_path
from template_package import NS, TemplatePackage
from template_slots import objects, frame


class DualTests(unittest.TestCase):
    def test_default_and_explicit_search(self):
        self.assertEqual(PRIMARY, ('scholar','academic'))
        self.assertEqual([len(featured(s)) for s in PRIMARY], [46,85])
        self.assertEqual([len(DESIGNS[s]) for s in PRIMARY], [33,16])
        for style in PRIMARY:
            self.assertEqual(set(STYLES_INDEX[style])-set(candidates(style=style)),RESERVE[style])
            for n in RESERVE[style]:
                self.assertEqual(parse_pages(str(n),style),[n])
            for n,meta in STYLES_INDEX[style].items():
                for key in [meta['name'],*meta['keywords']]:
                    self.assertEqual(parse_pages(key,style),[n])
        self.assertEqual(sum(map(len,ORIGINAL_INDEX.values())),90)
        self.assertEqual(parse_pages('17,双图精读,经费收支总表,考核指标对照,5','scholar'),[17,20,25,24,5])
        self.assertEqual(parse_pages('双图精读,经费收支总表,考核指标对照','academic'),[76,81,80])

    def test_shared_purpose_independent_composition(self):
        red,blue=DESIGNS['scholar'],DESIGNS['academic']
        for r in range(18,34):
            self.assertEqual(red[r].name,blue[r+56].name)
            a,b=red[r].manifest('scholar',r),blue[r+56].manifest('academic',r+56)
            self.assertNotEqual(a['text'],b['text'])
            self.assertTrue('7' in a['text'] and '8' in a['text'] if r!=33 else '47' in a['text'])
            self.assertTrue('90' in b['text'] and '92' in b['text'])
        for style in PRIMARY:
            self.assertEqual(len(STYLE_SLOTS[style][BASE[style]+14]),2)

    def test_roundtrip_all_extensions_and_original_heading(self):
        for key in PRIMARY:
            with self.subTest(style=key), tempfile.TemporaryDirectory() as tmp:
                original=template_path(style=key)
                self.assertEqual(len(TemplatePackage(original)._order),BASE[key])
                deck=open_deck(original,key)
                work=Path(tmp)
                seq=[]
                layouts=set()
                for n,design in DESIGNS[key].items():
                    root=deck.add_slide(n).root
                    plan=scaffold(root,n,key)
                    slots=read_slots(root,n,key)
                    meta=STYLES_INDEX[key][n]
                    self.assertEqual(meta['width'],slots['density'])
                    self.assertEqual(set(meta['pictures']),set(plan.get('images',{})))
                    self.assertTrue(set(meta['plots']) <= set(meta['pictures']))
                    ids=root.xpath('.//p:cNvPr/@id',namespaces=NS)
                    self.assertEqual(len(ids),len(set(ids)))
                    geometry=[]
                    for kind,items in objects(root).items():
                        for sh in items.values():
                            x,y,w,h=frame(sh)
                            self.assertTrue(0 <= x < x+w <= 13.34 and 0 <= y < y+h <= 7.51,(key,n,kind,frame(sh)))
                            geometry.append((kind,frame(sh)))
                    self.assertNotIn(tuple(geometry),layouts)
                    layouts.add(tuple(geometry))
                    seq.append(design.manifest(key,n))
                job=dict(style=key,slides=seq)
                path=work/'all.json'
                path.write_text(json.dumps(job,ensure_ascii=False),encoding='utf-8')
                out=work/'all.pptx'
                build(original,job,work,out)
                with redirect_stdout(StringIO()):
                    check(path,out,original)
                reviewed=review(out,original,style=key)
                self.assertEqual([v['template_page'] for v in reviewed['pages']],list(DESIGNS[key]))
                doc=TemplatePackage(out)
                for i,spec in enumerate(seq,1):
                    root=doc.add_slide(i).root
                    obj=objects(root)
                    self.assertEqual(set(obj['charts']),set(map(int,spec.get('plots',{}))))
                    self.assertEqual(set(obj['tables']),set(map(int,spec.get('tables',{}))))
                    for table in obj['tables'].values():
                        self.assertEqual(table.find('.//a:graphicData',NS).get('uri'),
                                         'http://schemas.openxmlformats.org/drawingml/2006/table')
                    self.assertEqual(len(root.findall('.//p:sp/p:txBody//a:t',NS))>0,True)

if __name__=='__main__':
    unittest.main()
