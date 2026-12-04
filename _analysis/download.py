#!/usr/bin/env python3
"""按章节目录结构下载全部说明书资源（图片/视频）"""
import json
import os
import re
import time
import urllib.request

BASE = "/Users/fancunshuo/TempSpace/delete/midea_instruction"
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15"


def sanitize(name):
    return re.sub(r'[/:*?"<>|]', "_", name).strip()


def download(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return "skip"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": "https://mcsp.midea.com/"})
    with urllib.request.urlopen(req, timeout=60) as resp, open(dest + ".part", "wb") as f:
        while True:
            chunk = resp.read(1 << 16)
            if not chunk:
                break
            f.write(chunk)
    os.replace(dest + ".part", dest)
    return "ok"


def main():
    tree = json.load(open("manual_tree.json"))
    product = tree["product"]
    root = os.path.join(BASE, f"{sanitize(product['title'] or product['productModel'])}")
    manifest = {"product": product, "items": []}

    total, failed = 0, []
    for si, section in enumerate(tree["sections"], 1):
        sec_dir = os.path.join(root, f"{si:02d}_{sanitize(section['name'])}")
        for ci, child in enumerate(section.get("children") or [], 1):
            child_dir = os.path.join(sec_dir, f"{ci:02d}_{sanitize(child['name'])}")
            os.makedirs(child_dir, exist_ok=True)
            for pi, page in enumerate(child.get("contents") or [], 1):
                url = page.get("imageUrl") or page.get("videoUrl")
                if not url:
                    continue
                ext = ".mp4" if page.get("videoUrl") else os.path.splitext(url)[1] or ".jpg"
                fname = sanitize(page.get("fileName") or f"{pi:02d}_未命名{ext}")
                if not os.path.splitext(fname)[1]:
                    fname += ext
                dest = os.path.join(child_dir, f"{pi:02d}_{fname}")
                total += 1
                try:
                    status = download(url, dest)
                    size = os.path.getsize(dest) if status != "skip" else os.path.getsize(dest)
                    print(f"[{status}] {os.path.relpath(dest, BASE)} ({size} bytes)")
                    manifest["items"].append({
                        "section": section["name"], "subsection": child["name"],
                        "file": os.path.relpath(dest, BASE), "url": url,
                        "type": "video" if page.get("videoUrl") else "image",
                    })
                except Exception as e:
                    failed.append((url, str(e)))
                    print(f"[FAIL] {url}: {e}")
                time.sleep(0.2)

    with open(os.path.join(root, "manifest.json"), "w") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    print(f"\nDONE: {total - len(failed)}/{total} downloaded, {len(failed)} failed")
    for url, err in failed:
        print("  FAILED:", url, err)


if __name__ == "__main__":
    main()
