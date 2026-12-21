"""Check the installed skill in place. No uploads or changes to user files."""
import argparse
import importlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = {'lxml':'lxml.etree', 'Pillow':'PIL.Image', 'python-pptx':'pptx', 'python-docx':'docx',
            'PyMuPDF':'pymupdf', 'openpyxl':'openpyxl'}


def dependencies():
    missing = []
    for package,module in REQUIRED.items():
        try:
            importlib.import_module(module)
            print(f'  {package} {version(package)}')
        except (ImportError,OSError) as exc:
            missing.append(f'{package}（{exc}）')
    if missing:
        raise ValueError('无法载入 ' + '、'.join(missing) +
                         f'。请在同一个 Python 环境运行 "{sys.executable}" -m pip install -r "{ROOT / "requirements.txt"}"')


def main():
    cli = argparse.ArgumentParser(description='核对安装环境，试跑结束后自动清理本次临时目录。')
    cli.add_argument('--style',help='仅检查指定风格。省略时检查当前安装的全部风格。')
    cli.add_argument('--render',action='store_true',help='同时测试本机导出 PDF 与原页对照')
    cli.add_argument('--full',action='store_true',help='使用四风格包中的整套样稿，含 Word 讲稿')
    args = cli.parse_args()
    print('Python',sys.version.split()[0],sys.executable,flush=True)
    dependencies()
    from style_library import DEFAULT, STYLES, style_id, template_path, load_job
    installed = ROOT/'assets'/'editions'
    # Older single-style installations may lack the other three libraries.
    full_bundle = installed.exists() or (ROOT/'assets'/'showcase').exists()
    selected = [style_id(args.style)] if args.style else list(STYLES)
    failed = []
    for key in selected:
        label = STYLES[key]['name']
        try:
            try:
                template_path(style=key)
            except ValueError as exc:
                if not args.style and not full_bundle and key!=DEFAULT and '未找到' in str(exc):
                    print(f'  {label} 未安装，跳过可选风格')
                    continue
                raise
            if args.full:
                source = ROOT/'assets'/'showcase'/key/'content.json'
                if not source.is_file():
                    raise ValueError('本包未附整稿素材，去掉 --full 可运行四份短例。如需完整复现请使用完整包')
            else:
                source = ROOT/'assets'/('room-curve.json' if key==DEFAULT else f'room-{key}.json')
            job = load_job(source)
            with tempfile.TemporaryDirectory(prefix='PPT test ') as tmp:
                out = Path(tmp)/'trial.pptx'
                cmd = [sys.executable,'-B',str(ROOT/'scripts'/'finish.py'),str(source),'-o',str(out)]
                if args.full:
                    cmd.append('--notes')
                if not args.render:
                    cmd.append('--no-render')
                run = subprocess.run(cmd,cwd=tmp,env={**os.environ,'PYTHONIOENCODING':'utf-8'},
                                     encoding='utf-8',errors='replace',capture_output=True,timeout=900)
                if run.returncode:
                    raise ValueError((run.stdout+'\n'+run.stderr).strip()[-1400:])
                report = json.loads((Path(tmp)/'trial-review'/'report.json').read_text(encoding='utf-8'))
                if (report['style']!=key or report['pdf_checked']!=args.render or not out.is_file()
                        or [s['template_page'] for s in report['pages']] != [s['page'] for s in job['slides']]
                        or (args.full and not out.with_suffix('.docx').is_file())
                        or (args.render and (not out.with_suffix('.pdf').is_file()
                                            or not (Path(tmp)/'trial-review'/'compare.html').is_file()))):
                    raise ValueError('生成结果与原页或指定格式不符')
                if args.render:
                    proof = (Path(tmp)/'trial-review'/'compare.html').read_text(encoding='utf-8')
                    if proof.count('src="data:image/png;base64,')!=len(job['slides']):
                        raise ValueError('缺少逐页模板对照图')
                print(f"  {label} 通过 {len(report['pages'])} 页，原生图表 "
                      f"{sum(len(p['charts']) for p in report['pages'])} 张，提示 {len(report['findings'])} 项", flush=True)
                for item in report['findings']:
                    print('   ',item['pages'],item['message'])
        except (ValueError,OSError,subprocess.SubprocessError) as exc:
            failed.append(label)
            print(f'  {label} 未通过，{exc}',file=sys.stderr)
    if failed:
        raise ValueError('请检查'+'、'.join(failed))
    print('渲染和原页对照可用，文字、图注与遮挡需逐页确认。' if args.render else '结构检查完成。加 --render 可测试本机渲染。')


if __name__ == '__main__':
    try:
        main()
    except (ValueError,OSError,ImportError) as exc:
        sys.exit(f'安装检查未完成，{exc}')
