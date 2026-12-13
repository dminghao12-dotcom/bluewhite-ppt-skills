"""不依赖 LibreOffice 的兜底渲染（Windows）。

用本机 PowerPoint 的 COM（WPS 也注册了同名 ProgID，实测可用）导出 PDF 与逐页 PNG，
产物布局与 render.sh + pdftoppm 一致：<deck>.pdf、qa/p-<n>.png。

    python bluedeck/render_wps.py deck.pptx [输出目录] [基准名]
"""
import sys
from pathlib import Path

WIDTH = 1600  # 与 pdftoppm -r 100 的输出宽度接近


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).resolve()
    if not src.exists():
        sys.exit(f'找不到文件：{src}')
    out_dir = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else src.parent
    stem = sys.argv[3] if len(sys.argv) > 3 else src.stem
    qa = out_dir / 'qa'
    qa.mkdir(parents=True, exist_ok=True)
    for old in qa.glob('p-*.png'):
        old.unlink()

    if sys.platform != 'win32':
        sys.exit('未找到 soffice / pdftoppm；非 Windows 环境请安装 LibreOffice 与 poppler')

    try:
        import win32com.client
    except ImportError:
        sys.exit('缺少 pywin32：python -m pip install pywin32；或安装 LibreOffice 走 soffice 渲染')

    app = win32com.client.DispatchEx('PowerPoint.Application')
    deck = None
    try:
        deck = app.Presentations.Open(str(src), ReadOnly=True, Untitled=False, WithWindow=False)
        count = deck.Slides.Count
        if not count:
            sys.exit(f'{src.name} 里没有幻灯片')
        sw, sh = deck.PageSetup.SlideWidth, deck.PageSetup.SlideHeight
        height = round(WIDTH * sh / sw) if sw and sh else round(WIDTH * 9 / 16)
        pad = len(str(count))
        for i in range(1, count + 1):
            deck.Slides(i).Export(str(qa / f'p-{i:0{pad}d}.png'), 'PNG', WIDTH, height)
        try:
            deck.SaveAs(str(out_dir / f'{stem}.pdf'), 32)  # ppSaveAsPDF
        except Exception as exc:  # PDF 失败不影响逐页 PNG 自检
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
    print(count)


if __name__ == '__main__':
    main()
