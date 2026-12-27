"""Academic template selection, repeat checks, and source/derived figure agreement."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys
import unittest

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'scripts'))
from academic_fit import assign, assess, parse_ratios
from reports import start, source, REPORTS
from style_library import template_path, open_deck, load_job
from template_slots import objects, detail_rect
from blueprint import build
from blueprint_check import check


class AcademicFit(unittest.TestCase):
    def test_ratio_assignment_preserves_chart_slots(self):
        ratios=parse_ratios('16:9，3:4')
        self.assertEqual(assign(ratios,{1:1,2:.75,3:16/9},[1],1)[1],(3,2))
        self.assertIsNone(assign(ratios,{1:1,2:2},[1],1))
        self.assertIsNone(assign([2],{1:1,2:2},[],1))
        for raw in ('-4:3','3:0','nan:2','4:3,','0:1'):
            with self.assertRaises(ValueError):
                parse_ratios(raw)

    def test_repeat_and_sparse_comparison(self):
        with TemporaryDirectory() as td:
            path=Path(td)
            (path/'s.jpg').write_bytes(b'example')
            (path/'copy.jpg').write_bytes(b'example')
            ss=[dict(page=5),dict(page=5)]
            for name in ['s.jpg','copy.jpg','s.jpg']:
                ss.append(dict(page=14,images={'31':name}))
            ss.append(dict(page=21,plots={'9':dict(x=[1,2]),'10':dict(x=[2,4])}))
            ss.append(dict(page=19,plots={'31':dict(kind='scatter',x=[1,2,3])}))
            ss.append(dict(page=41,plots={i:dict(y_title='每人',y_bounds=[0,i+1]) for i in range(3)}))
            notes=assess(dict(slides=ss),path,[{} for _ in ss])
            self.assertEqual({n['code'] for n in notes},
                    {'repeat_agenda','image_reuse','independent_plots','few_points','panel_scales'})
            self.assertEqual(next(n['pages'] for n in notes if n['code']=='image_reuse'),[3,4,5])

    def test_zoom_uses_original_and_draft_is_empty(self):
        root=open_deck(template_path(style='academic'),'academic').add_slide(21).root
        shape=objects(root)['images'][10]
        for values in [[0,1,1,1],[0,0,1,2],[1,0,0,1],['0',0,1,1],[0,0,1]]:
            with self.assertRaises(ValueError):
                detail_rect(shape,values,1.5)
        with TemporaryDirectory() as path, redirect_stdout(StringIO()):
            draft=start('paper',Path(path)/'项目','21','学术蓝')
            self.assertNotIn('region',json.dumps(draft))
            guide=json.loads((Path(path)/'项目/guide.json').read_text())
            self.assertIn('detail_note',guide[0]['figures']['10'])
            sample=load_job(source('paper','academic'))
            sample['slides']=[s for s in sample['slides'] if s['page']==21]
            root=Path(path);ppt=root/'test.pptx';spec=root/'test.json'
            build(None,sample,root,ppt)
            spec.write_text(json.dumps(sample))
            check(spec,ppt,None)
            sample['slides'][0]['images']['10']['region']=[.1,.2,.28,.51]
            spec.write_text(json.dumps(sample))
            with self.assertRaisesRegex(ValueError,'放大区域'):
                check(spec,ppt,None)

    def test_samples_use_consistent_data_and_no_repeated_illustrations(self):
        for k in REPORTS:
            job=load_job(source(k,'academic'))
            self.assertFalse(assess(job,BASE,[{} for _ in job['slides']]))
        rows=load_job(source('defense','academic'))['slides']
        measured=next(s for s in rows if s['page']==69)
        self.assertEqual(len(measured['plots']),3)
        for i,row in enumerate(measured['tables']['8'][1:]):
            read=lambda item:float(item.replace(',',''))
            pct=(1-read(row[2])/read(row[1]))*100
            chart=measured['plots'][str(9+i//3)]
            self.assertEqual(chart['x'][i%3],row[0].split()[0])
            self.assertAlmostEqual(chart['series'][0]['values'][i%3],pct)
        refs=[[24.9,25.5,25.8,25.8,25.4],[23.7,25.3,25.8,25.5],[24.6,25.8,25.5]]
        paper=load_job(source('paper','academic'))['slides']
        panels=next(s for s in paper if s['page']==41)
        for k,series in zip(('27','30','33'),refs):
            self.assertEqual(panels['plots'][k]['series'][0]['values'],[round(25.8-x,1) for x in series])

    def test_discrete_agenda_states_are_still_supported(self):
        with TemporaryDirectory() as td,redirect_stdout(StringIO()):
            item=start('talent',Path(td)/'talk','5,5,5,5,5','学术蓝')
            self.assertEqual([s['active'] for s in item['slides']],[1,2,3,4,5])
