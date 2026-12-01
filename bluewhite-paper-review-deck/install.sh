#!/usr/bin/env bash
# 安装与自检：bash install.sh
# 装 node / python 依赖，检查 LibreOffice 与 poppler，最后跑一遍版式自检。
set -u
cd "$(dirname "$0")"
ok=1
say() { printf "%s\n" "$*"; }
need() { command -v "$1" >/dev/null 2>&1; }

say "== 1/4 检查运行时 =="
for c in node python3; do
  if need "$c"; then say "  ✓ $c  $($c --version 2>&1 | head -1)"
  else say "  ✗ $c 未安装（必需）"; ok=0; fi
done
for c in soffice pdftoppm pdftotext; do
  if need "$c"; then say "  ✓ $c"
  else say "  ! $c 未安装 —— 预览自检/裁原文图会用到"
       say "    Debian/Ubuntu: sudo apt install libreoffice poppler-utils"
       say "    macOS: brew install --cask libreoffice && brew install poppler"; fi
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
  # 装不上（常见于离线/受限环境）：退而求其次，找机器上已有的全局模块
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

say ""; say "== 3/4 Python 依赖（python-pptx, Pillow）=="
if python3 -c "import pptx, PIL" >/dev/null 2>&1; then
  say "  ✓ 已可用"
else
  pip3 install -q -r requirements.txt 2>/dev/null \
    || pip3 install -q --break-system-packages -r requirements.txt 2>/dev/null
  python3 -c "import pptx, PIL" >/dev/null 2>&1 \
    && say "  ✓ 安装完成" \
    || { say "  ✗ 安装失败"; say "    手动：pip3 install python-pptx Pillow"; ok=0; }
fi

say ""; say "== 4/4 版式自检 =="
[ "$ok" = 1 ] || { say "  跳过（依赖未就绪）"; exit 1; }
NODE_PATH="${NP:-${NODE_PATH:-}}" node examples/smoke_test.js || exit 1
say ""
say "安装完成。把 SKILL.md 交给你的 agent，让它按里面的流程做 PPT。"
[ -n "${NP:-}" ] && say "记得：export NODE_PATH=$NP"
exit 0
