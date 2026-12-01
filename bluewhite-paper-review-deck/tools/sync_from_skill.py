"""SKILL.md 是唯一真源：改完 SKILL.md 里的代码块后，用本脚本把 bluedeck/ 重新生成一遍，
避免「文档里一套、文件里另一套」。
用法: python3 tools/sync_from_skill.py [SKILL.md]   （默认读包根目录的 SKILL.md）
"""
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else root / "SKILL.md"
md = src.read_text(encoding="utf-8")
pat = re.compile(r'###\s+`(bluedeck/[^`]+)`\s*\n+```[a-z]*\n(.*?)\n```', re.S)
n = 0
for rel, code in pat.findall(md):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(code + "\n", encoding="utf-8")
    print(f"  写出 {rel} ({len(code)} B)"); n += 1
m = re.search(r'###\s+最小示例\s+`build\.js`\s*\n+```js\n(.*?)\n```', md, re.S)
if m:
    (root / "examples" / "build.example.js").write_text(m.group(1) + "\n", encoding="utf-8")
    print("  写出 examples/build.example.js")
print(f"完成：{n} 个库文件已与 SKILL.md 同步")
