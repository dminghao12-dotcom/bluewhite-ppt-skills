#!/usr/bin/env python3
"""蓝白 PPT 技能包 · 统一环境体检脚本（跨平台，零外部依赖）。

运行方式：
    python check_env.py

检查 Python / Node 依赖、预览渲染引擎（LibreOffice / poppler / Windows PowerPoint·WPS COM）
与常用中文字体，并给出 4 套技能的可用状态与缺失项安装命令。
"""
import importlib.util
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
        str(ROOT / "bluewhite-paper-review-deck" / "node_modules"),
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


def main():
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
        opt = "（可选，同步图表数据）" if name == "openpyxl" else ("（Windows COM 渲染兜底）" if name == "pywin32" else "")
        print(f"   {mark} {name:14s} {opt}")

    node_ver, node_deps_ok, node_loc = check_node_packages()
    print("\n2. Node.js 依赖（文献精读专用）")
    if node_ver:
        print(f"   ✓ node           {node_ver}")
        print(f"   {'✓' if node_deps_ok else '✗'} pptxgenjs+jszip {node_loc if node_deps_ok else '未找到'}")
    else:
        print("   ✗ node           未安装")

    soffice = find_soffice()
    pdftoppm = shutil.which("pdftoppm")
    win_com = check_win_com()
    can_render_lo = bool(soffice and (pdftoppm or py_pkgs["pymupdf"]))
    can_render_paper = bool((soffice and pdftoppm) or win_com)
    can_render_any = can_render_lo or win_com

    print("\n3. 预览渲染引擎（逐页看图自检决定最终排版质量）")
    print(f"   {'✓' if soffice else '✗'} LibreOffice    {soffice or '未找到'}")
    print(f"   {'✓' if pdftoppm else '!'} poppler        {pdftoppm or '未找到（有 pymupdf 时多数脚本可自动兜底）'}")
    if sys.platform == "win32":
        print(f"   {'✓' if win_com else '!'} PowerPoint/WPS COM {'可用' if win_com else '未就绪（安装 pywin32 后可用）'}")

    has_yahei, has_cjk = check_fonts()
    print("\n4. 中文字体")
    if has_yahei:
        print("   ✓ Microsoft YaHei（微软雅黑）已安装，预览与 PowerPoint 断行一致")
    elif has_cjk:
        print("   ! 未检测到微软雅黑，将由系统黑体替代渲染（预览断行可能略有差异，终稿请在 PowerPoint 复核）")
    else:
        print("   ✗ 未检测到常用中文字体，LibreOffice 预览中文可能乱码或折行异常")

    print("\n5. 四套技能就绪总览")
    matrix = [
        ("blue-report-ppt（工作汇报）", py_pkgs["lxml"], can_render_any, "pip install lxml openpyxl"),
        ("bluewhite-paper-review-deck（文献精读）", bool(node_ver and node_deps_ok and py_pkgs["python-pptx"] and py_pkgs["Pillow"]),
         can_render_paper, "cd bluewhite-paper-review-deck && npm install && pip install -r requirements.txt"),
        ("research-ppt-skill（综合学术汇报）", all(py_pkgs[k] for k in ("python-pptx", "Pillow", "lxml", "python-docx", "pymupdf")),
         can_render_any, "pip install python-pptx python-docx lxml Pillow pymupdf"),
        ("dachuang-ppt（大创 / 项目答辩）", all(py_pkgs[k] for k in ("python-pptx", "Pillow", "lxml", "python-docx", "pymupdf")),
         can_render_any, "pip install python-pptx python-docx lxml Pillow pymupdf"),
    ]
    missing_hints = []
    for label, gen_ok, ren_ok, hint in matrix:
        g = "✓ 可生成" if gen_ok else "✗ 缺生成依赖"
        r = "✓ 可渲染看图" if ren_ok else "! 缺渲染（建议补齐）"
        print(f"   - {label:38s} | {g:10s} | {r}")
        if not gen_ok:
            missing_hints.append(hint)

    if missing_hints or not can_render_any:
        print("\n建议补装：")
        for h in dict.fromkeys(missing_hints):
            print(f"   {h}")
        if not can_render_any:
            if sys.platform == "win32":
                print("   Windows 无 LibreOffice：python -m pip install pywin32（调用本机 PowerPoint / WPS）")
            elif platform.system() == "Darwin":
                print("   macOS：brew install --cask libreoffice && brew install poppler")
            else:
                print("   Linux：sudo apt install libreoffice poppler-utils")
    else:
        print("\n✓ 全部四套技能均已具备「生成 + 渲染看图」完整能力！")


if __name__ == "__main__":
    main()
