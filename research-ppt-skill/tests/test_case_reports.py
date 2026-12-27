"""Public examples work with the same material-driven flow as a new report."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from case_reports import CASES,check_case,make_cases,prepare_case,resolve_asset
from layout_search import materialize
from pack_skill import FILES


class CaseReports(unittest.TestCase):
    def test_all_three_are_self_contained(self):
        with TemporaryDirectory() as tmp,redirect_stdout(StringIO()):
            for key,(family,title,number,chart_count) in CASES.items():
                here=Path(tmp)/key
                item=prepare_case(key,here)
                job=json.loads(item.read_text(encoding='utf-8'))
                plan=materialize(here/'brief.json',here/'new',key)
                self.assertEqual((plan['style'],len(job['slides'])),(family,number))
                self.assertEqual([f['chosen']['page'] for f in plan['pages']],[s['page'] for s in job['slides']])
                for sl in job['slides']:
                    for field in ['images','plots']:
                        for v in sl.get(field,{}).values():
                            if v.get('file'):
                                self.assertTrue(v['file'].startswith('media/'))
                                self.assertTrue((here/v['file']).is_file())
                    self.assertIn('资料与口径',sl['notes'])
                self.assertEqual(sum(len(s.get('plots',{})) for s in job['slides']),chart_count)
                with self.assertRaises(FileExistsError):prepare_case(key,here)
                self.assertEqual(job,json.loads(item.read_text(encoding='utf-8')))

    def test_precheck_does_not_partially_write(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp);(path/'talent').mkdir()
            with self.assertRaises(ValueError):make_cases('all',path)
            self.assertEqual([p.name for p in path.iterdir()],['talent'])
            for invalid in ['../paper/content.json','/etc/passwd','media/../SKILL.md','@/reports/../reports/talent.json']:
                with self.assertRaises(ValueError):resolve_asset(path,invalid)

    def test_package_contains_case_inputs(self):
        for key in CASES:
            job,brief,plan=check_case(key)
            base='assets/cases/'+key+'/'
            for f in ['brief.json','content.json','preview.jpg']:
                self.assertIn(base+f,FILES)
            for slide in job['slides']:
                for field in ('images','plots'):
                    for spec in slide.get(field,{}).values():
                        f=spec.get('file')
                        if f:self.assertIn('assets/'+f[2:] if f.startswith('@/') else base+f,FILES)
