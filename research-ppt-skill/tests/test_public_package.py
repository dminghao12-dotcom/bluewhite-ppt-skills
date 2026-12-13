"""Public releases must work without, and never contain, the academic template."""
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
from pack_skill import pack


class PublicPackageTests(unittest.TestCase):
    def test_public_package_is_standalone(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / 'release.zip'
            with patch('pack_skill.template_path', side_effect=AssertionError('template access')):
                pack(archive, public=True)
            with ZipFile(archive) as z:
                self.assertEqual(len(z.namelist()), len(set(z.namelist())))
                for name in z.namelist():
                    self.assertTrue(name.startswith('research-ppt-skill/'))
                    self.assertNotIn('..', Path(name).parts)
                    self.assertNotIn(Path(name).suffix.lower(), {'.pptx', '.pdf', '.docx', '.zip'})
                self.assertIn(b'/*DATA*/null', z.read('research-ppt-skill/assets/blueprint-gallery.html'))
                z.extractall(tmp)
            root = Path(tmp) / 'research-ppt-skill'

            def run(*args):
                return subprocess.check_output(
                    [sys.executable, '-B', *args], cwd=root, text=True,
                    encoding='utf-8', env={**os.environ, 'PYTHONPATH': '', 'PYTHONIOENCODING': 'utf-8',
                                           'PPT_BLUE_TEMPLATE': '', 'BLUEWHITE_TEMPLATE': ''})

            self.assertEqual(len(run('scripts/blueprint.py', 'list').splitlines()), 73)
            run('scripts/prep_figs.py', 'assets/starter-minimal.json', 'out/ready.json')
            run('scripts/dense_deck.py', '--content', 'out/ready.json', '--output', 'out/starter.pptx')
            self.assertEqual(len(Presentation(root / 'out/starter.pptx').slides), 7)
            self.assertEqual(len(list((root / 'out/images').glob('*.prompt.md'))), 4)
            run('scripts/lint.py', '--input', 'out/starter.pptx')

    def test_public_package_rejects_explicit_template(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                pack(Path(tmp) / 'public.zip', Path('local.pptx'), public=True)


if __name__ == '__main__':
    unittest.main()
