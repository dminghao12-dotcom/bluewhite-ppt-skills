"""Local, data-preserving inputs for the native research chart slots."""

import csv
from dataclasses import dataclass
from itertools import chain
from math import isfinite
from pathlib import Path
from zipfile import ZipFile

from template_package import NS, PRES, R, _rels_path, _target, _xml
from template_slots import ASSETS


@dataclass
class Plot:
    kind: str
    x: list
    series: list
    x_title: str
    y_title: str
    source: str
    y_bounds: object = None
    emphasis: object = None
    fit_line: bool = False
    palette_start: int = 0

    @property
    def columns(self):
        return [self.x] + [s["values"] for s in self.series]

    @property
    def names(self):
        return [self.x_title] + [s["name"] for s in self.series]


def _text(value, label):
    if not isinstance(value, str) or not value.strip() or "\n" in value or "\r" in value:
        raise ValueError(f"{label} 需要非空的单行文字")
    return value.strip()


def _number(value):
    if isinstance(value, bool):
        raise ValueError("布尔值不是图表读数")
    try:
        n = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"图表不能读取数值 {value!r}，请核对列和单位") from exc
    if not isfinite(n):
        raise ValueError("图表不接受 NaN 或无穷值，请将缺测值明确留空")
    return n


def _links(z, part):
    return {
        r.get("Id"): _target(part, r)
        for r in _xml(z.read(_rels_path(part)))
        if r.get("TargetMode") != "External"
    }


def _cached(node, label):
    if node is None:
        raise ValueError(f"{label} 缺少数据，需提供原始表格")
    count = node.find(".//c:ptCount", NS)
    points = node.findall(".//c:pt", NS)
    if count is None or not points or node.find("c:multiLvlStrRef", NS) is not None:
        raise ValueError(f"{label} 缺少可读的单层图表缓存，请提供 CSV 或 Excel")
    size = int(count.get("val"))
    if not 0 < size <= 1048575:
        raise ValueError("图表点数超出工作表容量")
    out = [None] * size
    seen = set()
    for p in points:
        i = int(p.get("idx"))
        if not 0 <= i < len(out) or i in seen:
            raise ValueError(f"{label} 数据点序号重复或越界")
        seen.add(i)
        out[i] = p.findtext("c:v", None, NS)
    return out


def native_data(path, slide, chart):
    """Use the data currently plotted in the source. Never dereference external workbooks."""
    if any(type(i) is not int or i < 1 for i in (slide, chart)):
        raise ValueError("PPTX 需指定从 1 开始的 slide、chart 序号")
    with ZipFile(path) as z:
        try:
            sid = _xml(z.read(PRES)).findall("p:sldIdLst/p:sldId", NS)[slide - 1]
            part = _links(z, PRES)[sid.get(f"{{{R}}}id")]
            ref = _xml(z.read(part)).findall(".//c:chart", NS)[chart - 1]
            target = _links(z, part)[ref.get(f"{{{R}}}id")]
            root = _xml(z.read(target))
        except (KeyError, IndexError) as exc:
            raise ValueError(f"找不到第 {slide} 页第 {chart} 个内嵌图表") from exc
    chart_types = [node for node in root.findall(".//c:plotArea/*", NS) if node.findall("c:ser", NS)]
    if len(chart_types) != 1:
        raise ValueError("组合图需先核对坐标轴、单位与系列，再用原始数据绘制")
    series, x = [], None
    for j, s in enumerate(root.findall(".//c:plotArea/*/c:ser", NS), 1):
        xy = s.find("c:xVal", NS) is not None
        xx = _cached(s.find("c:xVal" if xy else "c:cat", NS), "横坐标")
        if x is not None and x != xx:
            raise ValueError("系列的横坐标不同，请先按实测时间对齐，缺测处留空")
        x = xx
        vals = _cached(s.find("c:yVal" if xy else "c:val", NS), "纵坐标")
        name = s.findtext("c:tx/c:v", None, NS) or s.findtext("c:tx//c:pt/c:v", None, NS)
        series.append({"name": name or f"系列{j}", "values": vals})
    return x, series


def _tabular(path, spec):
    if path.suffix.lower() == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.reader(handle))
    else:
        import openpyxl

        book = openpyxl.load_workbook(path, read_only=True, data_only=False, keep_links=False)
        try:
            if "sheet" not in spec and len(book.sheetnames) > 1:
                raise ValueError("多工作表请指定 sheet 名称")
            sheet = book[spec["sheet"]] if "sheet" in spec else book.active
            rows = [list(row) for row in sheet.values]
        finally:
            book.close()
    if len(rows) < 2 or not rows[0]:
        raise ValueError("数据表需要首行列名和至少一行数据")
    header = rows[0]
    xname = spec.get("x_column", header[0])
    names = spec.get("columns", [h for h in header if h != xname and h is not None])
    if not isinstance(names, list) or xname in names or not names:
        raise ValueError("columns 只填写要画出的数据列名")
    keys = [xname, *names]
    for k in keys:
        if header.count(k) != 1 or not isinstance(k, str):
            raise ValueError(f"列名不存在或不唯一：{k}")
    ids = [header.index(k) for k in keys]
    cols = [[] for _ in ids]
    for idx, row in enumerate(rows[1:], 2):
        if not any(v not in (None, "") for v in row):
            continue
        if len(row) <= max(ids):
            raise ValueError(f"第 {idx} 行缺列，缺测时请保留空单元格")
        for i, col in zip(ids, cols):
            v = row[i]
            if isinstance(v, str) and v.startswith("="):
                raise ValueError(f"第 {idx} 行含公式，先核算并导出为数值")
            col.append(v)
    return cols[0], [dict(name=k, values=col) for k, col in zip(names, cols[1:])]


def _interval(v, name):
    if not isinstance(v, list) or len(v) != 2 or _number(v[1]) <= _number(v[0]):
        raise ValueError(f"{name} 需要 [下限, 上限]，且下限应小于上限")
    return tuple(map(_number, v))


def read_plot(spec, base):
    """Resolve a local PPTX, flat table or inline arrays. No interpolation or resampling."""
    if not isinstance(spec, dict) or spec.get("kind") not in ("line", "scatter", "bar"):
        raise ValueError("图表 kind 可选 line、scatter、bar")
    kind = spec["kind"]
    allowed = {"kind", "source", "x_title", "y_title", "window", "y_bounds", "names", "emphasis", "fit_line", "palette_start"}
    if "file" in spec:
        raw = _text(spec["file"], "file")
        p = ASSETS / raw[2:] if raw.startswith("@/") else Path(base) / raw
        ext = p.suffix.lower()
        if ext == ".pptx":
            x, series = native_data(p, spec.get("slide"), spec.get("chart"))
            allowed.update({"file", "slide", "chart"})
        elif ext in (".csv", ".xlsx"):
            x, series = _tabular(p, spec)
            allowed.update({"file", "x_column", "columns"})
            if ext == ".xlsx":
                allowed.add("sheet")
        else:
            raise ValueError("只读取本地 .csv、.xlsx 或 .pptx 图表")
    else:
        allowed.update({"x", "series"})
        x, series = spec.get("x"), spec.get("series")
    if set(spec) - allowed:
        raise ValueError(f"未知或混用的图表字段：{sorted(set(spec) - allowed)}")
    if not isinstance(x, list) or not x or not isinstance(series, list) or not 1 <= len(series) <= 4:
        raise ValueError("请提供横坐标及 1–4 条系列，更多系列请拆分比较")
    if len(x) > 1048575:
        raise ValueError("数据超过单个工作表容量，请按有依据的时间窗口拆分")
    if not all(isinstance(s, dict) for s in series):
        raise ValueError("系列须提供 name 和 values")
    names = spec.get("names", [s.get("name") for s in series])
    if not isinstance(names, list) or len(names) != len(series):
        raise ValueError("names 数量需要与系列数一致")
    names = [_text(n, "系列名") for n in names]
    if len(set(names)) != len(names):
        raise ValueError("数据系列重名，请通过 names 明确区分")
    if kind == "bar":
        if "window" in spec:
            raise ValueError("柱图请直接提供所需分类")
        if any(not isinstance(n, (int, float, str)) or isinstance(n, bool)
               or isinstance(n,float) and not isfinite(n) for n in x):
            raise ValueError("分类标签有缺失")
        x = [_text(str(n), "分类名") for n in x]
        if len(set(x)) != len(x):
            raise ValueError("分类标签重复")
    else:
        x = [_number(v) for v in x]
        if kind == "line" and any(b <= a for a, b in zip(x, x[1:])):
            raise ValueError("折线图横坐标应严格递增，请核对时刻或改用散点图")
    keep = list(range(len(x)))
    if "window" in spec:
        low, high = _interval(spec["window"], "window")
        if low < min(x) or high > max(x):
            raise ValueError("局部窗口超出源数据范围，不能外推")
        keep = [i for i, n in enumerate(x) if low <= n <= high]
    if len(keep) < (1 if kind == "bar" else 2):
        raise ValueError("所选范围内的数据点不足")
    result = []
    for name, s in zip(names, series):
        values = s.get("values")
        if not isinstance(values, list) or len(values) != len(x):
            raise ValueError(f"{name} 读数与横坐标长度不符")
        nums = [None if v is None or v == "" else _number(v) for v in values]
        data = [nums[i] for i in keep]
        if sum(v is not None for v in data) < (2 if kind == "line" else 1):
            raise ValueError(f"{name} 在选定范围内有效数据不足")
        result.append(dict(name=name, values=data))
    bounds = _interval(spec["y_bounds"], "y_bounds") if "y_bounds" in spec else None
    if bounds:
        vals = [v for v in chain.from_iterable(s["values"] for s in result) if v is not None]
        if (
            min(vals) < bounds[0]
            or max(vals) > bounds[1]
            or kind == "bar"
            and not bounds[0] <= 0 <= bounds[1]
        ):
            raise ValueError("纵轴范围不能截断数据，柱图必须含零")
    emphasis = spec.get("emphasis")
    if emphasis is not None and (kind != "bar" or len(series) != 1 or emphasis not in x):
        raise ValueError("emphasis 须是单系列柱状图中存在的分类名")
    trend=spec.get('fit_line',False)
    offset=spec.get('palette_start',0)
    if not isinstance(trend,bool) or (trend and kind!='scatter'):
        raise ValueError('fit_line=true 只适用于散点图')
    if trend and any(len({x[i] for i,y in zip(keep,s['values']) if y is not None})<2 for s in result):
        raise ValueError('拟合直线需要每组至少两个不同横坐标')
    if type(offset)!=int or not 0<=offset<=3:raise ValueError('palette_start 应为 0 至 3')
    return Plot(
        kind,
        [x[i] for i in keep],
        result,
        _text(spec.get("x_title"), "x_title"),
        _text(spec.get("y_title"), "y_title"),
        _text(spec.get("source"), "source"),
        bounds,
        emphasis, trend, offset,
    )


def resolve_plots(specs, base):
    """A detail view inherits every value, unit and series from the full view."""
    ids = {str(k): v for k, v in specs.items()}
    result = {}
    for key, spec in ids.items():
        if isinstance(spec, dict) and "zoom_of" in spec:
            original = ids.get(str(spec["zoom_of"]))
            if (
                set(spec) - {"zoom_of", "window", "y_bounds"}
                or "window" not in spec
                or not isinstance(original, dict)
                or original.get("kind") not in ("line", "scatter")
                or "window" in original
                or "zoom_of" in original
            ):
                raise ValueError("局部图需要同页完整的数值主图及 window，不能另传数据")
            spec = dict(original, window=spec["window"])
            spec.pop("y_bounds", None)
            if "y_bounds" in ids[key]:
                spec["y_bounds"] = ids[key]["y_bounds"]
        result[key] = read_plot(spec, base)
    return result
