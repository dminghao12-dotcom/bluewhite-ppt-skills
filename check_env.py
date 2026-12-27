#!/usr/bin/env python3
"""蓝白 PPT 技能包 · 统一环境体检脚本（跨平台，零外部依赖）。

运行方式：
    python check_env.py

检查 Python / Node 依赖、预览渲染引擎（LibreOffice / poppler / Windows PowerPoint·WPS COM）
与常用中文字体，并检查科研模板和原版工作汇报的生成条件。
"""
import argparse
import importlib.util
import hashlib
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def has_py(mod):
    return importlib.util.find_spec(mod) is not None


def find_soffice():
    found = shutil.which("soffice") or shutil.which("libreoffice")
    if found:
        return found
    for cand in (
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ):
        if os.path.exists(cand):
            return cand
    return None


def check_node_packages():
    node = shutil.which("node")
    if not node:
        return None, False, None
    try:
        ver = subprocess.check_output([node, "--version"], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        ver = "unknown"

    cands = [
        "",
        str(ROOT / "legacy" / "bluewhite-paper-review-deck" / "node_modules"),
        os.environ.get("NODE_PATH", ""),
    ]
    npm = shutil.which("npm")
    if npm:
        try:
            g = subprocess.check_output([npm, "root", "-g"], text=True, stderr=subprocess.DEVNULL).strip()
            if g:
                cands.append(g)
        except Exception:
            pass
    for c in cands:
        env = dict(os.environ)
        if c:
            env["NODE_PATH"] = c
        r = subprocess.run(
            [node, "-e", "require('pptxgenjs');require('jszip')"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if r.returncode == 0:
            return ver, True, c or "(default)"
    return ver, False, None


def check_win_com():
    if sys.platform != "win32" or not has_py("win32com"):
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, "PowerPoint.Application"):
            return True
    except Exception:
        return True  # pywin32 installed; let runtime verify COM


def check_fonts():
    sys_name = platform.system()
    if sys_name == "Windows":
        font_dirs = [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"]
    elif sys_name == "Darwin":
        font_dirs = [Path("/System/Library/Fonts"), Path("/Library/Fonts"), Path.home() / "Library/Fonts"]
    else:
        font_dirs = [Path("/usr/share/fonts"), Path("/usr/local/share/fonts"), Path.home() / ".local/share/fonts"]

    names = []
    for d in font_dirs:
        if d.exists():
            for p in d.rglob("*"):
                if p.suffix.lower() in (".ttf", ".ttc", ".otf"):
                    names.append(p.name.lower())
    joined = "\n".join(names)
    has_yahei = ("msyh" in joined) or ("yahei" in joined)
    has_cjk_fallback = any(k in joined for k in ("notosanscjk", "sourcehan", "pingfang", "hiragino", "simhei", "wqy"))
    return has_yahei, has_cjk_fallback


def check_template():
    override = os.environ.get("PPT_BLUE_TEMPLATE") or os.environ.get("BLUEWHITE_TEMPLATE")
    name = "学术风ppt模板-蓝色.pptx"
    options = [Path(override).expanduser()] if override else [ROOT / "research-ppt-skill" / "assets" / name, Path.cwd()/name]
    template = next((f for f in options if f.is_file()), None)
    if template is None:
        return False, "请检查模板路径设置或从完整科研包恢复 research-ppt-skill/assets/学术风ppt模板-蓝色.pptx"
    digest = hashlib.sha256()
    with template.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != "4261388ae1e11631e37dbc4d814b20ecfac7cfe39cbadcf58d79ce111c415837":
        return False, "原件指纹不匹配，请检查模板路径设置或从完整科研包恢复 73 页原件"
    return True, "学术蓝 73 页模板原件匹配"


def check_research_libraries():
    # Use the same fingerprint checks as the builder after dependencies are ready.
    scripts = ROOT / "research-ppt-skill" / "scripts"
    sys.path.insert(0, str(scripts))
    try:
        from style_library import PRIMARY, STYLES, featured, template_path, open_deck
        ready = True
        keys = list(PRIMARY)
        for key in keys:
            info = STYLES[key]
            try:
                deck = open_deck(template_path(style=key),key)
                deck.add_slide(max(featured(key)))
                del deck
                label = "推荐"
                print(f"   ✓ {info['name']} {label} {len(featured(key))} 种版式")
            except (ValueError, OSError) as err:
                ready = False
                print(f"   ! {info['name']} {err}")
        return ready
    except (ImportError, ValueError, OSError) as err:
        print(f"   ! 请检查科研包是否完整，{err}")
        return False
    finally:
        sys.path.pop(0)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--legacy', action='store_true', help='同时检查独立 JS 工程的依赖')
    args = cli.parse_args()
    print(f"=== 蓝白 PPT 技能包 · 环境体检（{platform.system()} {platform.machine()} / Python {sys.version.split()[0]}）===\n")

    py_pkgs = {
        "lxml": has_py("lxml"),
        "python-pptx": has_py("pptx"),
        "Pillow": has_py("PIL"),
        "python-docx": has_py("docx"),
        "pymupdf": has_py("pymupdf") or has_py("fitz"),
        "openpyxl": has_py("openpyxl"),
    }
    if sys.platform == "win32":
        py_pkgs["pywin32"] = has_py("win32com")

    print("1. Python 依赖")
    for name, ok in py_pkgs.items():
        mark = "✓" if ok else "✗"
        opt = "（校验图表工作簿）" if name == "openpyxl" else ("（Windows COM 渲染兜底）" if name == "pywin32" else "")
        print(f"   {mark} {name:14s} {opt}")

    soffice = find_soffice()
    pdftoppm = shutil.which("pdftoppm")
    win_com = check_win_com()
    can_render_lo = bool(soffice and (pdftoppm or py_pkgs["pymupdf"]))
    can_render_any = can_render_lo or win_com

    print("\n2. 预览渲染引擎（逐页看图自检决定最终排版质量）")
    print(f"   {'✓' if soffice else '✗'} LibreOffice    {soffice or '未找到'}")
    print(f"   {'✓' if pdftoppm else '!'} poppler        {pdftoppm or '未找到（有 pymupdf 时多数脚本可自动兜底）'}")
    if sys.platform == "win32":
        print(f"   {'✓' if win_com else '!'} PowerPoint/WPS COM {'可用' if win_com else '未就绪（安装 pywin32 后可用）'}")

    has_yahei, has_cjk = check_fonts()
    print("\n3. 中文字体")
    if has_yahei:
        print("   ✓ Microsoft YaHei（微软雅黑）已安装")
    elif has_cjk:
        print("   ! 未检测到微软雅黑，将由系统黑体替代渲染（预览断行可能略有差异，终稿请在 PowerPoint 复核）")
    else:
        print("   ✗ 未检测到常用中文字体，LibreOffice 预览中文可能乱码或折行异常")

    print("\n4. 科研与工作汇报就绪情况")
    template_ok, msg = check_template()
    print(f"   {'✓' if template_ok else '!'} {msg}")
    research = all(py_pkgs[k] for k in ("python-pptx", "Pillow", "lxml", "python-docx", "pymupdf", "openpyxl"))
    if research:
        template_ok = check_research_libraries() and template_ok
    else:
        print("   ! 请运行 python -m pip install -r research-ppt-skill/requirements.txt")
    print("   科研 PPT", "✓ 就绪" if research and template_ok else "请补齐上述条件")
    print("   原版工作汇报", "✓ 可生成" if py_pkgs["lxml"] else "请安装 lxml")
    print("   预览", "✓ 已找到渲染器" if can_render_any else "请安装 LibreOffice 或 Windows Office 和 pywin32")
    if args.legacy:
        version, ok, _ = check_node_packages()
        print("   旧版 JS 工程", f"✓ Node.js {version}" if ok else "请在 legacy/bluewhite-paper-review-deck 中运行 npm install")


if __name__ == "__main__":
    main()
