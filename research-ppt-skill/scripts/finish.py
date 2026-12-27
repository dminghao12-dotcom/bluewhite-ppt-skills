"""Build an academic deck, check the saved objects, render it and review both sets of pages."""

import argparse
from base64 import b64encode
import tempfile
import json
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path
from zipfile import BadZipFile

from blueprint import build, preview_slide
from style_library import open_deck
from style_library import DEFAULT, STYLES, STYLES_INDEX, job_style, template_path, load_job
from blueprint_check import check
from render import render
from review_deck import review, show
from template_package import TemplatePackage


def reference_images(template, pages, engine, style=None):
    """Render just the distinct template pages used in this report with the actual renderer."""
    numbers = list(dict.fromkeys(pages))
    if not numbers:
        return {}
    with tempfile.TemporaryDirectory(prefix="ppt-reference-") as tmp:
        tmp = Path(tmp)
        deck = open_deck(template, style) if style else TemplatePackage(template)
        for n in numbers:
            preview_slide(deck,n,style)
        selected = tmp / "reference.pptx"
        deck.save(selected)
        del deck
        render(selected, tmp, engine=engine, width=1056)
        return {number: b64encode((tmp / f"slide-{i:02d}.png").read_bytes()).decode("ascii")
                for i, number in enumerate(numbers, 1)}


def compare(folder, report, template=None):
    """Create a per-deck proof without depending on a prebuilt selector or network access."""
    style = report.get('style', DEFAULT)
    originals = reference_images(template_path(template, style), (r["page"] for r in report["pages"]),
                                 report.get("renderer") or "auto", style)
    by_page = STYLES_INDEX[style]
    out = folder / "compare.html"
    with out.open("x", encoding="utf-8") as f:
        f.write("""<!doctype html><html lang="zh-CN"><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>原页与成稿</title>
<style>body{margin:3%;font:16px/1.55 -apple-system,"Microsoft YaHei",sans-serif;background:#eef3f9;color:#153764}
h1{font-size:24px}h2{font-size:17px;margin:2rem 0 .5rem}figure{display:grid;grid-template-columns:1fr 1fr;margin:0;gap:12px}
img{width:100%;background:white;display:block}p{margin:.3em 0}li{color:#7d4016}
@media(max-width:800px){figure{grid-template-columns:1fr}}</style>
<h1>左侧为模板参考，右侧为成稿</h1><p>脱敏页和组件页用教学示例展示布局。窄屏依次上下排列。点击成稿放大检查图例、坐标轴、换行和剪裁。</p>""")
        for row in report["pages"]:
            i, n = row["slide"], row["page"]
            card = by_page[n]
            f.write(f"<h2>{STYLES[style]['name']} 原页 {n}　{escape(card['name'])}　／　成稿 {i}</h2>")
            f.write(f"""<figure><img loading="lazy" alt="原页 {n}" src="data:image/png;base64,{originals[n]}">
<a href="slide-{i:02d}.png"><img loading="lazy" src="slide-{i:02d}.png" alt="成稿 {i}"></a></figure>""")
            options=row.get('layout_match')
            if options:
                names='、'.join(options['chosen']['components'])
                alternatives='、'.join('P'+str(v['page']) for v in options['alternatives']) or '无'
                f.write(f"<p>用途　{escape(options['role'])}　　组件　{escape(names)}　　其他候选　{escape(alternatives)}</p>")
            stats=row.get('body_text')
            if stats:
                f.write(f"<p>正文折算字宽　原文 {stats['original']}　成稿 {stats['actual']}。不含页题和章号，图中数据另看。</p>")
            else:
                f.write(f"<p>整页折算字宽　原文 {row['original']}　成稿 {row['actual']}</p>")
            warnings = row["messages"] + [a["message"] for a in report["findings"] if i in a["pages"]]
            if warnings:
                f.write("<ul>" + "".join("<li>" + escape(m) + "</li>" for m in warnings) + "</ul>")
        f.write("</html>")


def finish(source, path, template, engine="auto", notes=False, no_render=False):
    job = load_job(source)
    if path.suffix.lower() != ".pptx":
        raise ValueError("请指定 .pptx 输出文件名")
    folder = path.parent / (path.stem + "-review")
    pdf = path.with_suffix(".pdf")
    doc = path.with_suffix(".docx")
    if any(p.exists() for p in [folder, path, pdf, doc]):
        raise ValueError("同名输出或检查目录已存在，请另取新名字")
    style = job_style(job)
    template = template_path(template,style)
    rows = build(template, job, source.resolve().parent, path)
    folder.mkdir(parents=True, exist_ok=False)
    check(source, path, template)
    if notes:
        subprocess.run(
            [
                sys.executable,
                str(Path(__file__).with_name("notes_docx.py")),
                "--input",
                str(path),
                "--output",
                str(doc),
                "--content",str(source),
            ],
            check=True,
        )
    preview = None
    renderer = None
    if not no_render:
        renderer = render(path, folder, engine=engine)
        preview = folder / pdf.name
        if not preview.is_file():
            raise ValueError("未导出预览 PDF，请用本地办公软件另存并检查")
    report = review(path, template, preview, style, job, source.resolve().parent)
    if style=='academic':
        from academic_fit import assess
        report['findings'].extend(assess(job,source.resolve().parent,rows))
    # Brief-created jobs get a second pass using final images, text lengths and chart count.
    record=source.parent/'selection.json'
    if record.is_file() and source.name=='content.json':
        from layout_search import review_draft
        prev=json.loads(record.read_text(encoding="utf-8-sig"))
        if isinstance(prev,dict) and prev.get('scene') and prev.get('style')==style and prev.get('pages'):
            if [v.get('chosen',{}).get('page') for v in prev['pages']]==[v['page'] for v in job['slides']]:
                check_fit=review_draft(source,prev['scene'],folder/'选版复核',previous=prev)
                for proof,rec in zip(report['pages'],check_fit['pages']):
                    proof['layout_match']=rec
            else:
                print('成稿页序与原选版记录不同。请按新顺序运行 reports.py match 核对。')
    report["renderer"] = renderer
    for row, actual in zip(rows, report["pages"]):
        if row["page"] != actual["template_page"]:
            raise ValueError(f"第 {row['slide']} 页无法与指定原页匹配")
        actual.update(row)
    (folder / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if preview:
        compare(folder, report, template)
    show(report)
    if any(f["level"] == "error" for f in report["findings"]):
        raise ValueError(f"预览存在错误，请查看 {folder}，保留 PPTX 供修订")
    if preview:
        shutil.move(str(preview), str(pdf))
        print(f"已输出 {path} 和 {pdf}。请逐页查看 {folder / 'compare.html'}。")
    else:
        print(f"已输出 {path}，尚未渲染，需要检查换行和图表。")
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("content", type=Path)
    cli.add_argument("-o", "--out", type=Path, required=True)
    cli.add_argument("--notes", action="store_true", help="另附 Word 讲稿")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--no-render", action="store_true", help="只作结构与数据检查，保留未渲染状态")
    mode.add_argument("--engine", choices=["auto", "libreoffice", "powerpoint"], default="auto")
    cli.add_argument("--template", type=Path)
    args = cli.parse_args()
    try:
        finish(
            args.content, args.out, args.template, args.engine, args.notes, args.no_render
        )
    except (OSError, ValueError, KeyError, TypeError, ImportError, RuntimeError, subprocess.SubprocessError, BadZipFile) as exc:
        sys.exit(f"未完成交付检查：{exc}")
