"""Match the current evidence, preserve donor shapes and never invent sample content."""
import json
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from layout_search import normalize,choose,library,materialize,match_assets,review_draft,rank_layouts
from template_slots import objects,frame,protect_original_figures,CAPTION_EDGE
from style_library import open_deck,template_path,STYLES_INDEX
from reports import start
from blueprint import build,preview_slide,scaffold
from blueprint_check import check
from plot_data import read_plot
from component_pages import apply_heat
from template_package import NS


def spec(role,**data):
    return normalize(dict(role=role,**data),ROOT)


class LayoutSearch(unittest.TestCase):
    def test_default_has_no_example_page_numbers(self):
        with tempfile.TemporaryDirectory() as td, redirect_stdout(StringIO()):
            f=Path(td)/'新稿'
            start('paper',f)
            self.assertEqual([p.name for p in f.iterdir()],['brief.json'])
            self.assertTrue(all('page' not in s for s in json.loads((f/'brief.json').read_text())['slides']))

    def test_auto_chooses_one_family_by_tables_and_figures(self):
        roles=[spec('封面'),spec('个人履历',images=1,plots=['bar'],component='月桂荣誉'),
               spec('教学育人',images=4,component='四张照片'),
               spec('代表性成果',plots=['bar'],tables=[[3,4],[7,5]]),spec('致谢')]
        p=choose(roles,'talent')
        self.assertEqual(p['searched'],{'scholar':52,'academic':91})
        self.assertEqual([s['chosen']['page'] for s in p['pages']],[1,3,52,51,17])
        self.assertEqual(p['pages'][2]['chosen']['donors'],[6])
        self.assertEqual(p['pages'][3]['chosen']['donors'],[10])
        with self.assertRaisesRegex(ValueError,'没有满足'):
            choose(roles,'talent',original=True)
        trial=choose([spec('研究背景',images=5,tables=[[3,4],[6,5]])],'research')
        self.assertEqual(trial['style'],'academic')
        self.assertEqual(trial['pages'][0]['chosen']['page'],91)

    def test_material_order_matters(self):
        p=choose([spec('原图与局部',plots=['line','zoom']),spec('并列对照',plots=['bar','bar']),
                  spec('分组数据',plots=['bar']*3),spec('研究计划',images=2,stages=4)],'defense','学术蓝',True)
        self.assertEqual(p['searched'],{'academic':73})
        self.assertEqual([s['chosen']['page'] for s in p['pages']],[21,32,41,45])
        self.assertTrue(all(all(v['page']<=73 for v in r['alternatives']) for r in p['pages']))
        with self.assertRaises(ValueError):spec('研究背景',tables=[[0,3]])
        with self.assertRaises(ValueError):spec('研究背景',plots=['bar','zoom'])
        with self.assertRaises(ValueError):spec('研究计划',images=['4:0'])
        with self.assertRaises(ValueError):spec('个人履历',fixed_charts=-1)

    def test_real_region_and_main_assignment(self):
        geometry=([(1,1.,8.,'rect',0,0),(2,1.,3.,'rect',3,0),(3,2.,4.,'rect',4,0)],(),(),[])
        m=match_assets([{'ratio':1},{'ratio':1,'main':True}],['line'],geometry,[3])
        self.assertEqual(m[1:3],([2,1],[3]))
        self.assertIsNone(match_assets([{'slot':3},{'slot':1}],['line'],geometry,[3]))
        with self.assertRaises(ValueError):
            spec('教学育人',images=[dict(file='@/reports/media/talent-06-91.jpg',region=[0,0,2,1])])
        ranked=rank_layouts(list(STYLES_INDEX['scholar']),'教学育人',[2]*4,0,250,'scholar')
        self.assertEqual(ranked[0],(52,[91,801,802,803]))

    def test_new_draft_and_final_recheck_agree(self):
        with tempfile.TemporaryDirectory() as tmp,redirect_stdout(StringIO()):
            tmp=Path(tmp);out=tmp/'new'
            src=tmp/'用途.json'
            data={'style':'academic','original_only':True,'slides':[dict(role='原图与局部',plots=['line','zoom'])]}
            src.write_text(json.dumps(data))
            plan=materialize(src,out,'paper')
            fresh=json.loads((out/'content.json').read_text())
            slide=fresh['slides'][0]
            self.assertTrue(not slide.get('images') and not fresh['title'])
            self.assertEqual(len(slide['plots']),2)
            self.assertEqual(set(next(v for v in slide['plots'].values() if 'zoom_of' in v)),{'zoom_of','window'})
            again=review_draft(out/'content.json','paper',tmp/'second',previous=plan)
            self.assertEqual(again['pages'][0]['recommended'],21)
            with self.assertRaises(FileExistsError):materialize(src,out,'paper')
            src.write_text(json.dumps({'slides':[dict(role='研究背景',page=10)]}))
            with self.assertRaisesRegex(ValueError,'指定风格'):materialize(src,tmp/'test','paper')

    def test_donor_masks_and_caption_clearance(self):
        d=open_deck(template_path(style='academic'),'academic')
        for n,limits in CAPTION_EDGE.items():
            root=d.add_slide(n).root
            protect_original_figures(root,'academic',n,limits)
            for sid,edge in limits.items():
                x,y,w,h=frame(objects(root)['images'][sid])
                self.assertAlmostEqual(y+h,edge,places=5)
        root=d.add_slide(19).root
        protect_original_figures(root,'academic',19,{31:{}})
        self.assertIsNone(root.find('.//p:cNvPr[@id="32"]',NS))
        red=open_deck(template_path(style='scholar'),'scholar')
        self.assertIsNone(red.add_slide(9).root.find('.//p:cNvPr[@id="90"]',NS))
        root=red.add_slide(10).root
        a=frame(objects(root)['images'][6150]);b=frame(objects(root)['text'][36])
        self.assertLess(a[1]+a[3],b[1])

    def test_both_families_keep_native_objects_and_clean_draft(self):
        data=json.loads((ROOT/'assets/reports/components.json').read_text())
        with tempfile.TemporaryDirectory() as tmp,redirect_stdout(StringIO()):
            for style,rows in data.items():
                p=Path(tmp)/(style+'.json');ppt=p.with_suffix('.pptx')
                job=dict(style=style,slides=rows);p.write_text(json.dumps(job))
                build(None,job,p.parent,ppt);check(p,ppt,None)
                deck=open_deck(template_path(style=style),style)
                for row in rows:
                    n=row['page']
                    preview_slide(deck,n,style)
                    f=scaffold(deck.add_slide(n).root,n,style)
                    self.assertNotIn('@/',json.dumps(f))
                    self.assertEqual(set(f.get('tables',{})),set(map(int,row.get('tables',{}))))
            heat=next(v for v in data['scholar'] if v['page']==51)
            heat['heat']['6146']=[0,8]
            root=open_deck(template_path(style='scholar'),'scholar').add_slide(51).root
            with self.assertRaisesRegex(ValueError,'热力表范围'):apply_heat(root,heat,'scholar')

    def test_fit_is_opt_in(self):
        spec=dict(kind='scatter',x=[1,2,3],series=[dict(name='甲',values=[3,4,6])],x_title='横',y_title='纵',source='测试')
        self.assertFalse(read_plot(spec,ROOT).fit_line)
        self.assertTrue(read_plot(dict(spec,fit_line=True),ROOT).fit_line)
        for kw in (dict(kind='bar',fit_line=True),dict(palette_start=4),dict(fit_line=True,x=[1,1,1])):
            with self.assertRaises(ValueError):read_plot(dict(spec,**kw),ROOT)
