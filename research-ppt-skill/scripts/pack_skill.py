"""按固定清单打包科研技能。--public 不读取原件，默认的本地包仅供模板持有者使用。"""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from blueprint import FILENAME, template_path

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'research-ppt-skill/'
FILES = [
    'SKILL.md', 'README.md', 'INSTALL.md', 'LICENSE', 'requirements.txt', 'agents/openai.yaml',
    'assets/blueprint-pages.json', 'assets/blueprint-gallery.html', 'assets/forest-study.json',
    'assets/reading-practice.json', 'assets/shading-defense.json', 'assets/fonts/fonts.conf',
    'references/blueprint-pages.md', 'references/blueprint-input.md',
    *[f'assets/images/{name}.jpg' for name in ('sunlit', 'shaded', 'louvers')],
    *[f'scripts/{name}.py' for name in ('blueprint', 'blueprint_check', 'blueprint_gallery',
       'template_package', 'template_slots', 'render', 'notes_docx', 'paperfig', 'verify_delivery')],
    # 提供无需模板即可运行的七页旧版示例和它直接依赖的文件。
    'assets/starter-minimal.json', 'assets/images/forecast.png', 'assets/images/dispatch.png',
    *[f'scripts/{name}.py' for name in ('prep_figs', 'dense_deck', 'info_style', 'styled_deck',
       'layouts', 'theme', 'omml', 'textfit', 'lint', 'insert_image')],
]


def pack(out, template=None, *, public=False):
    if public and template is not None:
        raise ValueError('公开包不能指定原模板。')
    if out.exists():
        raise ValueError('同名文件已存在，请指定新文件名。')
    source = None if public else template_path(template)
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
        if source is not None:
            archive.write(source, PREFIX + 'assets/' + FILENAME, compress_type=ZIP_STORED)
    with ZipFile(out) as archive:
        if archive.testzip():
            raise ValueError('压缩包校验失败')
    label = '公开包，无原模板' if public else '本地包，含原模板，请勿公开'
    print(f'{label} → {out}')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('-o', '--out', type=Path, required=True)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--public', action='store_true', help='只打包公开代码、说明和样例，不读取原件')
    mode.add_argument('--template', type=Path, help='将指定的原件加入本地包')
    args = cli.parse_args()
    pack(args.out, args.template, public=args.public)
