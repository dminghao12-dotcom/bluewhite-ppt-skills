#!/bin/bash
# 用法: bash render.sh deck.pptx  → 生成 deck.pdf 与 qa/ 下每页 PNG
# 优先用 LibreOffice + poppler；都没有时退回本机 PowerPoint / WPS 的 COM 导出（render_wps.py）。
set -e
f="$1"; d=$(dirname "$f"); b=$(basename "$f" .pptx)
mkdir -p "$d/qa"; rm -f "$d/qa/"*.png
if command -v soffice >/dev/null 2>&1 && command -v pdftoppm >/dev/null 2>&1; then
  soffice --headless --convert-to pdf --outdir "$d" "$f" >/dev/null 2>&1
  pdftoppm -r 100 -png "$d/$b.pdf" "$d/qa/p"
else
  echo "未找到 soffice/pdftoppm，改用 PowerPoint/WPS COM 渲染" >&2
  "${PY:-python3}" "$(dirname "$0")/render_wps.py" "$f" "$d" "$b"
fi
ls "$d/qa" | wc -l
