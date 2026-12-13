#!/usr/bin/env bash
# 安装与自检：bash install.sh
# 装 node / python 依赖，检查 LibreOffice 与 poppler，最后跑一遍版式与体检自检。
set -u
cd "$(dirname "$0")"
ok=1
say() { printf "%s\n" "$*"; }
need() { command -v "$1" >/dev/null 2>&1; }

PY_BIN="${PY:-}"
if [ -z "$PY_BIN" ]; then
  if need python3 && python3 -c "import sys" >/dev/null 2>&1; then
    PY_BIN=python3
  elif need python && python -c "import sys" >/dev/null 2>&1; then
    PY_BIN=python
  fi
fi

say "== 1/4 检查运行时 =="
if need node; then say "  ✓ node  $(node --version 2>&1 | head -1)"
else say "  ✗ node 未安装（必需）"; ok=0; fi
if [ -n "$PY_BIN" ]; then say "  ✓ $PY_BIN  $($PY_BIN --version 2>&1 | head -1)"
else say "  ✗ python3 / python 未安装（必需）"; ok=0; fi

SOFFICE=$(command -v soffice || command -v libreoffice || true)
if [ -z "$SOFFICE" ] && [ -x /Applications/LibreOffice.app/Contents/MacOS/soffice ]; then
  SOFFICE=/Applications/LibreOffice.app/Contents/MacOS/soffice
fi
if [ -n "$SOFFICE" ]; then say "  ✓ soffice ($SOFFICE)"
else say "  ! soffice 未安装 —— macOS/Linux 可装 LibreOffice；Windows 装 pywin32 可走 PowerPoint/WPS COM"; fi
for c in pdftoppm pdftotext; do
  if need "$c"; then say "  ✓ $c"
  else say "  ! $c 未安装 —— 裁原文图会自动退回 pymupdf；预览渲染可装 poppler 或在 Windows 走 COM"; fi
done
[ "$ok" = 1 ] || { say "缺少必需运行时，先装好再来。"; exit 1; }

say ""; say "== 2/4 Node 依赖（pptxgenjs, jszip）=="
have_node_deps() { NODE_PATH="${1:-}" node -e "require('pptxgenjs');require('jszip')" >/dev/null 2>&1; }
NP=""
if have_node_deps ""; then
  say "  ✓ 已可用"
elif need npm && npm install --no-audit --no-fund >/dev/null 2>&1 && have_node_deps ""; then
  say "  ✓ npm install 完成"
else
  say "  ! npm install 未成功，改为查找已有的全局模块…"
  for cand in "$(npm root -g 2>/dev/null)" /opt/npm-tools/node_modules /opt/node-tools/node_modules \
              /usr/lib/node_modules /usr/local/lib/node_modules "$HOME/.npm-global/lib/node_modules"; do
    [ -n "$cand" ] && [ -d "$cand" ] || continue
    if have_node_deps "$cand"; then NP="$cand"; break; fi
  done
  if [ -n "$NP" ]; then
    say "  ✓ 找到：$NP"
    say "    这台机器上没把依赖装进本目录，跑 build.js 时请带上："
    say "      export NODE_PATH=$NP"
  else
    say "  ✗ 找不到 pptxgenjs / jszip"
    say "    联网后执行：npm i pptxgenjs jszip"
    ok=0
  fi
fi

say ""; say "== 3/4 Python 依赖（python-pptx, Pillow, pymupdf）=="
if "$PY_BIN" -c "import pptx, PIL, pymupdf" >/dev/null 2>&1; then
  say "  ✓ 已可用"
else
  "$PY_BIN" -m pip install -q -r requirements.txt 2>/dev/null \
    || "$PY_BIN" -m pip install -q --break-system-packages -r requirements.txt 2>/dev/null
  "$PY_BIN" -c "import pptx, PIL" >/dev/null 2>&1 \
    && say "  ✓ 安装完成" \
    || { say "  ✗ 安装失败"; say "    手动：$PY_BIN -m pip install -r requirements.txt"; ok=0; }
fi

say ""; say "== 4/4 版式与体检自检 =="
[ "$ok" = 1 ] || { say "  跳过（依赖未就绪）"; exit 1; }
NODE_PATH="${NP:-${NODE_PATH:-}}" node examples/smoke_test.js || exit 1
"$PY_BIN" bluedeck/audit.py examples/smoke_out.pptx || exit 1
say ""
say "旧工程依赖已安装。已有源稿的用法见 references/legacy-js.md。"
[ -n "${NP:-}" ] && say "记得：export NODE_PATH=$NP"
exit 0
