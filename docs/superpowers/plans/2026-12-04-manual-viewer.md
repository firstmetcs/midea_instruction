# 说明书查看器（本地 HTML）实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为已下载的小天鹅 TG12M86Z 电子说明书生成单文件离线 `index.html`，支持章节导航，兼容 PC 与 H5 移动端。

**Architecture:** 单个 `index.html` 内嵌三段：`<style>`（原生 CSS + 媒体查询）、`var DATA`（章节树数据）、`<script>`（原生 JS 导航逻辑）。资源用相对路径引用，JS 设 src 时 `encodeURI()`。PC（≥768px）左侧固定侧边栏，移动端抽屉 + 遮罩。

**Tech Stack:** 原生 HTML/CSS/JS，零依赖。校验用 Python 3 + Node（仅 `--check` 语法检查）。

**注意：**
- 项目根目录 = `/Users/fancunshuo/TempSpace/delete/midea_instruction`
- 本目录**不是 git 仓库**，所有任务用「运行校验脚本」替代 commit 步骤
- 静态页面无法写单元测试，自动化校验限于：资源路径存在性 + JS 语法；交互行为在 Task 5 手动验证

**File Structure:**
- Create: `check_page.py`（项目根，校验脚本）
- Create: `小天鹅滚筒洗衣机TG12M86Z/index.html`（唯一产物）
- Modify: `小天鹅滚筒洗衣机TG12M86Z/README.md`（追加"本地浏览"说明）

---

### Task 1: 编写校验脚本（测试先行）

**Files:**
- Create: `check_page.py`

- [ ] **Step 1: 写校验脚本**

创建 `/Users/fancunshuo/TempSpace/delete/midea_instruction/check_page.py`：

```python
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
```

- [ ] **Step 2: 运行，确认按预期失败**

Run: `python3 /Users/fancunshuo/TempSpace/delete/midea_instruction/check_page.py`
Expected: `FAIL: index.html 不存在: .../小天鹅滚筒洗衣机TG12M86Z/index.html`，退出码 1

---

### Task 2: 创建 index.html 骨架 + 内嵌数据

**Files:**
- Create: `小天鹅滚筒洗衣机TG12M86Z/index.html`

- [ ] **Step 1: 写入完整骨架（含 DATA，CSS/JS 留占位符）**

创建 `/Users/fancunshuo/TempSpace/delete/midea_instruction/小天鹅滚筒洗衣机TG12M86Z/index.html`：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>小天鹅滚筒洗衣机 TG12M86Z · 电子说明书</title>
<style>
/* CSS_GOES_HERE */
</style>
</head>
<body>
<header class="topbar">
  <button id="menuBtn" aria-label="打开目录">☰</button>
  <span class="topbar-title">小天鹅滚筒洗衣机 TG12M86Z</span>
</header>
<div class="layout">
  <aside class="sidebar" id="sidebar">
    <div class="product-card">
      <img id="productImg" alt="产品图">
      <div>
        <div class="product-name">小天鹅滚筒洗衣机</div>
        <div class="product-model">TG12M86Z</div>
      </div>
    </div>
    <nav id="nav"></nav>
  </aside>
  <div class="overlay" id="overlay"></div>
  <main class="content">
    <div class="breadcrumb" id="breadcrumb"></div>
    <div class="media-box" id="mediaBox"></div>
    <div class="pager">
      <button id="prevBtn">← 上一页</button>
      <span class="page-indicator" id="pageIndicator"></span>
      <button id="nextBtn">下一页 →</button>
    </div>
  </main>
</div>
<div class="lightbox" id="lightbox" hidden>
  <img id="lightboxImg" alt="">
</div>
<script>
"use strict";

var DATA = {
  product: { name: "小天鹅滚筒洗衣机", model: "TG12M86Z", image: "产品图.png" },
  sections: [
    { name: "产品简介", children: [
      { name: "产品简介", pages: [
        { type: "image", src: "01_产品简介/01_产品简介/01_美书 TG12M86Z_01 产品简介.jpg" }
      ] }
    ] },
    { name: "温馨提示", children: [
      { name: "温馨提示", pages: [
        { type: "image", src: "02_温馨提示/01_温馨提示/01_美书 TG100V618T_02 温馨提示.jpg" }
      ] }
    ] },
    { name: "快速入门", children: [
      { name: "快速入门-图文", pages: [
        { type: "image", src: "03_快速入门/01_快速入门-图文/01_美书 TG12M86Z_02快速入门.jpg" }
      ] },
      { name: "洗涤注意事项", pages: [
        { type: "image", src: "03_快速入门/02_洗涤注意事项/01_美书 TG12M86Z_03 洗涤注意事项.jpg" }
      ] }
    ] },
    { name: "联网指引", children: [
      { name: "联网指引", pages: [
        { type: "image", src: "04_联网指引/01_联网指引/01_美书 TG12M86Z_05 联网指引.jpg" }
      ] }
    ] },
    { name: "使用说明", children: [
      { name: "程序功能介绍", pages: [
        { type: "image", src: "05_使用说明/01_程序功能介绍/01_美书 TG12M86Z_06 产品简介.jpg" }
      ] },
      { name: "特色功能介绍", pages: [
        { type: "image", src: "05_使用说明/02_特色功能介绍/01_美书 TG12M86Z_07 特色功能介绍.jpg" }
      ] },
      { name: "显示图标介绍", pages: [
        { type: "image", src: "05_使用说明/03_显示图标介绍/01_美书 TG12M86Z_08 显示图标介绍.jpg" }
      ] },
      { name: "程序介绍", pages: [
        { type: "image", src: "05_使用说明/04_程序介绍/01_美书 TG12M86Z_09 程序介绍.jpg" }
      ] },
      { name: "洗涤投放建议", pages: [
        { type: "image", src: "05_使用说明/05_洗涤投放建议/01_美书 TG12M86Z_10 洗涤投放建议.jpg" }
      ] }
    ] },
    { name: "清洁保养", children: [
      { name: "清洁保养-图文", pages: [
        { type: "image", src: "06_清洁保养/01_清洁保养-图文/01_美书 TG12M86Z_12 清洁保养.jpg" }
      ] }
    ] },
    { name: "常见问题", children: [
      { name: "常见问题-图文", pages: [
        { type: "image", src: "07_常见问题/01_常见问题-图文/01_美书 TG12M86Z_13 常见问题 现象处理.jpg" }
      ] },
      { name: "E21报警 排水超时", pages: [
        { type: "video", src: "07_常见问题/02_E21报警 排水超时/01_7.E21报警 排水超时.mp4" }
      ] },
      { name: "Ub报警 不脱水", pages: [
        { type: "video", src: "07_常见问题/03_Ub报警 不脱水/01_9.Ub报警 不脱水.mp4" }
      ] },
      { name: "E30报警 门未关好", pages: [
        { type: "video", src: "07_常见问题/04_E30报警 门未关好/01_10.E30报警 门未关好.mp4" }
      ] },
      { name: "E10报警 进水超时", pages: [
        { type: "video", src: "07_常见问题/05_E10报警 进水超时/01_11.E10报警 进水超时.mp4" }
      ] },
      { name: "紧急开门", pages: [
        { type: "video", src: "07_常见问题/06_紧急开门/01_5.紧急开门.mp4" }
      ] }
    ] }
  ]
};

/* JS_GOES_HERE */
</script>
</body>
</html>
```

- [ ] **Step 2: 运行校验，确认资源路径全部通过**

Run: `python3 /Users/fancunshuo/TempSpace/delete/midea_instruction/check_page.py`
Expected: 18 行 `OK`（17 个内容页 + 产品图.png）+ `资源检查通过: 18 个引用全部存在` + `JS 语法检查通过`，退出码 0

---

### Task 3: 填充 CSS（PC 侧边栏 + 移动端抽屉）

**Files:**
- Modify: `小天鹅滚筒洗衣机TG12M86Z/index.html`（替换 `<style>` 内的 `/* CSS_GOES_HERE */`）

- [ ] **Step 1: 用 Edit 工具将 `/* CSS_GOES_HERE */` 替换为完整 CSS**

```css
:root {
  --primary: #0a6cff;
  --sidebar-bg: #f7f8fa;
  --border: #e5e7eb;
  --text: #1f2329;
  --text-sub: #646a73;
}
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif; color: var(--text); background: #fff; }
body.drawer-open { overflow: hidden; }

/* 顶栏（仅移动端显示） */
.topbar { display: flex; align-items: center; gap: 8px; position: fixed; top: 0; left: 0; right: 0; height: 52px; background: #fff; border-bottom: 1px solid var(--border); z-index: 30; padding: 0 12px; }
.topbar button { border: none; background: none; font-size: 22px; line-height: 1; padding: 8px; cursor: pointer; }
.topbar-title { font-size: 16px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* 侧边栏 / 抽屉 */
.sidebar { position: fixed; top: 0; bottom: 0; left: 0; width: 280px; max-width: 84vw; background: var(--sidebar-bg); border-right: 1px solid var(--border); transform: translateX(-100%); transition: transform .25s ease; z-index: 50; overflow-y: auto; padding-top: 52px; }
.sidebar.open { transform: none; }
.overlay { position: fixed; inset: 0; background: rgba(0, 0, 0, .4); z-index: 40; opacity: 0; pointer-events: none; transition: opacity .25s; }
.overlay.show { opacity: 1; pointer-events: auto; }

.product-card { display: flex; align-items: center; gap: 12px; padding: 16px; }
.product-card img { width: 56px; height: 56px; object-fit: contain; border-radius: 8px; background: #fff; border: 1px solid var(--border); }
.product-name { font-weight: 600; font-size: 15px; }
.product-model { font-size: 13px; color: var(--text-sub); }

.nav-section-btn { display: flex; width: 100%; align-items: center; justify-content: space-between; padding: 12px 16px; background: none; border: none; font-size: 15px; cursor: pointer; text-align: left; color: var(--text); font-family: inherit; }
.nav-section-btn:hover { background: #eceef2; }
.nav-section-btn .arrow { transition: transform .2s; font-size: 12px; color: var(--text-sub); }
.nav-section-btn.expanded .arrow { transform: rotate(90deg); }
.nav-children { display: none; }
.nav-children.expanded { display: block; }
.nav-child { padding: 10px 16px 10px 34px; font-size: 14px; color: var(--text-sub); cursor: pointer; border-left: 3px solid transparent; }
.nav-child:hover { background: #eceef2; }
.nav-child.active { color: var(--primary); border-left-color: var(--primary); background: #e8f1ff; font-weight: 600; }

/* 内容区 */
.content { padding: 68px 16px 32px; max-width: 900px; margin: 0 auto; }
.breadcrumb { font-size: 13px; color: var(--text-sub); margin-bottom: 12px; }
.media-box { display: flex; justify-content: center; }
.media-box img.page { max-width: 100%; height: auto; border-radius: 8px; border: 1px solid var(--border); cursor: zoom-in; box-shadow: 0 2px 12px rgba(0, 0, 0, .08); }
.media-box video { max-width: 100%; border-radius: 8px; background: #000; }
.media-error { padding: 48px 24px; text-align: center; color: var(--text-sub); background: var(--sidebar-bg); border: 1px dashed var(--border); border-radius: 8px; width: 100%; }

.pager { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 20px; }
.pager button { border: 1px solid var(--border); background: #fff; border-radius: 8px; padding: 10px 18px; font-size: 15px; cursor: pointer; min-height: 44px; font-family: inherit; }
.pager button:hover:not(:disabled) { border-color: var(--primary); color: var(--primary); }
.pager button:disabled { opacity: .4; cursor: not-allowed; }
.page-indicator { font-size: 14px; color: var(--text-sub); }

/* lightbox */
.lightbox { position: fixed; inset: 0; background: rgba(0, 0, 0, .92); z-index: 100; display: flex; align-items: center; justify-content: center; cursor: zoom-out; }
.lightbox[hidden] { display: none; }
.lightbox img { max-width: 96vw; max-height: 96vh; }

/* PC 端 */
@media (min-width: 768px) {
  .topbar { display: none; }
  .layout { display: flex; }
  .sidebar { position: sticky; top: 0; height: 100vh; flex-shrink: 0; transform: none; padding-top: 0; }
  .overlay { display: none; }
  .content { flex: 1; min-width: 0; padding: 24px 32px; }
}
```

- [ ] **Step 2: 运行校验（确认未破坏文件）**

Run: `python3 /Users/fancunshuo/TempSpace/delete/midea_instruction/check_page.py`
Expected: 同 Task 2 Step 2，退出码 0

---

### Task 4: 填充 JS 导航逻辑

**Files:**
- Modify: `小天鹅滚筒洗衣机TG12M86Z/index.html`（替换 `<script>` 内的 `/* JS_GOES_HERE */`）

- [ ] **Step 1: 用 Edit 工具将 `/* JS_GOES_HERE */` 替换为完整 JS**

```js
var state = { flat: [], current: 0, openSection: -1 };

function el(id) { return document.getElementById(id); }

function esc(s) {
  return String(s).replace(/[&<>"']/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
  });
}

function buildFlat() {
  DATA.sections.forEach(function (section, si) {
    (section.children || []).forEach(function (child, ci) {
      (child.pages || []).forEach(function (page) {
        state.flat.push({ si: si, ci: ci, page: page });
      });
    });
  });
}

function renderNav() {
  var nav = el("nav");
  DATA.sections.forEach(function (section, si) {
    var btn = document.createElement("button");
    btn.className = "nav-section-btn";
    btn.id = "nav-section-btn-" + si;
    btn.innerHTML = "<span>" + esc(section.name) + '</span><span class="arrow">▶</span>';
    btn.addEventListener("click", function () { toggleSection(si); });
    nav.appendChild(btn);

    var box = document.createElement("div");
    box.className = "nav-children";
    box.id = "nav-children-" + si;
    (section.children || []).forEach(function (child, ci) {
      var item = document.createElement("div");
      item.className = "nav-child";
      item.textContent = child.name;
      item.dataset.si = si;
      item.dataset.ci = ci;
      item.addEventListener("click", function () {
        var idx = state.flat.findIndex(function (p) {
          return p.si === si && p.ci === ci;
        });
        showPage(idx);
        closeDrawer();
      });
      box.appendChild(item);
    });
    nav.appendChild(box);
  });
}

function toggleSection(si) {
  state.openSection = state.openSection === si ? -1 : si;
  applyNavState();
}

function applyNavState() {
  DATA.sections.forEach(function (s, si) {
    var expanded = state.openSection === si;
    el("nav-section-btn-" + si).classList.toggle("expanded", expanded);
    el("nav-children-" + si).classList.toggle("expanded", expanded);
  });
  var cur = state.flat[state.current];
  document.querySelectorAll(".nav-child").forEach(function (item) {
    var active = cur && +item.dataset.si === cur.si && +item.dataset.ci === cur.ci;
    item.classList.toggle("active", active);
  });
}

function showPage(i) {
  if (i < 0 || i >= state.flat.length) return;
  state.current = i;
  var entry = state.flat[i];
  var page = entry.page;
  var section = DATA.sections[entry.si];
  var child = section.children[entry.ci];

  el("breadcrumb").textContent = section.name + " › " + child.name;

  var box = el("mediaBox");
  box.innerHTML = "";
  var src = encodeURI(page.src);
  var media;
  if (page.type === "video") {
    media = document.createElement("video");
    media.controls = true;
    media.preload = "metadata";
    media.playsInline = true;
  } else {
    media = document.createElement("img");
    media.className = "page";
    media.alt = child.name;
    media.addEventListener("click", function () { openLightbox(src, child.name); });
  }
  media.addEventListener("error", function () {
    if (media.parentNode !== box) return;
    box.innerHTML = "";
    var tip = document.createElement("div");
    tip.className = "media-error";
    tip.textContent = "资源加载失败：" + page.src;
    box.appendChild(tip);
  });
  media.src = src;
  box.appendChild(media);

  el("pageIndicator").textContent = (i + 1) + " / " + state.flat.length;
  el("prevBtn").disabled = i === 0;
  el("nextBtn").disabled = i === state.flat.length - 1;

  state.openSection = entry.si;
  applyNavState();

  if (!el("lightbox").hidden) {
    if (page.type === "video") closeLightbox();
    else { el("lightboxImg").src = src; el("lightboxImg").alt = child.name; }
  }
  window.scrollTo(0, 0);
}

function go(delta) { showPage(state.current + delta); }

function openLightbox(src, alt) {
  var img = el("lightboxImg");
  img.src = src;
  img.alt = alt || "";
  el("lightbox").hidden = false;
}

function closeLightbox() {
  el("lightbox").hidden = true;
  el("lightboxImg").removeAttribute("src");
}

function closeDrawer() {
  el("sidebar").classList.remove("open");
  el("overlay").classList.remove("show");
  document.body.classList.remove("drawer-open");
}

function init() {
  buildFlat();
  renderNav();
  el("productImg").src = encodeURI(DATA.product.image);
  el("prevBtn").addEventListener("click", function () { go(-1); });
  el("nextBtn").addEventListener("click", function () { go(1); });
  el("menuBtn").addEventListener("click", function () {
    el("sidebar").classList.add("open");
    el("overlay").classList.add("show");
    document.body.classList.add("drawer-open");
  });
  el("overlay").addEventListener("click", closeDrawer);
  el("lightbox").addEventListener("click", closeLightbox);
  window.addEventListener("resize", function () {
    if (window.matchMedia("(min-width: 768px)").matches) closeDrawer();
  });
  document.addEventListener("keydown", function (e) {
    if (e.target && e.target.closest && e.target.closest("video")) return;
    if (e.key === "Escape") { closeLightbox(); closeDrawer(); }
    else if (e.key === "ArrowLeft") go(-1);
    else if (e.key === "ArrowRight") go(1);
  });
  showPage(0);
}

init();
```

- [ ] **Step 2: 运行校验**

Run: `python3 /Users/fancunshuo/TempSpace/delete/midea_instruction/check_page.py`
Expected: `资源检查通过: 18 个引用全部存在` + `JS 语法检查通过`，退出码 0

---

### Task 5: HTTP 全量校验 + 手动测试 + README 更新

**Files:**
- Modify: `小天鹅滚筒洗衣机TG12M86Z/README.md`

- [ ] **Step 1: 起本地服务，全量 HTTP 校验（验证 encodeURI/相对路径在 HTTP 语义下可用）**

Run（单次 Bash 调用，注意最后 kill 掉服务）:

```bash
cd "/Users/fancunshuo/TempSpace/delete/midea_instruction/小天鹅滚筒洗衣机TG12M86Z" && \
python3 -m http.server 8765 >/dev/null 2>&1 & SERVER_PID=$!; sleep 1; \
python3 - <<'EOF'
import re, urllib.request
from urllib.parse import quote
html = open("index.html", encoding="utf-8").read()
refs = sorted(set(re.findall(r'"([^"]+\.(?:jpe?g|png|mp4))"', html)))
bad = []
for r in ["index.html"] + refs:
    code = urllib.request.urlopen("http://localhost:8765/" + quote(r)).status
    print(code, r)
    if code != 200:
        bad.append(r)
assert not bad, bad
print(f"HTTP 校验通过: {len(refs) + 1} 个请求全部 200")
EOF
kill $SERVER_PID
```

Expected: 19 行 `200`（index.html + 18 个资源）+ `HTTP 校验通过: 19 个请求全部 200`

- [ ] **Step 2: 手动测试（请用户执行或用浏览器验证）**

双击 `小天鹅滚筒洗衣机TG12M86Z/index.html`（file:// 协议），核对清单：

**PC 端（宽窗口）：**
- [ ] 左侧固定侧边栏：产品图 + 名称 + 7 个章节
- [ ] 点击章节展开/收起子章节（手风琴，同时只开一个）
- [ ] 点击子章节跳转对应页，当前项蓝色高亮
- [ ] 图片正常显示，点击图片全屏 lightbox，点击任意处/Esc 关闭
- [ ] 常见问题下 5 个视频可正常播放
- [ ] ←/→ 键盘翻页；页码指示 n / 17；首页时"上一页"禁用、末页时"下一页"禁用
- [ ] lightbox 打开时 ←/→ 翻页，lightbox 同步更新；翻到视频页时 lightbox 自动关闭

**移动端（DevTools 手机模拟，375px 宽）：**
- [ ] 顶部栏 + ☰ 按钮，无侧边栏
- [ ] 点 ☰ 抽屉滑入 + 遮罩出现；点遮罩关闭
- [ ] 点子章节后抽屉自动收起并跳转
- [ ] 按钮/导航项点击区足够大，图片宽度自适应

- [ ] **Step 3: 更新 README**

在 `小天鹅滚筒洗衣机TG12M86Z/README.md` 的 `## 文件说明` 一节之前插入：

```markdown
## 本地浏览

双击 `index.html` 即可离线浏览全部说明书：按章节导航，支持 PC 与手机（图片点击可放大，键盘 ←/→ 翻页）。
```

---

## Self-Review 记录

- **Spec 覆盖**：双击打开（Task 2 单文件+相对路径）、PC 侧边栏/移动抽屉 768px（Task 3）、两级章节导航+翻页+页码（Task 4）、lightbox（Task 4）、键盘（Task 4）、加载失败占位（Task 4 onerror）、验证方式（Task 1/5）——全部有对应任务
- **占位符扫描**：无 TBD/TODO；所有代码步骤含完整代码
- **类型一致性**：HTML id（menuBtn/sidebar/overlay/nav/productImg/breadcrumb/mediaBox/prevBtn/nextBtn/pageIndicator/lightbox/lightboxImg/nav-section-btn-N/nav-children-N）与 JS `el()` 引用一致；CSS 类名与 JS classList 操作（open/show/drawer-open/expanded/active）一致；`page.type` 取值 "image"/"video" 与 DATA 一致
- **已知风险**：`.lightbox[hidden]` 显式声明防止 `display:flex` 覆盖 UA 的 `[hidden]`（Task 3 CSS 已含）；`media.src` 赋值放在 error 监听器注册之后（Task 4 已按此顺序）
- **执行期修订**（2026-12-04，Task 1 质量评审后）：check_page.py 增加 `EXPECTED_REFS = 18` 下限守卫（防数据块损坏时 0 引用误报绿灯）+ node 缺失时的友好失败与临时文件清理；本文件 Task 1 代码块已同步
- **执行期修订**（2026-12-04，Task 2 质量评审后）：`openLightbox(src, alt)` 增加可选 alt 参数并在 showPage 的 lightbox 同步分支同步设置 alt；Task 4 代码块已同步。另确认契约：页序以 DATA 数组顺序为准，任何代码不得排序
- **执行期修订**（2026-12-04，Task 3 质量评审后）：init() 增加 resize 监听——窗口跨过 768px 断点时自动 closeDrawer()，防止移动端开抽屉后拉宽到 PC 导致 `body.drawer-open` 锁死滚动；Task 4 代码块已同步
- **执行期修订**（2026-12-04，Task 4 质量评审后，5 处）：① 视频分支加 `media.playsInline = true`（防 iPhone 播放强制全屏）；② keydown 加 `e.target.closest("video")` 早退（防方向键翻页劫持视频原生控件的快进快退）；③ `"use strict";` 移至 `<script>` 顶部使其真正生效（原位置在 DATA 之后属于无效指令）；④ error 回调加 `media.parentNode !== box` 守卫（防过期回调清掉新页面内容）；⑤ closeLightbox 改用 `removeAttribute("src")`（防 `src=""` 触发对页面自身的无效请求）。Task 2/4 代码块已同步
