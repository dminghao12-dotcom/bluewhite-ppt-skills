#!/bin/bash
# 用法: bash render.sh deck.pptx  → 生成 deck.pdf 与 qa/ 下每页 PNG
# 优先用 LibreOffice + poppler；缺失时在 Windows 退回 PowerPoint / WPS COM（render_wps.py）。
set -e
[ -n "$1" ] || { echo "用法: bash render.sh deck.pptx" >&2; exit 1; }
f="$1"; d=$(dirname "$f"); b=$(basename "$f" .pptx)
mkdir -p "$d/qa"; rm -f "$d/qa/"*.png
SOFFICE=$(command -v soffice || command -v libreoffice || true)
if [ -z "$SOFFICE" ] && [ -x /Applications/LibreOffice.app/Contents/MacOS/soffice ]; then
  SOFFICE=/Applications/LibreOffice.app/Contents/MacOS/soffice
fi
if [ -n "$SOFFICE" ] && command -v pdftoppm >/dev/null 2>&1; then
  "$SOFFICE" --headless --convert-to pdf --outdir "$d" "$f" >/dev/null 2>&1
  pdftoppm -r 100 -png "$d/$b.pdf" "$d/qa/p"
else
  echo "未找到 soffice/pdftoppm，改用 PowerPoint/WPS COM 渲染" >&2
  PY_BIN="${PY:-}"
  if [ -z "$PY_BIN" ]; then
    if command -v python3 >/dev/null 2>&1 && python3 -c "import sys" >/dev/null 2>&1; then
      PY_BIN=python3
    elif command -v python >/dev/null 2>&1; then
      PY_BIN=python
    else
      echo "未找到 python3 / python，无法运行 render_wps.py" >&2; exit 1
    fi
  fi
  "$PY_BIN" "$(dirname "$0")/render_wps.py" "$f" "$d" "$b" >/dev/null
fi
ls "$d/qa" | wc -l
