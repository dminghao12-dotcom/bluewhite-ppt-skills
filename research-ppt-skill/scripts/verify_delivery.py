#!/usr/bin/env python3
"""交付前三份文件的一致性验收：PPTX / PDF / Word 讲稿。

    python scripts/verify_delivery.py --pptx out/slides.pptx --pdf out/slides.pdf \
        --docx out/讲稿.docx [--rate 240]

检查：PPTX 页数 == PDF 页数；16:9；每页有备注；核对每页完整讲稿和资料；
统计讲稿字符数与估算时长；打印三份文件的 sha256 前 12 位。
任一项失败打印 FAIL 并以 1 退出——不要只用“文件生成了”宣布交付。
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pptx', type=Path, required=True)
    ap.add_argument('--pdf', type=Path, required=True)
    ap.add_argument('--docx', type=Path)
    ap.add_argument('--rate', type=int, default=240, help='讲稿语速，字/分钟')
    ap.add_argument('--min-note-chars', type=int, default=10,
                    help='低于这个长度的备注视为空（结束页 15 字左右是正常的）')
    args = ap.parse_args()

    if args.rate<=0:ap.error('语速必须为正数')
    from notes_docx import split_notes,spoken_length
    from pptx import Presentation
    import pymupdf

    report = {'errors': [], 'warnings': []}
    prs = Presentation(args.pptx)
    pdf = pymupdf.open(args.pdf)
    slides = list(prs.slides)
    notes = [(s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide else '')
             for s in slides]

    report['pptx_pages'] = len(slides)
    report['pdf_pages'] = pdf.page_count
    ratio = prs.slide_width / prs.slide_height
    report['aspect'] = round(ratio, 3)
    if len(slides) != pdf.page_count:
        report['errors'].append(f'PPTX {len(slides)} 页与 PDF {pdf.page_count} 页不一致')
    if abs(ratio - 16 / 9) > 0.01:
        report['errors'].append(f'页面不是 16:9（{report["aspect"]}）')

    pairs = [split_notes(note) for note in notes]
    empty = [i+1 for i,(n,_) in enumerate(pairs) if spoken_length(n)<args.min_note_chars]
    if empty:
        report['errors'].append(f'以下页缺少有效讲稿：{empty}')
    total=sum(spoken_length(n) for n,_ in pairs)
    report['note_chars']=total
    report['est_minutes']=round(total/args.rate,1)
    if args.docx:
        from docx import Document
        body='\n'.join(p.text for p in Document(args.docx).paragraphs)
        normalize=lambda s: re.sub(r'\s+','',s)
        blocks=re.split(r'(?m)^第\s*(\d+)\s*页[^\n]*\n',body)[1:]
        if blocks:
            if [int(k) for k in blocks[::2]]!=list(range(1,len(pairs)+1)):
                report['errors'].append('Word 章节号、顺序或页数与 PPT 不一致')
            for k,((talk,src),block) in enumerate(zip(pairs,blocks[1::2]),1):
                section=re.sub(r'(?m)^约\s*\d+\s*秒\s*$', '',block)
                script,_,refs=section.partition('资料与口径')
                if normalize(script)!=normalize(talk) or normalize(refs)!=normalize(src):
                    report['errors'].append(f'第 {k} 页的讲稿或资料与 Word 不同')
        else:
            text=normalize(body)
            for k,(talk,_) in enumerate(pairs,1):
                left,found,right=text.partition(normalize(talk)) if talk else (text,'','')
                if not found:report['errors'].append(f'Word 未按顺序包含第 {k} 页完整讲稿')
                else:text=right
        if '讲稿' not in body[:200]:
            report['warnings'].append('Word 开头不像 notes_docx 的标题行，确认用的是导出的那一份')

    report['files'] = {p.name: {'mb': round(p.stat().st_size / 1048576, 2), 'sha256': sha(p)}
                       for p in (args.pptx, args.pdf, args.docx) if p}
    report['ok'] = not report['errors']
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
