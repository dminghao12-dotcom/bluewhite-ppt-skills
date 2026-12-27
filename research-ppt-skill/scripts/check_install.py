"""Check the installed skill in place. No uploads or changes to user files."""
import argparse
import importlib
from importlib.metadata import version
import json
import os
from pathlib import Path
from reports import REPORTS, source as report_source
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


def custom_job(folder, key):
    """Exercise start → external CSV → editable chart on a fresh, unrelated topic."""
    from layout_search import materialize
    from contextlib import redirect_stdout
    from io import StringIO

    # P41 in each library accepts three panels but uses different object IDs.
    with redirect_stdout(StringIO()):
        path=folder.parent/'用途.json'
        path.write_text(json.dumps(dict(style=key,slides=[dict(role='分组数据',goal='三间教室，三组同口径数据',plots=['bar']*3)]),ensure_ascii=False),encoding='utf-8')
        plan=materialize(path,folder,'research')
        if plan['pages'][0]['chosen']['page']!=41:raise ValueError('三组同尺度对照未能按材料找到原模板')
        draft=json.loads((folder/'content.json').read_text(encoding='utf-8'))
    item = draft['slides'][0]
    title = '三间教室的照明用电量'
    draft['title'] = title
    source = '安装测试用假设数据。单位为千瓦时，连续记录三天。'
    (folder/'media'/'照明.csv').write_text(
        '日期,甲教室,乙教室,丙教室\n周一,14,11,9\n周二,12,10,8\n周三,10,9,8\n',
        encoding='utf-8')
    finding = '从周一到周三，甲教室用电量减少 4 千瓦时，三间教室中降幅最大。'
    if key == 'scholar':
        fields = {7:'1.1', 8:title,
                  101:{'runs':['同一时段记录三间教室的用电量，按','相同刻度','比较三天的变化。']},
                  102:'甲教室', 103:{'runs':['从 14 降到 10 千瓦时，减少了 ','4',' 千瓦时。']},
                  104:'乙教室', 105:{'runs':['每天少用 ','1',' 千瓦时。']},
                  106:'丙教室', 107:{'runs':['后两天用电量均为 ','8',' 千瓦时。']},
                  108:finding}
        ids = (201,202,203)
    else:
        fields = {90:'1.1', 92:title, 25:'甲教室从 14 降到 10 千瓦时。',
                  24:'乙教室每天少用 1 千瓦时。', 26:'丙教室后两天均为 8 千瓦时。',
                  29:'甲教室',32:'乙教室',35:'丙教室',5:finding}
        ids = (27,30,33)
    if set(map(str,fields)) != set(item['text']) or set(map(str,ids)) != set(item['plots']):
        raise ValueError('新稿字段与三图原页不一致，请核对安装版本。')
    item['text'] = {str(k):v for k,v in fields.items()}
    item['notes'] = '讲解\n先对照三间教室周一和周三的读数。' + finding + '\n\n资料与口径\n' + source
    for sid,name in zip(ids,('甲教室','乙教室','丙教室')):
        item['plots'][str(sid)] = dict(kind='bar',file='media/照明.csv',x_column='日期',
            columns=[name],x_title='日期',y_title='用电量 (kWh)',source=source,y_bounds=[0,18])
    target = folder/'content.json'
    target.write_text(json.dumps(draft,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return target


def main():
    cli = argparse.ArgumentParser(description='核对安装环境，试跑结束后自动清理本次临时目录。')
    cli.add_argument('--style',help='仅检查指定风格。省略时检查两套主风格。')
    cli.add_argument('--render',action='store_true',help='同时测试本机导出 PDF 与原页对照')
    cli.add_argument('--full',action='store_true',help='复现整稿，检查 Word 讲稿，再从空白清单和新 CSV 制稿')
    args = cli.parse_args()
    print('Python',sys.version.split()[0],sys.executable,flush=True)
    dependencies()
    from style_library import DEFAULT, STYLES, PRIMARY, style_id, template_path, load_job
    selected = [style_id(args.style)] if args.style else list(PRIMARY)
    failed = []
    from case_reports import CASES,check_case,prepare_case
    tasks=[]
    case_names={}
    for kind,(family,title,count,charts) in CASES.items():
        if family not in selected:continue
        check_case(kind)
        print(f'  {title}　已重新匹配 {count} 页及 {charts} 张图表的位置',flush=True)
        if args.full:
            case_names[title]=kind
            tasks.append((family,ROOT/'assets/cases'/kind/'content.json',title))
    for key in selected:
        if args.full:
            tasks.extend((key, report_source(k,key), STYLES[key]['name']+' '+label)
                         for k,label in REPORTS.items())
            tasks.append((key,None,STYLES[key]['name']+' 新材料'))
        else:
            tasks.append((key,ROOT/'assets'/('dual-'+key+'.json'),STYLES[key]['name']))
    for key,source,label in tasks:
        try:
            template_path(style=key)
            with tempfile.TemporaryDirectory(prefix='PPT test ') as tmp:
                fresh = source is None
                if label in case_names:
                    source = prepare_case(case_names[label],Path(tmp)/'样稿项目')
                if fresh:
                    source = custom_job(Path(tmp)/'新材料',key)
                job = load_job(source)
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
                charts = sum(len(p['charts']) for p in report['pages'])
                if label in case_names:
                    expected=CASES[case_names[label]][3]
                    if (charts!=expected or not all(p.get('layout_match') for p in report['pages'])
                            or any(not c['embedded'] for p in report['pages'] for c in p['charts'])):
                        raise ValueError('新样稿的模板复核或可编辑数据表不完整')
                if fresh:
                    if charts != 3 or any(not c['embedded'] for p in report['pages'] for c in p['charts']):
                        raise ValueError('新数据未生成三张内嵌工作簿的图表。')
                    print(f"  {label}验证完成，已从独立 CSV 生成三幅可编辑图表和讲稿。",flush=True)
                else:
                    print(f"  {label} 通过 {len(report['pages'])} 页，原生图表 "
                          f"{charts} 张，提示 {len(report['findings'])} 项",flush=True)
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
