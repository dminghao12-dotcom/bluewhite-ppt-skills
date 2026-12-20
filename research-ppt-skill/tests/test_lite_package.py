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
                self.assertFalse(any("showcase/" in n or "73页版式选择器" in n for n in names))
                self.assertEqual(sum(n.endswith(".pptx") for n in names), 4)
                archive.extractall(folder)
            root = Path(folder) / "research-ppt-skill"
            env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONPATH="",
                       PPT_BLUE_TEMPLATE="", BLUEWHITE_TEMPLATE="")
            subprocess.run([sys.executable, "-B", "-c", VERIFY], cwd=root, env=env, check=True)
            result = subprocess.check_output([sys.executable, "-B", "scripts/check_install.py"],
                                             cwd=root, env=env, encoding="utf-8")
            self.assertEqual(result.count("通过 "), 4)


VERIFY = """
import json,sys
from base64 import b64decode
from pathlib import Path
sys.path.insert(0, "scripts")
from style_library import STYLES, STYLES_INDEX, GALLERY, open_deck, template_path
from blueprint import scaffold
html = Path(GALLERY).read_text(encoding='utf-8')
styles = json.JSONDecoder().raw_decode(html.split("const data=",1)[1])[0]["styles"]
assert [s["id"] for s in styles] == list(STYLES)
assert sum(len(s["showcase"]["slides"]) for s in styles) == 60
assert sum(len(s["cards"]) for s in styles) == 169
for style in styles:
    key = style["id"]
    deck = open_deck(template_path(style=key), key)
    assert [c["page"] for c in style["cards"]] == list(STYLES_INDEX[key])
    for card in style["cards"]:
        n = card["page"]
        expected = scaffold(deck.add_slide(n).root, n, key)
        assert json.loads(json.dumps(expected)) == card["plan"]
    for entry in style["cards"] + style["showcase"]["slides"] + [style["example"]]:
        assert entry["mime"] == "image/webp"
        assert b64decode(entry["image"])[8:12] == b'WEBP'
"""
