"""The published bundle must include all four libraries, never the private source files."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from pptx import Presentation

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / 'scripts'))
from blueprint import DIGEST, FILENAME
from pack_skill import PREFIX, pack


class PublicPackageTests(unittest.TestCase):
    def test_public_package_is_standalone(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / 'release.zip'
            with patch.dict(os.environ, {'PPT_BLUE_TEMPLATE': str(Path(tmp) / 'elsewhere.pptx')}):
                pack(archive, public=True)
            with ZipFile(archive) as z:
                self.assertEqual(len(z.namelist()), len(set(z.namelist())))
                template = PREFIX + 'assets/' + FILENAME
                from style_library import EDITION_DIGESTS, STYLES, GALLERY
                libraries = {PREFIX+'assets/editions/'+k+'.pptx':v for k,v in EDITION_DIGESTS.items()}
                self.assertEqual({n for n in z.namelist() if n.lower().endswith('.pptx')}, {template, *libraries})
                for name,expected in libraries.items():
                    self.assertEqual(hashlib.sha256(z.read(name)).hexdigest(),expected)
                for k in STYLES:
                    self.assertIn(PREFIX+'assets/showcase/'+k+'/content.json',z.namelist())
                encoded = z.read(PREFIX+GALLERY).decode()
                styles = json.JSONDecoder().raw_decode(encoded.split('const data=',1)[1])[0]['styles']
                self.assertEqual([s['id'] for s in styles], list(STYLES))
                self.assertEqual([len(s['cards']) for s in styles], [20,17,59,73])
                for style in styles:
                    key = style['id']
                    manifest = json.loads(z.read(PREFIX+'assets/showcase/'+key+'/content.json'))
                    self.assertEqual([s['page'] for s in style['showcase']['slides']],
                                     [s['page'] for s in manifest['slides']])
                    self.assertIn('image',style['example'])
                digest = hashlib.sha256()
                with z.open(template) as data:
                    for chunk in iter(lambda: data.read(1 << 20), b''):
                        digest.update(chunk)
                self.assertEqual(digest.hexdigest(), DIGEST)
                for name in z.namelist():
                    self.assertTrue(name.startswith('research-ppt-skill/'))
                    self.assertNotIn('..', Path(name).parts)
                    self.assertNotIn(Path(name).suffix.lower(), {'.pdf', '.docx', '.zip'})
                self.assertIn(b'/*DATA*/null', z.read('research-ppt-skill/assets/blueprint-gallery.html'))
                gallery = z.read(PREFIX + '73页版式选择器.html').decode()
                self.assertNotIn('data-scene', gallery)
                self.assertNotIn('/*DATA*/null', gallery)
                library = json.JSONDecoder().raw_decode(gallery.split('const data=', 1)[1])[0]
                self.assertEqual(list(library), ['cards'])
                self.assertEqual([row['page'] for row in library['cards']], list(range(1, 74)))
                self.assertTrue(all(row['plan']['page']==row['page'] for row in library['cards']))
                from native_plots import SLOTS
                from blueprint import INDEX
                self.assertEqual(sum(len(r['plotSlots']) for r in library['cards']),11)
                for row in library['cards']:
                    self.assertEqual(row['plotSlots'],list(SLOTS.get(row['page'],())))
                    self.assertEqual(row['keywords'],INDEX[row['page']]['keywords'])
                z.extractall(tmp)
            root = Path(tmp) / 'research-ppt-skill'

            def run(*args):
                return subprocess.check_output(
                    [sys.executable, '-B', *args], cwd=root, text=True,
                    encoding='utf-8', env={**os.environ, 'PYTHONPATH': '', 'PYTHONIOENCODING': 'utf-8',
                                           'PPT_BLUE_TEMPLATE': '', 'BLUEWHITE_TEMPLATE': ''})

            self.assertEqual(len(run('scripts/blueprint.py', 'list').splitlines()), 73)
            self.assertEqual(run('scripts/blueprint.py','styles').count('就绪'),4)
            self.assertEqual(run('scripts/check_install.py','--full').count('通过 '),4)
            run('scripts/finish.py','assets/room-curve.json','-o','out/curves.pptx','--no-render')
            result=json.loads((root/'out/curves-review/report.json').read_text(encoding='utf-8'))
            self.assertEqual([s['template_page'] for s in result['pages']],[21,41])
            self.assertEqual([s['points'] for s in result['pages'][0]['charts']],[865,73])
            self.assertFalse(result['pdf_checked'])
            self.assertNotIn('--scene', run('scripts/blueprint.py','plan','--help'))
            planned = json.loads(run('scripts/blueprint.py', 'plan', '长题封面,单图精读,三图对照,表格,致谢'))
            self.assertEqual([s['page'] for s in planned['slides']], [3,28,31,69,72])
            self.assertEqual(set(planned), {'title', 'slides'})
            legacy = json.loads(run('scripts/blueprint.py','plan','3,28,31,69,72','--scene','paper'))
            self.assertEqual(planned, legacy)
            run('scripts/blueprint.py', 'build', 'assets/shading-defense.json', '-o', 'out/defense.pptx')
            run('scripts/blueprint_check.py', 'assets/shading-defense.json', 'out/defense.pptx')
            self.assertEqual(len(Presentation(root / 'out/defense.pptx').slides), 8)
            run('scripts/prep_figs.py', 'assets/starter-minimal.json', 'out/ready.json')
            run('scripts/dense_deck.py', '--content', 'out/ready.json', '--output', 'out/starter.pptx')
            self.assertEqual(len(Presentation(root / 'out/starter.pptx').slides), 7)
            self.assertEqual(len(list((root / 'out/images').glob('*.prompt.md'))), 4)
            run('scripts/lint.py', '--input', 'out/starter.pptx')

    def test_public_package_rejects_unreviewed_gallery(self):
        with tempfile.TemporaryDirectory() as tmp, patch('pack_skill.PUBLIC_GALLERY_SHA256','invalid'):
            with self.assertRaisesRegex(ValueError, '选择器与发布版不符'):
                pack(Path(tmp) / 'public.zip',public=True)

    def test_public_package_rejects_explicit_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                pack(Path(tmp) / 'public.zip', Path('local.pptx'), public=True)

    def test_public_package_rejects_missing_or_modified_template(self):
        with tempfile.TemporaryDirectory() as tmp, patch('pack_skill.ROOT', Path(tmp).resolve()):
            out = Path(tmp) / 'public.zip'
            source = Path(tmp) / 'assets' / FILENAME
            with self.assertRaisesRegex(ValueError, '未找到'):
                pack(out, public=True)
            source.parent.mkdir()
            source.write_bytes(b'wrong template')
            with self.assertRaisesRegex(ValueError, '指纹不匹配'):
                pack(out, public=True)
            self.assertFalse(out.exists())


if __name__ == '__main__':
    unittest.main()
