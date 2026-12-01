#!/bin/bash
# 用法: bash render.sh deck.pptx  → 生成 deck.pdf 与 qa/ 下每页 PNG
set -e
f="$1"; d=$(dirname "$f"); b=$(basename "$f" .pptx)
soffice --headless --convert-to pdf --outdir "$d" "$f" >/dev/null 2>&1
mkdir -p "$d/qa"; rm -f "$d/qa/"*.png
pdftoppm -r 100 -png "$d/$b.pdf" "$d/qa/p"
ls "$d/qa" | wc -l
