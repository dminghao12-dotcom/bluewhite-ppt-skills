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
