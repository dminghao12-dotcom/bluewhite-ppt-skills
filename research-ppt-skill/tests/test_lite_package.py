"""Optional maintainer test against a built ZIP. No Node dependencies at install time."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ARCHIVE = os.environ.get("BLUEWHITE_TEST_LITE_ZIP")


@unittest.skipUnless(ARCHIVE, "set BLUEWHITE_TEST_LITE_ZIP to test the release archive")
class LiteTests(unittest.TestCase):
    def test_lite(self):
        with tempfile.TemporaryDirectory(prefix="PPT 安装 ") as folder:
            with ZipFile(ARCHIVE) as archive:
                self.assertIsNone(archive.testzip())
                names = archive.namelist()
                self.assertEqual(len(set(names)), len(names))
                self.assertFalse(any("showcase/" in n or n.lower().endswith(".html") for n in names))
                self.assertEqual(sum(n.endswith(".pptx") for n in names), 2)
                archive.extractall(folder)
            root = Path(folder) / "research-ppt-skill"
            env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH="",
                       PPT_BLUE_TEMPLATE="", BLUEWHITE_TEMPLATE="")
            subprocess.run([sys.executable, "-B", "-c", VERIFY], cwd=root, env=env, check=True)
            result = subprocess.check_output([sys.executable, "-B", "scripts/check_install.py", "--full"],
                                             cwd=root, env=env, encoding="utf-8")
            self.assertEqual(result.count("通过 "), 11)
            self.assertEqual(result.count("新材料验证完成"), 2)


VERIFY = """
import sys
sys.path.insert(0, "scripts")
from style_library import STYLES, STYLES_INDEX, featured, PRIMARY, open_deck, template_path
from blueprint import scaffold, preview_slide
assert set(STYLES_INDEX) == set(STYLES)
assert sum(len(pages) for pages in STYLES_INDEX.values()) == 143
assert [len(featured(s)) for s in PRIMARY]==[48,87]
for key, pages in STYLES_INDEX.items():
    deck = open_deck(template_path(style=key), key)
    for n in pages:
        plan = scaffold(deck.add_slide(n).root,n,key)
        assert plan['page'] == n
        assert set(plan.get('images', {})) == set(pages[n]['pictures'])
        if pages[n].get('extended'):
            preview_slide(deck,n,key)
"""
