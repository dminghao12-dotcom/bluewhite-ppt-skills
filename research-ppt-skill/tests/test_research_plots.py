"""Real template + independent Excel, chart, notes and preview checks. No private input required."""

import json
import math
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from io import BytesIO, StringIO
from pathlib import Path
from unittest.mock import Mock, patch
from zipfile import ZipFile

import pymupdf as fitz
import openpyxl
from lxml import etree as ET

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE / "scripts"))
from blueprint import build, scaffold, template_path
from blueprint_check import check, links
from finish import finish
from native_plots import SLOTS, chart_xml
from plot_data import native_data, read_plot, resolve_plots
from review_deck import _pdf_issues, review
import render
from template_package import NS, TemplatePackage
from template_slots import ASSETS


def inline(**kwargs):
    spec = dict(
        kind="line",
        x=[0, 0.1, 1.5, 3.5],
        x_title="时间 (h)",
        y_title="测量值 (V)",
        series=[dict(name="参考", values=[0, 1, None, 3])],
        source="教学模拟",
    )
    return dict(spec, **kwargs)


class PlotCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = template_path()
        cls.demo = ASSETS / "room-curve.json"
        cls.data = json.loads(cls.demo.read_text(encoding="utf-8"))

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.out = self.base / "测试图.pptx"

    def create(self, job):
        src = self.out.with_suffix(".json")
        src.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
        build(self.template, job, self.base, self.out)
        with redirect_stdout(StringIO()):
            check(src, self.out, self.template)
        return src

    def test_dense_window_is_a_subset_not_interpolation(self):
        build(self.template, self.data, ASSETS, self.out)
        with redirect_stdout(StringIO()):
            check(self.demo, self.out, self.template)
        full, series = native_data(self.out, 1, 1)
        part, zoom = native_data(self.out, 1, 2)
        self.assertEqual((len(full), len(part)), (865, 73))
        self.assertEqual(part, full[:73])
        self.assertEqual([s["values"][:73] for s in series], [s["values"] for s in zoom])
        self.assertTrue(all(s["name"] for s in series))
        with ZipFile(self.out) as z:
            paths = [
                p for p in z.namelist() if p.startswith("ppt/charts/chart") and p.endswith(".xml")
            ]
            self.assertEqual(len(paths), 5)
            self.assertEqual(len({links(z, p)["rId1"] for p in paths}), 5)
            for name in paths[:2]:
                root = ET.fromstring(z.read(name))
                self.assertEqual(len(root.findall(".//c:valAx", NS)), 2)
                self.assertIsNone(root.find(".//c:catAx", NS))
                axis = root.find(".//c:valAx", NS)
                lo = float(axis.find("c:scaling/c:min", NS).get("val"))
                hi = float(axis.find("c:scaling/c:max", NS).get("val"))
                unit = float(axis.find("c:majorUnit", NS).get("val"))
                self.assertLessEqual((hi - lo) / unit, 8)
                self.assertEqual(
                    root.findtext(".//c:xVal/c:numRef/c:f", "", NS)[:13],
                    "Data!$A$2:$A$",
                )
        self.assertFalse(review(self.out, self.template)["findings"])

    def test_reuse_native_pptx_with_independent_workbooks(self):
        build(self.template, self.data, ASSETS, self.out)
        spec = inline(file=self.out.name, slide=1, chart=1, window=[1, 2])
        del spec["x"], spec["series"]
        d = read_plot(spec, self.base)
        self.assertEqual(len(d.x), 13)
        self.assertEqual(d.names[1:], ["参考", "估计"])
        with self.assertRaises(ValueError):
            read_plot(dict(spec, chart=99), self.base)

    def test_derived_summary_uses_displayed_dataset(self):
        d = resolve_plots(self.data["slides"][0]["plots"], ASSETS)["9"]
        values = [abs(a - b) for a, b in zip(*d.columns[1:])]
        intervals = [values[:73], values[73:], values]
        funcs = [
            lambda x: sum(x) / len(x),
            lambda x: math.sqrt(sum(v * v for v in x) / len(x)),
            max,
        ]
        for slot, fn in zip(["27", "30", "33"], funcs):
            slide = self.data["slides"][1]
            series = slide["plots"][slot]["series"][0]
            self.assertEqual(series["name"], slide["text"][str(int(slot) + 2)])
            y = series["values"]
            self.assertEqual(y, [round(fn(v), 2) for v in intervals])

    def test_an_isolated_measurement_is_visible_without_filling_gaps(self):
        values = [0.25, None, 2.5, None] + list(range(20))
        raw = inline(x=list(range(len(values))), series=[dict(name="观测", values=values)])
        root = ET.fromstring(chart_xml(read_plot(raw, self.base), 7, 3))
        self.assertEqual(root.find(".//c:ser/c:marker/c:symbol", NS).get("val"), "none")
        self.assertEqual([p.get("val") for p in root.findall(".//c:dPt/c:idx", NS)], ["0", "2"])
        self.assertEqual(root.find(".//c:dPt/c:marker/c:symbol", NS).get("val"), "circle")
        self.assertEqual(root.find(".//c:dispBlanksAs", NS).get("val"), "gap")
        self.assertEqual(
            [p.get("idx") for p in root.findall(".//c:yVal//c:pt", NS)][:3],
            ["0", "2", "4"],
        )

    def test_auto_preview_recovers_when_only_the_com_library_is_present(self):
        api = Mock()
        with (
            patch.dict(sys.modules, {"win32com": api, "win32com.client": api.client}),
            patch.object(render.platform, "system", return_value="Windows"),
            patch.object(render, "powerpoint", side_effect=OSError("COM unavailable")),
            patch.object(render, "libreoffice", return_value=[1]) as alt,
            patch.object(render, "contact_sheet"),
            redirect_stdout(StringIO()),
        ):
            source = self.base / "demo.pptx"
            self.assertEqual(render.render(source, self.base), "libreoffice")
            with self.assertRaises(OSError):
                render.render(source, self.base, engine="powerpoint")
            alt.assert_called_once()

    def test_renderer_preserves_open_presentations(self):
        api = Mock()
        app = api.client.DispatchEx.return_value
        app.Presentations.Count = 1
        app.Visible = True
        deck = app.Presentations.Open.return_value
        deck.Slides.Count = 1
        deck.PageSetup.SlideWidth, deck.PageSetup.SlideHeight = 960, 540
        with patch.dict(sys.modules, {"win32com": api, "win32com.client": api.client}):
            self.assertEqual(render.powerpoint(self.base / "demo.pptx", self.base, None, 1280), [1])
        deck.Close.assert_called_once()
        app.Quit.assert_not_called()

    def test_all_supported_slots_repeated_and_including_original_chart(self):
        base = TemplatePackage(self.template)
        items = []
        for n, ids in SLOTS.items():
            raw = scaffold(base.add_slide(n).root, n)
            keep = {
                f"keep_{k}": [sid for sid in raw.get(k, {}) if sid not in ids]
                for k in ("text", "images", "charts", "tables")
            }
            items.append(dict(page=n, **keep, plots={str(sid): inline() for sid in ids}))
        items.append(deepcopy(items[1]))
        self.create({"slides": items})
        report = review(self.out, self.template)
        self.assertEqual([p["template_page"] for p in report["pages"]], [i["page"] for i in items])
        self.assertEqual(
            sum(len(p["charts"]) for p in report["pages"]),
            sum(map(len, SLOTS.values())) + 2,
        )
        d = TemplatePackage(self.out)
        self.assertFalse(d.add_slide(1).root.xpath('.//p:cNvPr[@id="32"]', namespaces=NS))
        with ZipFile(self.out) as z:
            self.assertNotIn("ppt/embeddings/plot1.xlsx", z.namelist())
            self.assertNotIn("ppt/charts/chart2.xml", z.namelist())

    def test_csv_and_two_sheet_excel_ignore_unselected_data(self):
        book = openpyxl.Workbook()
        ws = book.active
        ws.append(["X", "private", "z"])
        ws.append([0, "not exported", 3])
        ws.append([1, 123, None])
        ws.append([2, 234, 5])
        book.create_sheet("other")
        book.save(self.base / "table.xlsx")
        kw = dict(
            kind="scatter",
            file="table.xlsx",
            sheet="Sheet",
            x_column="X",
            columns=["z"],
            x_title="x",
            y_title="z",
            source="teaching",
        )
        data = read_plot(kw, self.base)
        self.assertEqual(data.columns, [[0, 1, 2], [3, None, 5]])
        (self.base / "data.csv").write_text("x,y\n0,1\n2,2\n", encoding="utf-8-sig")
        d = read_plot(
            dict(kind="line", file="data.csv", x_title="t", y_title="y", source="test"),
            self.base,
        )
        self.assertEqual(d.columns, [[0, 2], [1, 2]])
        ws["C3"] = "=1+2"
        book.save(self.base / "table.xlsx")
        with self.assertRaisesRegex(ValueError, "公式"):
            read_plot(kw, self.base)

    def test_reference_and_data_validation(self):
        for args in (
            dict(x=[0, 1, 2]),
            dict(x=[1, 1, 2, 3]),
            dict(source=" "),
            dict(series=[{"name": "y", "values": [1, 2, 3, float("nan")]}]),
            dict(window=[0, 10]),
            dict(y_bounds=[1, 2]),
            dict(emphasis="A"),
            dict(unknown_field="ignored?"),
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                read_plot(inline(**args), self.base)
        with self.assertRaises(ValueError):
            resolve_plots(
                {"9": inline(), "10": dict(zoom_of=9, window=[0, 2], x=[1, 2])},
                self.base,
            )
        with self.assertRaises(ValueError):
            resolve_plots({"9": dict(zoom_of=9, window=[0, 2])}, self.base)
        data = read_plot(
            inline(kind="bar", x=["非常长的横轴标签" + str(i) for i in range(4)]),
            self.base,
        )
        with self.assertRaisesRegex(ValueError, "过密"):
            chart_xml(data, 3, 3)

    def test_declared_data_cannot_be_silently_replaced(self):
        job = deepcopy(self.data)
        job["slides"][0]["images"] = {"9": "fig.png"}
        with self.assertRaisesRegex(ValueError, "重复"):
            build(self.template, job, ASSETS, self.out)
        job["slides"][0]["plots"]["777"] = inline()
        with self.assertRaisesRegex(ValueError, "777"):
            build(self.template, job, ASSETS, self.out)
        self.assertFalse(self.out.exists())

    def test_literal_strings_and_gaps_are_preserved(self):
        s = deepcopy(self.data["slides"][0])
        s["plots"] = {
            "9": inline(kind="scatter", series=[dict(name="=A1", values=[3, None, 5, 7])]),
            "10": inline(),
        }
        self.create({"slides": [s]})
        with ZipFile(self.out) as z:
            ref = next(k for k in z.namelist() if k.startswith("ppt/embeddings/plot"))
            sheet = openpyxl.load_workbook(BytesIO(z.read(ref)))["Data"]
            self.assertEqual((sheet["B1"].value, sheet["B1"].data_type), ("=A1", "s"))
            self.assertIsNone(sheet["B3"].value)
        self.assertEqual(native_data(self.out, 1, 1)[1][0]["values"], ["3.0", None, "5.0", "7.0"])

    def test_detect_tampered_workbook_and_axis(self):
        build(self.template, self.data, ASSETS, self.out)
        for kind in ("workbook", "axis"):
            dst = self.base / (kind + ".pptx")
            changed = False
            with ZipFile(self.out) as z, ZipFile(dst, "w") as w:
                for name in z.namelist():
                    raw = z.read(name)
                    if not changed and kind == "workbook" and name.endswith(".xlsx"):
                        book = openpyxl.load_workbook(BytesIO(raw))
                        book["Data"]["B2"] = 135
                        out = BytesIO()
                        book.save(out)
                        raw = out.getvalue()
                        changed = True
                    if not changed and kind == "axis" and name.startswith("ppt/charts/chart"):
                        root = ET.fromstring(raw)
                        root.find(".//c:valAx/c:majorUnit", NS).set("val", "0.001")
                        raw = ET.tostring(root)
                        changed = True
                    w.writestr(name, raw)
            self.assertTrue(changed)
            with (
                redirect_stdout(StringIO()),
                self.assertRaisesRegex(ValueError, "独立工作簿"),
            ):
                check(self.demo, dst, self.template)

    def test_review_detects_mismatched_pdf_and_numeric_collisions(self):
        build(self.template, self.data, ASSETS, self.out)
        pdf = self.base / "bad.pdf"
        with fitz.open() as doc:
            for i in range(2):
                p = doc.new_page(width=960, height=540)
                for x in range(36):
                    p.insert_text((x * 2 + 100, 180), str(1000 + x))
            doc.save(pdf)
        report = review(self.out, self.template, pdf)
        self.assertTrue({"pdf_content", "tick_overlap"} <= {f["code"] for f in report["findings"]})

    def test_no_render_never_claims_visual_verification_or_overwrites(self):
        with redirect_stdout(StringIO()):
            result = finish(self.demo, self.out, self.template, no_render=True)
        self.assertFalse(result["pdf_checked"])
        self.assertTrue(self.out.is_file())
        self.assertFalse(self.out.with_suffix(".pdf").exists())
        with self.assertRaisesRegex(ValueError, "同名"):
            finish(self.demo, self.out, self.template, no_render=True)

    def test_detect_unit_on_a_separate_line_below_the_real_frame(self):
        root = TemplatePackage(self.template).add_slide(21).root
        for sid, start, beyond in (
            (4, (130, 125), (400, 165)),
            (12, (670, 200), (750, 232)),
        ):
            shape = root.xpath(f'.//p:sp[p:nvSpPr/p:cNvPr[@id="{sid}"]]', namespaces=NS)[0]
            runs = shape.findall(".//a:t", NS)
            for node in runs:
                node.text = ""
            runs[0].text = "Observed rate 0.025 L/min"
            with fitz.open() as doc:
                page = doc.new_page(width=960, height=540)
                page.insert_text(start, "Observed rate 0.025")
                page.insert_text(beyond, "L/min")
                flags = _pdf_issues(page, root)
                self.assertTrue(
                    any(f["code"] == "text_overflow" and f"#{sid} " in f["message"] for f in flags)
                )

    def test_review_without_manifest_does_not_trust_marker_only(self):
        build(self.template, self.data, ASSETS, self.out)
        for kind, expected in (
            ("remove", {"missing_workbook"}),
            ("move", {"unmatched_layout", "chart_overlap"}),
        ):
            dst = self.base / (kind + ".pptx")
            changed = False
            with ZipFile(self.out) as z, ZipFile(dst, "w") as w:
                for name in z.namelist():
                    if not changed and kind == "remove" and name.endswith(".xlsx"):
                        changed = True
                        continue
                    raw = z.read(name)
                    if kind == "move" and name == "ppt/slides/slide1.xml":
                        node = ET.fromstring(raw)
                        right = node.findall(".//p:graphicFrame/p:xfrm/a:off", NS)[1]
                        right.set("x", str(2 * 914400))
                        raw = ET.tostring(node)
                        changed = True
                    w.writestr(name, raw)
            self.assertTrue(changed)
            issues = review(dst, self.template)["findings"]
            self.assertTrue(expected <= {i["code"] for i in issues}, issues)

    def test_repeated_footer_and_same_layout_are_review_notes(self):
        build(self.template, {"slides": [self.data["slides"][0]] * 4}, ASSETS, self.out)
        results = review(self.out, self.template)["findings"]
        self.assertTrue({"repeated_layout", "repeated_footer"} <= {i["code"] for i in results})
        self.assertTrue(all(i["level"] == "warning" for i in results))
