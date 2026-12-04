#!/usr/bin/env python3
"""递归抓取美的美书电子说明书全部章节结构和内容清单"""
import json
import time
import urllib.request

API = "https://apiprod.midea.com/MPLM/electronicmanual-server/msInstruction/clickInstructions?apikey=c14c175777f942789aa0df2ff55496f7"
HEADERS = {
    "Content-Type": "application/json",
    "__TokenAuthorization_UserName_": "admin",
    "__TokenAuthorization_Function_": "refreshClassificationLevelAndSort",
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15",
}


def fetch_section(instruction_id):
    body = json.dumps({
        "restParams": {"instructionsId": instruction_id},
        "headParams": {"userKey": "TEST_"},
    }).encode()
    req = urllib.request.Request(API, data=body, headers=HEADERS, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode())
    if payload.get("code") != "000000":
        raise RuntimeError(f"API error {payload.get('code')}: {payload.get('msg')} for id={instruction_id}")
    return payload.get("data") or {}


def clean_node(node):
    """保留关键字段，contents 过滤出有 imageUrl/videoUrl 的条目"""
    contents = [
        {
            "fileName": c.get("fileName"),
            "imageUrl": c.get("imageUrl"),
            "videoUrl": c.get("videoUrl"),
            "typeId": c.get("typeId"),
            "sort": c.get("sort"),
            "id": c.get("id"),
        }
        for c in (node.get("contents") or [])
        if (c.get("imageUrl") or c.get("videoUrl"))
    ]
    contents.sort(key=lambda c: (c.get("sort") or 0, c.get("id") or 0))
    return {
        "id": node.get("id"),
        "name": node.get("catalogContentName"),
        "subtitle": node.get("subtitle"),
        "note": node.get("note"),
        "contents": contents,
        "children": [],
    }


def walk(instruction_id, depth=0):
    data = fetch_section(instruction_id)
    node = clean_node(data)
    # 子章节：若已带 contents 则直接用，否则逐个再调详情接口
    for child in (data.get("children") or []):
        if child.get("contents"):
            sub = clean_node(child)
        else:
            time.sleep(0.3)
            sub = walk(child.get("id"), depth + 1)
        node["children"].append(sub)
    return node


def main():
    with open("product.json") as f:
        product = json.load(f)["data"]

    tree = {
        "product": {
            "productModel": product.get("productModel"),
            "brandName": product.get("brandName"),
            "categoryName": product.get("categoryName"),
            "title": (product.get("productInfoList") or [{}])[0].get("title"),
            "imageUrl": product.get("imageUrl"),
        },
        "sections": [],
    }
    for inst in product.get("instructionList") or []:
        time.sleep(0.3)
        node = walk(inst["id"])
        node["name"] = inst.get("catalogContentName")
        tree["sections"].append(node)
        n_pages = count_pages(node)
        print(f"section {inst.get('catalogContentName')!r}: {n_pages} pages")

    with open("manual_tree.json", "w") as f:
        json.dump(tree, f, ensure_ascii=False, indent=2)
    print("TOTAL pages:", count_pages(tree))
    print("saved manual_tree.json")


def count_pages(node):
    n = len(node.get("contents") or [])
    for c in node.get("children") or []:
        n += count_pages(c)
    return n


if __name__ == "__main__":
    main()
