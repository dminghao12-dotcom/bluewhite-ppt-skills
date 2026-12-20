"""Export slide speaker notes to a Word rehearsal script (one section per slide).

    python scripts/notes_docx.py --input deck.pptx --output 讲稿.docx [--rate 240]

rate = spoken Chinese characters per minute used for the time estimate.
"""
import argparse
import re
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from pptx import Presentation
from style_library import load_job, job_style, STYLES
from template_slots import frame

BLUE = RGBColor(0x1D, 0x50, 0xA2)


def set_font(run, size, bold=False, color=None):
    run.font.name = 'Arial'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    run.font.size = Pt(size)
    run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color


def slide_title(slide, style=None, page=None):
    """页标题：info 风格按形状名取（页标题编号 + 页标题 / 封面题目 / 目录 / 结束页）；其他稿子取 y≈0.93 in 的粗体或最大字。"""
    named = {sh.name: sh.text_frame.text.strip().replace('\n', ' ') for sh in slide.shapes if sh.has_text_frame}
    by_id = {int(el.get('id')): ''.join(t.text or '' for t in el.getparent().getparent().findall(
        '{*}txBody/{*}p/{*}r/{*}t')) for el in slide._element.findall('.//{*}nvSpPr/{*}cNvPr')}
    # These titles are nested in groups. Top-level point-size heuristics pick a body
    # paragraph or chapter number instead. IDs apply only to the verified page.
    if style == 'scholar':
        active = {2:103, 5:113, 8:123, 12:118, 14:108}
        if page in active:
            return '目录　' + by_id[active[page]]
        if page in (1,17):
            return by_id[11]
        num, heading = (129,130) if page == 3 else (7,8)
        return by_id[num] + ' ' + by_id[heading]
    if style == 'project':
        if page == 2:
            return by_id[40]
        if page in (1,20):
            return by_id[4]
        # For the three results pages, use the actual sub-project heading.
        if page in (10,11,12):
            return by_id[23]
        if page < 16:
            return by_id[6 if page < 9 else 7]
        return by_id[{16:4, 17:5, 18:5, 19:46}[page]]
    if style == 'journal' and page in (12,22,28,42,53):
        return by_id[9] + ' ' + by_id[6]
    if style == 'journal' and page in (9,10,11):
        return by_id[{9:34, 10:69, 11:55}[page]]
    if style == 'journal' and page is not None and 13 <= page <= 58:
        for shape in slide._element.findall('.//{*}sp'):
            sid = int(shape[0][0].get('id'))
            if not by_id.get(sid):
                continue
            x,y,w,h = frame(shape)
            if y < 0.9 and x > 1.0 and h >= 0.38 and not by_id[sid].isdigit():
                return by_id[sid]
    if by_id.get(81) == '汇报提纲' and by_id.get(82) == 'CONTENTS':
        return '汇报提纲'
    for num, header in ((90, 92), (33, 32)):
        if re.fullmatch(r'\d+(?:\.\d+)+', by_id.get(num,'')) and by_id.get(header):
            return by_id[num] + ' ' + by_id[header]
    if '页标题' in named:
        return (named.get('页标题编号', '') + ' ' + named['页标题']).strip()
    for key, fallback in (('封面题目', None), ('结束主句', None), ('目录项', '目录')):
        if key in named:
            return fallback or named[key]
    best, best_key = '', None
    for shape in slide.shapes:
        if not shape.has_text_frame or not shape.text_frame.text.strip():
            continue
        value = shape.text_frame.text.strip().replace('\n', ' ')
        top = shape.top / 914400
        sizes = [r.font.size.pt for p in shape.text_frame.paragraphs for r in p.runs if r.font.size]
        size = max(sizes, default=0)
        key = (0, abs(top - 0.93)) if 0.85 < top < 1.05 and size >= 17 else (1, -size)
        if best_key is None or key < best_key:
            best, best_key = value, key
    return best


def split_notes(value):
    # Keep all source notes in Word, outside the estimated speaking time.
    lines = value.strip().splitlines()
    if lines and lines[0].strip() in ('讲解', '讲稿', 'Notes'):
        lines = lines[1:]
    for i,line in enumerate(lines):
        if line.strip() in ('资料与口径','来源','参考资料','Sources'):
            return '\n'.join(lines[:i]).strip(), '\n'.join(lines[i+1:]).strip()
    return '\n'.join(lines).strip(), ''


def spoken_length(value):
    value = re.sub(r'https?://\S+', '', value)
    return len(re.sub(r'[\s，。、；：！？“”（）,.;:!?()\-]', '', value))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--content',type=Path, help='同一次生成的内容清单，用于识别分组标题')
    parser.add_argument('--rate', type=int, default=240)
    args = parser.parse_args()
    deck = Presentation(args.input)
    if args.rate <= 0:
        parser.error('每分钟字数必须为正数')
    job = load_job(args.content) if args.content else None
    if job and len(job['slides']) != len(deck.slides):
        parser.error('内容清单与成稿页数不同')
    kind = job_style(job) if job else None
    accent = RGBColor.from_string(STYLES[kind]['color']) if kind else BLUE
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Arial'
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    style.font.size = Pt(12)
    entries = []
    for number, slide in enumerate(deck.slides, 1):
        notes = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ''
        page = job['slides'][number-1]['page'] if job else None
        spoken, refs = split_notes(notes)
        entries.append((number, slide_title(slide,kind,page), spoken, refs))
    total = sum(spoken_length(n) for _, _, n, _ in entries)
    head = doc.add_paragraph()
    topic = deck.core_properties.title
    if not topic or topic == 'PowerPoint Presentation':
        topic = args.input.stem
    set_font(head.add_run(topic), 18, True, accent)
    head.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info = doc.add_paragraph()
    set_font(info.add_run(f'讲稿 · 共 {len(entries)} 页 · 约 {total} 字 · 预计 {total / args.rate:.1f} 分钟（按每分钟 {args.rate} 字）'), 10.5)
    info.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for number, title, notes, refs in entries:
        heading = doc.add_paragraph()
        heading.paragraph_format.keep_with_next = True
        heading.paragraph_format.space_before = Pt(14)
        set_font(heading.add_run(f'第 {number} 页  {title}'), 13, True, accent)
        if not notes and not refs:
            set_font(doc.add_paragraph().add_run('（本页无讲稿）'), 11, color=RGBColor(0x7F, 0x7F, 0x7F))
            continue
        lines = [l for l in notes.split('\n') if l.strip()]
        for i, line in enumerate(lines):
            paragraph = doc.add_paragraph()
            # 让朗读时长跟随本页最后一段，长讲稿仍可在段落间自然分页。
            paragraph.paragraph_format.keep_with_next = i == len(lines)-1
            paragraph.paragraph_format.keep_together = len(line) < 300
            paragraph.paragraph_format.line_spacing = 1.5
            paragraph.paragraph_format.space_after = Pt(4)
            set_font(paragraph.add_run(line.strip()), 12)
        if refs:
            source = doc.add_paragraph()
            source.paragraph_format.keep_with_next = True
            source.paragraph_format.space_before = Pt(2)
            source.paragraph_format.space_after = Pt(3)
            set_font(source.add_run('资料与口径　' + refs), 9, color=RGBColor(0x54,0x61,0x70))
        seconds = round(spoken_length(notes) / args.rate * 60)
        meta = doc.add_paragraph()
        set_font(meta.add_run(f'约 {seconds} 秒'), 9.5, color=RGBColor(0x7F, 0x7F, 0x7F))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('xb') as stream:
        doc.save(stream)
    print(f'Wrote rehearsal script for {len(entries)} slides (~{total / args.rate:.1f} min) -> {args.output}')


if __name__ == '__main__':
    main()
