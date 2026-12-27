"""打包独立科研技能。公开版只接受核准的仓库版式文件与配套样稿。"""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from blueprint import FILENAME, template_path
from style_library import STYLES, EDITION_DIGESTS, load_job, job_style
from hashlib import sha256
from scholar_pages import MATERIAL as SHARED_MATERIAL
from reports import REPORTS

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'research-ppt-skill/'
MATERIAL = SHARED_MATERIAL + ['academic/data/三方案降幅.csv','academic/data/独立开窗试算.csv']
REPORT_FILES = {f'reports/{prefix}{key}':style
                for style,prefix in (('scholar',''),('academic','academic/')) for key in REPORTS}
CASE_MEDIA = {
    'paper': (
        'Fig1.jpg',
        'Fig2.jpg',
        'Fig3.jpg',
        'Fig4.jpg',
        'Fig5A.png',
        'Fig5B.png',
        'Fig6A.png',
        'Fig6D.png',
        'S1_17号样地拟合曲线.csv',
        'S1_37处温差与距离.csv',
        '补充表1_样地强度与距离.csv',
    ),
    'defense': (
        'B0005.csv',
        'B0018_intervals.csv',
        'McKinney-2026-Fig6.png',
        'Qin-2016-Fig5.png',
        'Xu-2019-Fig1.png',
        'Xu-2019-Fig2.png',
        'all_discharges.csv',
        'battery.png',
        'sharp-lab.jpg',
        'synchronous_events.csv',
    ),
    'talent': (
        '模拟读图评分.csv',
        '模拟跨校复核.csv',
    ),
}
FILES = [
    'scripts/case_reports.py', 'references/case-studies.md',
    *[f'assets/cases/{key}/{file}' for key in CASE_MEDIA
      for file in ('brief.json','content.json','preview.jpg')],
    *[f'assets/cases/{key}/media/{file}' for key,files in CASE_MEDIA.items() for file in files],
    'SKILL.md', 'README.md', 'INSTALL.md', 'LICENSE', 'requirements.txt', 'agents/openai.yaml',
    'scripts/layout_search.py', 'scripts/component_pages.py', 'scripts/academic_fit.py', 'scripts/scholar_native.py', 'scripts/scholar_pages.py',
    'scripts/extended_layouts.py', 'references/extended-pages.md',
    'assets/dual-scholar.json', 'assets/dual-academic.json', 'scripts/reports.py',
    *[f'assets/{name}.{ext}' for name in REPORT_FILES for ext in ('json','jpg')],
    'assets/reports/media/long.png','assets/reports/components.json','references/layout-search.md',
    *[f'assets/reports/media/talent-{name}.jpg' for name in (
        '03-10','03-3','04-111','04-120','04-70','06-91','07-25','07-26','07-32',
        '09-76','09-5122','09-5124','09-5126','10-6146','10-6148','10-6150',
        '11-12','13-44','13-45','13-46','16-76','16-82')],
    'references/report-types.md',
    'assets/style-pages.json', 'scripts/style_library.py', 'scripts/check_install.py',
    'assets/blueprint-pages.json', 'assets/forest-study.json',
    'assets/reading-practice.json', 'assets/shading-defense.json', 'assets/fonts/fonts.conf',
    'references/sample-sources.md', 'references/style-guide.md', 'references/blueprint-pages.md', 'references/blueprint-input.md', 'references/research-plots.md',
    'assets/room-curve.json', 'assets/room-trace.csv',
    'assets/room-scholar.json',
    *[f'assets/images/{name}.jpg' for name in ('sunlit', 'shaded', 'louvers')],
    *[f'scripts/{name}.py' for name in ('blueprint', 'blueprint_check',
       'template_package', 'template_slots', 'render', 'notes_docx', 'paperfig', 'verify_delivery',
       'plot_data','native_plots', 'review_deck', 'finish')],
]


def _samples():
    files = {}
    samples = {'dual-scholar':'scholar', 'dual-academic':'academic', **REPORT_FILES}
    for name,style in samples.items():
        item = ROOT/'assets'/(name+'.json')
        job = load_job(item)
        if job_style(job) != style:
            raise ValueError('样稿风格与清单不符')
        for slide in job['slides']:
            for field in ('images','plots'):
                for spec in slide.get(field,{}).values():
                    raw=spec if isinstance(spec,str) else spec.get('file')
                    if raw:
                        rel='assets/'+raw[2:]
                        if not raw.startswith('@/') or (rel not in FILES and rel not in {'assets/showcase/'+r for r in MATERIAL}):
                            raise ValueError(f'样稿只能使用包内素材，{raw}')
    for name in ('model.py','data/第三天方案比较.csv'):
        rel='assets/showcase/academic/'+name
        path=ROOT/rel
        if not path.is_file() or path.resolve()!=path:
            raise ValueError(f'样稿来源缺失，{name}')
        files[rel]=path
    return files


def pack(out, template=None, *, public=False, styles=False, showcase=False):
    if public and styles:
        raise ValueError('请直接使用 --public，不能混入自定义模板')
    if showcase and not styles:
        raise ValueError('公开包自带样稿，其他包请用 --styles --showcase')

    extra = {}
    if public and template is not None:
        raise ValueError('公开包仅使用仓库内的已校验版式文件。')
    if out.exists():
        raise ValueError('同名文件已存在，请指定新文件名。')
    # 公开包不从外部环境变量或当前工作目录取文件。
    bundled = ROOT / 'assets' / FILENAME
    if public and bundled.resolve() != bundled:
        raise ValueError('公开包的原模板不能是符号链接。')
    source = template_path(bundled if public else template)
    for key,expected in EDITION_DIGESTS.items():
        rel = 'assets/editions/'+key+'.pptx'
        path = ROOT/rel
        if not path.is_file() or path.resolve()!=path or sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError(f'发布版式缺失或指纹不匹配，{rel}')
        extra[rel] = path
    if public or showcase:
        extra.update(_samples())
    for name in MATERIAL:
        rel='assets/showcase/'+name
        path=ROOT/rel
        if not path.is_file() or path.resolve()!=path:
            raise ValueError(f'缺少样稿例图或原始数据：{rel}')
        extra[rel]=path
    for name in FILES:
        path = ROOT / name
        if not path.is_file() or path.resolve() != path:
            raise ValueError(f'缺少文件或路径指向其他位置：{name}')
    out.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(out, 'x', compression=ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.write(ROOT / name, PREFIX + name)
        archive.write(source, PREFIX + 'assets/' + FILENAME, compress_type=ZIP_STORED)
        for name,path in extra.items():
            archive.write(path, PREFIX + name, compress_type=ZIP_STORED if name.endswith('.pptx') else ZIP_DEFLATED)
    with ZipFile(out) as archive:
        if archive.testzip():
            raise ValueError('压缩包校验失败')
    label = '科研双风格完整包' if public or showcase else '科研双风格包'
    print(f'{label} → {out}')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('-o', '--out', type=Path, required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--styles', action='store_true', help='打包学者红和学术蓝')
    mode.add_argument('--public', action='store_true', help='学者红、学术蓝和示例数据')
    mode.add_argument('--template', type=Path, help='将指定的原件加入本地包')
    cli.add_argument('--showcase', action='store_true', help='在本地包中加入模拟代码和附表')
    args = cli.parse_args()
    pack(args.out, args.template, public=args.public, styles=args.styles, showcase=args.showcase)
