"""Regression cases reproduced by long sample decks or common installation paths."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from lxml import etree as ET
from pptx import Presentation
import pymupdf as fitz

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / 'scripts'))
from blueprint import build
from native_plots import chart_xml, make_frame, _scale
from notes_docx import slide_title, spoken_length, split_notes
from pack_skill import pack
from plot_data import read_plot
from render import libreoffice
from style_library import load_job, open_deck, STYLES_INDEX, template_path
from template_package import NS
from template_slots import ASSETS, frame, objects


class Portable(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory(prefix='试跑 beta ')
        self.addCleanup(work.cleanup)
        self.path = Path(work.name)

    def require(self,key):
        try:
            return template_path(style=key)
        except ValueError as exc:
            if '未找到' in str(exc):
                self.skipTest(str(exc))
            raise

    def test_manifest_encoding_and_duplicate_ids(self):
        src = self.path/'讲稿.json'
        raw = '{"slides":[{"page":3,"text":{"2":"题目"}}]}'
        src.write_text(raw,encoding='utf-8-sig')
        self.assertEqual(load_job(src)['slides'][0]['text']['2'],'题目')
        src.write_text(raw.replace('"2":"题目"','"2":"甲","2":"乙"'),encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'重复键'):
            load_job(src)

    def test_invalid_manifests_report_at_input(self):
        src = self.path/'job.json'
        for bad in [None, [], {'slides':'3'}, {'slides':[False]}, {'slides':[{'page':True}]},
                    {'slides':[{'page':3,'notes':[1]}]}, {'slides':[{'page':61}],'style':'journal'}]:
            with self.subTest(value=bad), self.assertRaises(ValueError):
                src.write_text(json.dumps(bad),encoding='utf-8')
                load_job(src)
        src.write_text('{"slides": [}',encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'第 1 行'):
            load_job(src)

    def test_missing_or_malformed_photo(self):
        tpl = template_path()
        for bad in (None, [], {'file':''}, {'file':'@/images/shaded.jpg','fits':'cover'}):
            job = load_job(ASSETS/'shading-defense.json')
            job['slides']=job['slides'][2:3]
            images=job['slides'][0]['images']
            images[next(iter(images))]=bad
            with self.subTest(value=bad), self.assertRaisesRegex(ValueError,'图片'):
                build(tpl,job,ASSETS,self.path/'result.pptx')
            self.assertFalse((self.path/'result.pptx').exists())

    def test_no_overwrite_programmatic(self):
        out = self.path/'原件.pptx'
        out.write_bytes(b'original')
        with self.assertRaisesRegex(ValueError,'已存在'):
            build(template_path(),load_job(ASSETS/'room-curve.json'),ASSETS,out)
        self.assertEqual(out.read_bytes(),b'original')

    def test_wrong_style_cannot_write(self):
        out = self.path/'wrong.pptx'
        run = subprocess.run([sys.executable, '-B', str(BASE/'scripts/blueprint.py'),'build',
                              str(ASSETS/'room-scholar.json'),'--style','组会蓝','-o', str(out)],
                             cwd=self.path,capture_output=True,text=True,encoding='utf-8')
        self.assertNotEqual(run.returncode,0)
        self.assertIn('风格与命令行不一致',run.stderr)
        self.assertNotIn('Traceback',run.stderr)
        self.assertFalse(out.exists())

    def test_blank_header_or_invalid_category(self):
        file = self.path/'空行.csv'
        file.write_text('\n时间,数值\n0,1\n',encoding='utf-8')
        with self.assertRaises(ValueError):
            read_plot({'file':file.name,'kind':'line'},self.path)
        with self.assertRaisesRegex(ValueError,'分类标签'):
            read_plot(dict(kind='bar',x=[float('nan'),'乙'],series=[{'name':'份额','values':[1,2]}],
                           x_title='类别',y_title='值',source='测'),self.path)

    def test_grouped_headings(self):
        for key in ('scholar','project','journal'):
            ppt = Presentation(self.require(key))
            for n in STYLES_INDEX[key]:
                with self.subTest(style=key, page=n):
                    heading = slide_title(ppt.slides[n-1],key,n)
                    self.assertTrue(heading.strip())
                    self.assertFalse(heading.isdigit())
                    if key=='scholar' and n in (9,10,11,15):
                        self.assertRegex(heading,r'^\d\.\d ')

    def test_timing_and_url(self):
        a,b=split_notes('讲解\n先看峰值。\n\n资料与口径\n数据来源\nhttps://example.org')
        self.assertEqual(a,'先看峰值。')
        self.assertIn('数据来源',b)
        self.assertEqual(spoken_length(a),4)
        self.assertEqual(spoken_length(a+' https://example.org'),4)
        self.assertEqual(split_notes('保留原注'),('保留原注',''))

    def test_x_axis_labels(self):
        for kind,x,step in [('scatter',[26,30,34,38],4),('line',list(range(48,73)),4)]:
            p=read_plot(dict(kind=kind,x=x,series=[dict(name='甲',values=[v/2 for v in x])],
                             x_title='时间',y_title='数值',source='测试'),self.path)
            c=ET.fromstring(chart_xml(p,5.5,2.7))
            axis=c.find('.//c:valAx',NS)
            self.assertEqual(float(axis.find('c:majorUnit',NS).get('val')),step)
            self.assertEqual(float(axis.find('c:scaling/c:max',NS).get('val')),x[-1])

    def test_journal_pair_and_border(self):
        deck=open_deck(self.require('journal'),'journal')
        spec=dict(kind='bar',x=['一','二','三'],series=[dict(name=k,values=[1,2,3]) for k in '甲乙'],
                  x_title='夜次',y_title='温度',source='压力测试')
        for n,sids in [(21,(10,12)),(27,(6,8))]:
            images=objects(deck.add_slide(n).root)['images']
            for sid in sids:
                sh=images[sid]
                f=make_frame(sh,n,sid,'rId20','journal')
                x,y,w,h=frame(f)
                self.assertAlmostEqual(frame(sh)[3]-h,0.14,places=4)
                root=ET.fromstring(chart_xml(read_plot(spec,self.path),w,h,'journal'))
                self.assertIsNotNone(root.find('.//c:dLbls/c:showVal',NS))

    def test_table_above_decoration(self):
        slide = open_deck(self.require('journal'),'journal').add_slide(37)
        tree = slide.root.find('p:cSld/p:spTree',NS)
        self.assertLess(tree.index(tree.find('p:grpSp',NS)),tree.index(tree.find('p:graphicFrame',NS)))

    def test_reject_conflicting_public_pack_flags(self):
        out=self.path/'public.zip'
        with self.assertRaises(ValueError):
            pack(out,public=True,showcase=True)
        self.assertFalse(out.exists())

    def test_renderer_fallback_missing_or_broken_poppler(self):
        source=self.path/'test.pptx'
        def convert(cmd,**kwargs):
            if cmd[0]=='pdftoppm':
                raise subprocess.CalledProcessError(1,cmd)
            target=Path(cmd[cmd.index('--outdir')+1])/'test.pdf'
            with fitz.open() as doc:
                for i in range(2):
                    doc.new_page(width=960,height=540).insert_text((60,60),'Page '+str(i))
                doc.save(target)
        with patch('render.shutil.which',side_effect=lambda k:k),patch('render.subprocess.run',side_effect=convert):
            pages=libreoffice(source,self.path,None,720)
        self.assertEqual(pages,[1,2])
        self.assertGreater((self.path/'slide-02.png').stat().st_size,100)

    def test_irregular_counts_and_hour_labels(self):
        low, high, unit, fmt = _scale([1,4,8,16,32],5,horizontal=True)
        self.assertEqual((low,high,unit,fmt),(0,32,8,'0'))
        lo,hi,unit,fmt=_scale(list(range(24)),4,horizontal=True)
        self.assertEqual((lo,hi,unit,fmt),(0,23,5,'0'))

    def test_complete_samples_when_present(self):
        from pack_skill import _samples
        folder = ASSETS/'showcase'
        if not all((folder/k/'content.json').exists() for k in STYLES_INDEX):
            self.skipTest('未提供长稿素材')
        examples = _samples()
        unique = set()
        for key in STYLES_INDEX:
            job = load_job(folder/key/'content.json')
            unique.add(job['title'])
            pages = [s['page'] for s in job['slides']]
            self.assertGreaterEqual(len(set(pages)),10)
            self.assertGreaterEqual(sum(STYLES_INDEX[key][n]['group'] not in ('封面','目录','过渡','致谢') for n in pages),10)
            self.assertTrue(all(s.get('notes','').strip() for s in job['slides']))
            self.assertIn(f'assets/showcase/{key}/content.json',examples)
        self.assertEqual(len(unique),4)
