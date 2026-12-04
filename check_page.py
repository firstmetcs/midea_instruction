#!/usr/bin/env python3
"""校验 index.html：引用资源全部存在 + 内嵌 JS 语法正确"""
import os
import re
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(BASE, "小天鹅滚筒洗衣机TG12M86Z", "index.html")

EXPECTED_REFS = 18  # 17 个内容页 + 产品图.png


def main():
    if not os.path.exists(HTML):
        print("FAIL: index.html 不存在:", HTML)
        sys.exit(1)
    html = open(HTML, encoding="utf-8").read()

    refs = sorted(set(re.findall(r'"([^"]+\.(?:jpe?g|png|mp4))"', html)))
    if len(refs) < EXPECTED_REFS:
        print(f"FAIL: 引用数量异常: {len(refs)} < {EXPECTED_REFS}（数据块可能损坏）")
        sys.exit(1)
    missing = [r for r in refs
               if not os.path.exists(os.path.join(os.path.dirname(HTML), r))]
    for r in refs:
        print(("OK   " if r not in missing else "MISS "), r)
    if missing:
        print(f"\nFAIL: {len(missing)} 个资源缺失")
        sys.exit(1)
    print(f"\n资源检查通过: {len(refs)} 个引用全部存在")

    m = re.search(r"<script>(.*)</script>", html, re.S)
    if not m:
        print("FAIL: 未找到 <script> 块")
        sys.exit(1)
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False,
                                     encoding="utf-8") as f:
        f.write(m.group(1))
        tmp = f.name
    try:
        res = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
    except FileNotFoundError:
        print("FAIL: 未找到 node，无法做 JS 语法检查")
        sys.exit(1)
    finally:
        os.unlink(tmp)
    if res.returncode != 0:
        print("FAIL: JS 语法错误\n" + res.stderr)
        sys.exit(1)
    print("JS 语法检查通过")


if __name__ == "__main__":
    main()
