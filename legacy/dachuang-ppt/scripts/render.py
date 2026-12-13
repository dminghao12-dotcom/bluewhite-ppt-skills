#!/usr/bin/env python3
"""大创 / 项目答辩 PPT 跨平台渲染脚本。

优先用 LibreOffice + poppler（或 PyMuPDF）；Windows 缺失 LibreOffice 时自动回退
到本机 PowerPoint / WPS 的 COM 接口导出逐页 PNG 与 PDF。

用法：
    python scripts/render.py out/样张.pptx [out/render]
"""
import os
import re
import shutil
import subprocess
import sys


def _find_soffice():
    office = shutil.which('soffice') or shutil.which('libreoffice')
    if office:
        return office
    for cand in ('/Applications/LibreOffice.app/Contents/MacOS/soffice',
                 r'C:\Program Files\LibreOffice\program\soffice.exe',
                 r'C:\Program Files (x86)\LibreOffice\program\soffice.exe'):
        if os.path.exists(cand):
            return cand
    return None


def _render_com(src, out_dir, stem, width=1600):
    try:
        import win32com.client
    except ImportError:
        sys.exit('缺少 pywin32：python -m pip install pywin32；或安装 LibreOffice 渲染')
    app = win32com.client.DispatchEx('PowerPoint.Application')
    deck = None
    try:
        deck = app.Presentations.Open(src, ReadOnly=True, Untitled=False, WithWindow=False)
        count = deck.Slides.Count
        if not count:
            sys.exit(f'{os.path.basename(src)} 里没有幻灯片')
        sw, sh = deck.PageSetup.SlideWidth, deck.PageSetup.SlideHeight
        height = round(width * sh / sw) if sw and sh else round(width * 9 / 16)
        pad = max(2, len(str(count)))
        for i in range(1, count + 1):
            deck.Slides(i).Export(os.path.join(out_dir, f'p{i:0{pad}d}.png'), 'PNG', width, height)
        try:
            deck.SaveAs(os.path.join(out_dir, f'{stem}.pdf'), 32)  # ppSaveAsPDF
        except Exception as exc:
            print(f'⚠ PDF 导出失败（逐页 PNG 已生成）：{exc}', file=sys.stderr)
    finally:
        if deck is not None:
            try:
                deck.Close()
            except Exception:
                pass
        try:
            app.Quit()
        except Exception:
            pass
    return count


def render(pptx_path, out_dir=None):
    src = os.path.abspath(pptx_path)
    if not os.path.exists(src):
        sys.exit(f'找不到文件：{src}')
    stem = os.path.splitext(os.path.basename(src))[0]
    out_dir = os.path.abspath(out_dir) if out_dir else os.path.join(os.path.dirname(src), 'render')
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        if re.match(r'^p-?\d+\.png$', f):
            os.remove(os.path.join(out_dir, f))

    office = _find_soffice()
    pdftoppm = shutil.which('pdftoppm')
    fitz = None
    if office and not pdftoppm:
        try:
            import pymupdf as _fitz
            fitz = _fitz
        except ImportError:
            try:
                import fitz as _fitz
                fitz = _fitz
            except ImportError:
                pass

    if office and (pdftoppm or fitz):
        subprocess.run([office, '--headless', '--convert-to', 'pdf', '--outdir', out_dir, src],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pdf = os.path.join(out_dir, f'{stem}.pdf')
        if fitz is not None:
            doc = fitz.open(pdf)
            count = len(doc)
            pad = max(2, len(str(count)))
            for i, page in enumerate(doc, 1):
                page.get_pixmap(dpi=100).save(os.path.join(out_dir, f'p{i:0{pad}d}.png'))
            doc.close()
        else:
            subprocess.run([pdftoppm, '-r', '100', '-png', pdf, os.path.join(out_dir, 'p')], check=True)
            count = len([f for f in os.listdir(out_dir) if re.match(r'^p-\d+\.png$', f)])
        engine = 'LibreOffice'
    elif sys.platform == 'win32':
        print('未找到 soffice/pdftoppm，改用 PowerPoint/WPS COM 渲染', file=sys.stderr)
        count = _render_com(src, out_dir, stem)
        engine = 'PowerPoint/WPS COM'
    else:
        sys.exit('未找到 soffice / pdftoppm；非 Windows 环境请安装 LibreOffice 与 pymupdf（或 poppler）')

    print(f'{out_dir}: {count} pages rendered ({engine})')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    render(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
