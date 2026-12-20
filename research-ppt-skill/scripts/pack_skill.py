"""打包独立科研技能。公开版只接受核准的仓库版式文件与配套样稿。"""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from blueprint import FILENAME, template_path
from style_library import STYLES, DEFAULT, GALLERY, EDITION_DIGESTS, load_job, job_style
from hashlib import sha256

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'research-ppt-skill/'
PUBLIC_GALLERY_SHA256 = '94c8eb3e753adafd920395d4310e097b90a97a9412b731b9731ebc8015d4dff3'
FILES = [
    'SKILL.md', 'README.md', 'INSTALL.md', 'LICENSE', '73页版式选择器.html', 'requirements.txt', 'agents/openai.yaml',
    'assets/style-pages.json', 'assets/style-gallery.html', 'scripts/style_library.py', 'scripts/check_install.py',
    'assets/blueprint-pages.json', 'assets/blueprint-gallery.html', 'assets/forest-study.json',
    'assets/reading-practice.json', 'assets/shading-defense.json', 'assets/fonts/fonts.conf',
    'references/sample-sources.md', 'references/style-guide.md', 'references/blueprint-pages.md', 'references/blueprint-input.md', 'references/research-plots.md',
    'assets/room-curve.json', 'assets/room-trace.csv',
    *[f'assets/room-{key}.json' for key in ('project','scholar','journal')],
    *[f'assets/images/{name}.jpg' for name in ('sunlit', 'shaded', 'louvers')],
    *[f'scripts/{name}.py' for name in ('blueprint', 'blueprint_check', 'blueprint_gallery',
       'template_package', 'template_slots', 'render', 'notes_docx', 'paperfig', 'verify_delivery',
       'plot_data','native_plots', 'review_deck', 'finish')],
    # 提供无需模板即可运行的七页旧版示例和它直接依赖的文件。
    'assets/starter-minimal.json', 'assets/images/forecast.png', 'assets/images/dispatch.png',
    *[f'scripts/{name}.py' for name in ('prep_figs', 'dense_deck', 'info_style', 'styled_deck',
       'layouts', 'theme', 'omml', 'textfit', 'lint', 'insert_image')],
]


def _samples():
    """Only the selected teaching manifests and their local dependencies enter the bundle."""
    files = {}
    for key in STYLES:
        folder = ROOT/'assets'/'showcase'/key
        source = folder/'content.json'
        job = load_job(source)
        if job_style(job)!=key or len(job['slides'])<10:
            raise ValueError(f'{key} 整稿示例不完整或风格不匹配')
        paths = {source}
        for slide in job['slides']:
            for field in ('images','plots'):
                for spec in slide.get(field,{}).values():
                    path = spec if isinstance(spec,str) else spec.get('file')
                    if not path:
                        continue
                    rel = Path(path)
                    if rel.is_absolute() or '..' in rel.parts or rel.parts[0] not in ('data','media'):
                        raise ValueError(f'{key} 示例仅接受 media 或 data 下的相对路径')
                    paths.add(folder/rel)
        # The two simulations also ship their reproducible source and reference tables.
        supplement = {
            'academic':['model.py','data/第三天方案比较.csv'],
            'project':['model.py','图片来源.md','data/仅光伏.csv','data/定额充电.csv',
                       'data/限额充电.csv','data/方案汇总.csv']
        }
        for name in supplement.get(key,[]):
            path = folder/name
            if path.resolve()!=path or not path.is_file():
                raise ValueError(f'样稿附属文件缺失，{key}/{name}')
            files[path.relative_to(ROOT).as_posix()] = path
        for path in sorted(paths):
            if (not path.is_file() or path.resolve()!=path or path.suffix.lower() not in
                    {'.json','.jpg','.jpeg','.png','.csv','.xlsx'}):
                raise ValueError(f'样稿引用的本地文件缺失或不支持，{path.name}')
            files[path.relative_to(ROOT).as_posix()] = path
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
    if public or styles:
        for key,expected in EDITION_DIGESTS.items():
            rel = 'assets/editions/'+key+'.pptx'
            path = ROOT/rel
            if not path.is_file() or path.resolve()!=path or sha256(path.read_bytes()).hexdigest()!=expected:
                raise ValueError(f'发布版式缺失或指纹不匹配，{rel}')
            extra[rel] = path
        gallery = ROOT/GALLERY
        if not gallery.is_file() or gallery.resolve()!=gallery:
            raise ValueError('缺少离线选择器，请先核对完整源码')
        if public and sha256(gallery.read_bytes()).hexdigest() != PUBLIC_GALLERY_SHA256:
            raise ValueError('选择器与发布版不符，请确认预览不含个人资料')
        extra[GALLERY] = gallery
    if public or showcase:
        extra.update(_samples())
    for name in FILES:
        path = ROOT / name
        if not path.is_file() or path.resolve() != path:
            raise ValueError(f'缺少文件或路径指向其他位置：{name}')
    out.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(out, 'x', compression=ZIP_DEFLATED) as archive:
        for name in FILES:
            if name == 'README.md':
                text = (ROOT / name).read_text(encoding='utf-8').split('## 旧工程')[0]
                archive.writestr(PREFIX + name, text.rstrip() + '\n')
            else:
                archive.write(ROOT / name, PREFIX + name)
        archive.write(source, PREFIX + 'assets/' + FILENAME, compress_type=ZIP_STORED)
        for name,path in extra.items():
            archive.write(path, PREFIX + name, compress_type=ZIP_STORED if name.endswith('.pptx') else ZIP_DEFLATED)
    with ZipFile(out) as archive:
        if archive.testzip():
            raise ValueError('压缩包校验失败')
    label = '四风格公开包，含 169 页版式和样稿' if public else '本地包，含 73 页原模板'
    if styles:
        label = '四风格包，含发布版式及离线预览'
    print(f'{label} → {out}')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('-o', '--out', type=Path, required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--styles', action='store_true', help='打包四套发布版式与选择器')
    mode.add_argument('--public', action='store_true', help='四套已校验的版式文件、选择器与完整样稿')
    mode.add_argument('--template', type=Path, help='将指定的原件加入本地包')
    cli.add_argument('--showcase', action='store_true', help='在本地四风格包中加入四套可复建样稿')
    args = cli.parse_args()
    pack(args.out, args.template, public=args.public, styles=args.styles, showcase=args.showcase)
