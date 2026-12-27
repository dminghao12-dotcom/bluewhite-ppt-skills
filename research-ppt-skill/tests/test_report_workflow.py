"""Offline report examples and new projects must not rely on the author's machine."""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import json
import os
import subprocess
import sys
import tempfile
import unittest

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'scripts'))
from reports import source, REPORTS, start, get_key
from style_library import load_job
from blueprint import build
from blueprint_check import check


class ReportWorkflows(unittest.TestCase):
    def test_full_decks_have_all_materials_and_cues(self):
        self.assertEqual(get_key('开题答辩'),get_key('中期答辩'))
        self.assertEqual(list(REPORTS),['paper','defense','talent','research'])
        for key in REPORTS:
            slides=load_job(source(key))['slides']
            ns=[s['page'] for s in slides]
            self.assertEqual((ns[0],ns[-1]),(1,17))
            if key=='talent':
                self.assertEqual(ns,list(range(1,18)))
            else:
                self.assertIn(33,ns)
            for s in slides:
                cue,ref=s['notes'].split('资料与口径')
                self.assertTrue(len(cue)>10 and ref.strip())
                for group in ('images','plots'):
                    for spec in s.get(group,{}).values():
                        name=spec.get('file','') if isinstance(spec,dict) else spec
                        if not name:
                            continue
                        self.assertTrue(name.startswith('@/'))
                        self.assertNotIn('..',Path(name).parts)
                        self.assertTrue((BASE/'assets'/name[2:]).is_file(),name)

    def test_outside_project_with_no_authors_environment(self):
        with tempfile.TemporaryDirectory(prefix='汇报 新稿 ') as folder:
            path=Path(folder)
            env=dict(os.environ,PYTHONPATH='',PYTHONIOENCODING='utf-8')
            result=subprocess.check_output([sys.executable,'-B',str(BASE/'scripts/reports.py'),
                    'start','开题答辩','--pages','1,39,41,17','-o','采光设计'],
                    cwd=path,env=env,encoding='utf-8')
            target=path/'采光设计'
            self.assertTrue((target/'media').is_dir())
            self.assertIn('4 页',result)
            model=json.loads((target/'content.json').read_text())
            guide=json.loads((target/'guide.json').read_text())
            self.assertEqual([s['page'] for s in model['slides']],[1,39,41,17])
            self.assertTrue(guide[1]['figures']['201']['accepts_plot'])
            self.assertEqual(guide[1]['table_headers']['301'][0],'区域')
            self.assertIn('plots',model['slides'][1])
            self.assertNotIn('A2',(target/'content.json').read_text())
            with self.assertRaises(FileExistsError):
                start('defense',target)

    def test_change_input_materials(self):
        with tempfile.TemporaryDirectory() as td,redirect_stdout(StringIO()):
            path=Path(td)/'新的汇报'
            job=start('research',path,'1,31,17')
            self.assertNotIn('showcase/',json.dumps(job))
            self.assertEqual(job['slides'][1]['plots']['202']['window'],[])
            data=load_job(source('research'))
            reference={s['page']:s for s in data['slides']}
            for s in job['slides']:
                s['text']=reference[s['page']]['text']
            job['slides'][0]['text']['11']=['房间温度','传感器比较']
            job['slides'][1]['text']['8']='不同测点的读数'
            item=job['slides'][1]['plots']
            (path/'media'/'test.csv').write_text('t,a,b\n0,21,23\n1,22,24\n2,23,25\n3,22,24\n')
            item['201'].update(file='media/test.csv',x_column='t',columns=['a','b'],
                               x_title='时间 (h)',y_title='读数 (℃)',source='独立示例数据')
            item['202']['window']=[1,3]
            file=path/'content.json'
            file.write_text(json.dumps(job),encoding='utf-8')
            build(None,job,path,path/'demo.pptx')
            check(file,path/'demo.pptx',None)

    def test_academic_samples_and_new_drafts(self):
        self.assertEqual(source('paper','学术蓝'),source('paper','academic'))
        with tempfile.TemporaryDirectory() as td, redirect_stdout(StringIO()):
            for kind,expected in zip(REPORTS,(8,8,12,15)):
                path=source(kind,'academic')
                job=load_job(path)
                self.assertEqual(job['style'],'academic')
                self.assertTrue(path.with_suffix('.jpg').is_file())
                self.assertEqual(len(job['slides']),expected)
                for slide in job['slides']:
                    narration,reference=slide['notes'].split('资料与口径')
                    self.assertTrue(narration.strip() and reference.strip())
                    for field in ('images','plots'):
                        for obj in slide.get(field,{}).values():
                            raw=obj if isinstance(obj,str) else obj.get('file')
                            if raw:
                                self.assertTrue(raw.startswith('@/'))
                                self.assertNotIn('..',Path(raw).parts)
                                self.assertTrue((BASE/'assets'/raw[2:]).is_file())
                draft=start(kind,Path(td)/kind,style='学术蓝',example_order=True)
                self.assertEqual(draft['style'],'academic')
                self.assertEqual([s['page'] for s in draft['slides']],
                                 [s['page'] for s in job['slides']])
                for s in draft['slides']:
                    self.assertEqual(s['notes'],'')
                raw=json.dumps(draft,ensure_ascii=False)
                for sample in ('林宁','自注意力','@/','示例大学','百叶','热浪'):
                    self.assertNotIn(sample,raw)
                if kind=='talent':
                    agenda=[s for s in draft['slides'] if s['page']==5]
                    self.assertEqual([s['active'] for s in agenda],[0])
                    self.assertTrue(all(53 in s['keep_text'] for s in agenda))

    def test_both_styles_preflight_before_writing(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'academic'/'talent'
            path.mkdir(parents=True)
            protected=path/'人才竞选.pptx'
            protected.write_bytes(b'original')
            p=subprocess.run([sys.executable,'-B',str(BASE/'scripts/reports.py'),
                  'demo','人才竞选','--style','both','-o',td],cwd=td,
                  capture_output=True,encoding='utf-8')
            self.assertNotEqual(p.returncode,0)
            self.assertIn('已有同名文件',p.stderr)
            self.assertFalse((Path(td)/'scholar').exists())
            self.assertEqual(protected.read_bytes(),b'original')

    def test_blue_original_page_routing(self):
        from reports import BLUE_ORIGINALS
        from style_library import ORIGINAL_INDEX
        flat=[n for _,pages in BLUE_ORIGINALS for n in pages]
        self.assertEqual(sorted(flat),list(range(1,74)))
        used=set()
        for k in REPORTS:
            for row in load_job(source(k,'academic'))['slides']:
                self.assertIn(row['page'],ORIGINAL_INDEX['academic'])
                used.add(row['page'])
        self.assertTrue({15,19,21,27,28,31,32,33,37,41,43,45,47,58,65,67,69,70}<=used)
        with tempfile.TemporaryDirectory() as tmp,redirect_stdout(StringIO()):
            path=Path(tmp)/'所有原页'
            start('paper',path,'1-73','学术蓝')
            guide=json.loads((path/'guide.json').read_text())
            self.assertEqual([r['blue_template']['original'] for r in guide],list(range(1,74)))
            for item in guide:
                for alt in item['blue_template']['alternatives']:
                    self.assertNotEqual(item['page'],alt['page'])
                    self.assertIn(alt['page'],ORIGINAL_INDEX['academic'])
