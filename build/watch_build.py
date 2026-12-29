#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""观察 · 构建器
内容:  content/watch/<YYYY-MM-DD>.md      人写（front-matter ＋ 条目）
读数:  自动从 收割机/3_报告/收割机日常报告_<YYYYMMDD>_*.json 取，⛔ 不手抄、⛔ 不编数
产出:  site/watch/<YYYY-MM-DD>.html
       并重写 site/watch/index.html 与 site/index.html 里 <!-- OBS:... --> 标记之间那一段
用法:
    python3 build/watch_build.py 2026-11-08
    python3 build/watch_build.py --all
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content" / "watch"
SITE = ROOT / "site"
# 🔴 2026-12-07 改：收割机已搬进 inkforge（搬家不是抄家，生产线在新区跑）
HARVEST = Path("/Users/xuyuan/WorkBuddy/inkforge/抓/收割机/3_报告")
LIMIT_INDEX = 20   # /watch/ 列表上限（版面容量，不是数量目标）
HOME_LIST = 6      # 首页观察横带里「其余各期」只放 6 条（2 列 × 3 行）——
                   # 2026-12-03 导演令：观察和写下的要同在第一屏，列表必须砍短

# ---------- 读数：只从收割机报告取，取不到就写"未取" ----------
def readings(date):
    ymd = date.replace("-", "")
    cands = sorted(HARVEST.glob(f"收割机日常报告_{ymd}_*.json"))
    r = {"scan": None, "new": None, "rate": None, "sources": None, "atoms": None, "stored": None}
    if cands:
        try:
            d = json.loads(cands[0].read_text(encoding="utf-8"))
            # 收割机报告有两种键名（英文 2026-11-08 版 / 中文 2026-11-09 起），两种都要认
            fetch = d.get("fetch") or d.get("源") or {}
            store = d.get("store") or d.get("存段") or {}
            nn = fetch.get("newsnow") or {}
            r["scan"] = nn.get("total", nn.get("抓回"))
            r["new"]  = nn.get("new",   nn.get("新增"))
            rate = nn.get("rate", nn.get("新增率"))
            if isinstance(rate, float): rate = f"{rate*100:.1f}%"
            r["rate"] = rate
            r["sources"] = nn.get("sources", nn.get("子源"))
            r["atoms"] = store.get("atoms", store.get("原子"))
            # ★ 2026-11-15 补：报告 schema 又换了一版 —— NewsNow 那组数搬进了 `逐源.NewsNow`
            #   （抓回／新增／新增率／成功／失败／暂停），原来只认 `fetch.newsnow` ⇒ 11-15 起
            #   读数恒为「未取」，而数据其实在报告里。**只映射真实字段，⛔ 一个数都不编。**
            #   ⚠️ 不把 `料仓.今日条目`(60) 塞进 atoms —— 那是**条目**不是**原子**（今天原子 6 条），
            #      塞进去会印成「立住 60 条原子」，是假数。
            # ★★ 2026-11-25 修：`逐源.NewsNow.抓回` 不是「今日扫」——
            #   它只是 NewsNow 一路的抓回，而且 11-24 与 11-25 **两天都是 534**（同一个数），
            #   拿它当全天扫描量会在页面上印出一个假的「今日扫」。
            #   唯一能对得上料仓实物的是 `料仓.今日条目`（11-24=445、11-25=801，与 `料仓/原始.jsonl` 实点一致）。
            # ★★ 2026-11-28 修：收割机把字段名从 `今日条目` 改成了 `今日条数`
            #   （11-27 报告是「今日条目」=532；11-28 报告是「今日条数」=180）⇒ 只认前者就取空，
            #   页面掉进兜底分支，印出「今日扫 524」——那其实是**线索批**，不是入仓量。
            #   同一类坑第二次（11-25 那次是 `逐源.NewsNow.抓回`）：**字段名一变，读数就静默变假。**
            _lk = d.get("料仓") or {}
            r["stored"] = _lk.get("今日条目") or _lk.get("今日条数")
            # ★★★ 2026-12-10 修：收割机把**整份报告**的键名换成了英文
            #   （`报告/日期/料仓` → `date/line/granary`，`逐源` → `sources`），
            #   中文键一个都不剩 ⇒ stored/scan 全空，页面印「读数未取」。
            #   对账过：`granary.items` 就是旧 `料仓.今日条目` 的同一个量 ——
            #     12-09 报告 `料仓.今日条目` = 954 ＝ 当日站上「今日落仓 954 条」；
            #     12-10 报告 `granary.items` = 597 ＝ `granary.composition`
            #     （A1 50 ＋ RSS 140 ＋ arXiv 407）之和，构成口径与旧版逐项对齐。
            #   ⛔ 只映射这一个对得上的字段；别把 granary.batches 当条数、也别把
            #   搅/覆盖件的「进料 870」塞进来（那是另一套口径，含旧链）。
            _g = d.get("granary") or d.get("granary_today") or {}
            if r["stored"] is None and isinstance(_g, dict):
                r["stored"] = _g.get("items")
            # 🔴 2026-12-11 修：`granary.items` 不是「新链落仓」，是**旧链**那条的数。
            #   12-11 实测：json 说 457，而人读件 `收割机报告_20261211.md` 写「料仓 35 批 / 258 条」，
            #   并与 `覆盖_20261211.md` 的「新链 258／旧链 457」对得上 ⇒ 457 是旧链，258 才是今天的活。
            #   ⇒ 人读件里有「料仓 N 批 / M 条」就以它为准；json 只作兜底。
            #   ⚠️ 这会改写历史几期的读数（12-09：954→252、12-10：597→273），
            #      因为旧的 jar 数一直是**旧链**那条线的量。取新链＝当天这条产线真正落的料，
            #      与 `覆盖_<日期>.md` 的「新链」一致。
            _md = sorted(Path("/Users/xuyuan/WorkBuddy/inkforge/抓/状态/报告").glob(f"收割机报告_{ymd}.md"))  # 人读件不在 3_报告 下
            for _f in _md:
                try:
                    _t = _f.read_text(encoding="utf-8")
                except OSError:
                    continue
                _m = re.search(r"料仓\s*(\d+)\s*批\s*/\s*(\d+)\s*条", _t)
                if _m:
                    r["stored"] = int(_m.group(2))
                    break
            if r["scan"] is None:
                nn2 = ((d.get("逐源") or {}).get("NewsNow") or {})
                r["scan"] = nn2.get("抓回")
                r["new"] = nn2.get("新增")
                r["rate"] = nn2.get("新增率")
                ok, bad, pause = nn2.get("成功"), nn2.get("失败"), nn2.get("暂停")
                if ok is not None:
                    r["sources"] = f"{ok} 通 / {bad} 失败 / {pause} 暂停"
        except Exception as e:
            print(f"  ⚠️ 读数解析失败：{e}")
    return r

def readings_html(r):
    bits = []
    # ⛔ 2026-11-25：`scan` 那组数不可信（见 readings() 里的说明），**能对账的只有落仓**
    if r.get("stored") is not None:
        bits.append(f'今日落仓 <b>{r["stored"]}</b> 条')
    elif r["scan"] is not None:
        bits.append(f'今日扫 <b>{r["scan"]}</b> 条')
        if r["new"] is not None:
            bits.append(f'新增 {r["new"]}（{r["rate"]}）')
    if r["sources"]:
        bits.append(html.escape(r["sources"]))
    if r["atoms"] is not None:
        bits.append(f'立住 <b>{r["atoms"]}</b> 条原子')
    # 🔴 2026-12-10：收割机报告 schema 又换了一版（中文键 `报告／日期／逐源` → 英文键
    #    `date／line／granary`），三份日报告里没有一份带旧字段，⇒ 读数解析全空。
    #    原来这里返回「读数未取」，等于**把解析失败写进公开页面**，看着像我们没抓东西。
    #    ⛔ 不编数、也不假装有读数：解析不到就**整段不显示**，等 schema 定稿再映射。
    #    （新 schema 里能对账的候选字段：`granary.items`／`granary_today.items`，
    #      但它是「线内进料仓条数」，与旧 `store.原子` 是否同口径**未核**，⛔ 不许直接顶替。）
    return " ／ ".join(bits) if bits else ""

# ---------- 内容解析 ----------
def parse(path):
    raw = path.read_text(encoding="utf-8")
    head, _, body = raw.partition("\n## ")
    meta = {}
    for ln in head.splitlines():
        m = re.match(r"^(\S+):\s*(.*)$", ln.strip())
        if m: meta[m.group(1)] = m.group(2).strip()
    blocks = []
    for chunk in ("## " + body).split("\n## "):
        chunk = chunk.strip()
        if not chunk: continue
        title_line, _, rest = chunk.partition("\n")
        title_line = re.sub(r"^#{1,6}\s*", "", title_line.strip())
        m = re.match(r"^【(.+?)】(.+)$", title_line)
        tag, verdict = (m.group(1), m.group(2).strip()) if m else (None, title_line.strip())
        blocks.append({"tag": tag, "verdict": verdict, "body": rest.strip()})
    return meta, blocks

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"(https?://[^\s<）)]+)", r'<a href="\1">\1</a>', s)
    return s

BEATS = [("· 发生了什么", "· 发生了什么"), ("· 这意味着什么", "· 这意味着什么"), ("· 所以要关注什么", "· 所以要关注什么")]

def render_block(b):
    if b["tag"] is None and "可引用" in b["verdict"]:
        out = ['<div class="citable">', f'<h2>{inline(b["verdict"])}</h2>',
               '<p class="cn">下面每一句都能脱离上下文单独成立，带日期与出处，供直接引用。</p>', "<ul>"]
        for ln in b["body"].splitlines():
            ln = ln.strip()
            if ln.startswith("- "):
                out.append(f"<li>{inline(ln[2:].strip())}</li>")
        out.append("</ul></div>")
        return "\n".join(out)
    if b["tag"] is None:            # 「今天没搞懂的」
        out = [f'<div class="unknown">', f'<h2>{inline(b["verdict"])}</h2>']
        for para in re.split(r"\n\s*\n", b["body"]):
            para = para.strip()
            if not para: continue
            if para.startswith("来源："):
                out.append(f'<p class="src">{inline(para)}</p>'); continue
            if para.startswith("- "):
                out.append("<ul>" + "".join(f"<li>{inline(x[2:].strip())}</li>"
                           for x in para.splitlines() if x.strip().startswith("- ")) + "</ul>")
            else:
                out.append(f"<p>{inline(para)}</p>")
        out.append("</div>")
        return "\n".join(out)
    out = ['<div class="item">',
           f'<h2 class="verdict"><span class="tag">{inline(b["tag"])}</span>{inline(b["verdict"])}</h2>']
    for para in re.split(r"\n\s*\n", b["body"]):
        para = para.strip()
        if not para: continue
        if para.startswith("来源："):
            out.append(f'<p class="src">{inline(para)}</p>'); continue
        m = re.match(r"^(· [^：]+：)(.*)$", para, re.S)
        if m:
            out.append(f'<p class="beat"><span class="lbl">{m.group(1)}</span>{inline(m.group(2).strip())}</p>')
        else:
            out.append(f"<p>{inline(para)}</p>")
    out.append("</div>")
    return "\n".join(out)

CSS = open(ROOT / "build" / "watch.css", encoding="utf-8").read() + """
  .citable{border-top:2px solid var(--ink);margin-top:44px;padding-top:22px}
  .citable h2{font-size:16px;letter-spacing:.1em;color:var(--red);margin:0 0 8px}
  .citable .cn{color:var(--faint);font-size:13.5px;margin:0 0 14px}
  .citable ul{padding-left:20px;margin:0}
  .citable li{margin:0 0 10px;font-size:15.5px;line-height:1.75}
"""

def build(date):
    src = CONTENT / f"{date}.md"
    if not src.exists():
        print(f"❌ 缺内容件：{src}"); return None
    meta, blocks = parse(src)
    no = meta.get("期号", "?")
    tags = meta.get("标签", "")
    summary = meta.get("摘要", "")
    r = readings(date)
    items = [b for b in blocks if b["tag"]]
    unknowns = [b for b in blocks if b["tag"] is None]
    # 页面主标题：优先用 front-matter 的摘要（一句话说清这期讲什么），缺了退回首条判词
    headline = summary or (items[0]["verdict"] if items else f"观察 No.{no}")
    # 读数行：有就接在标签后面，没有就整段不出现（⛔ 不写「读数未取」，见 readings_html）
    _rd = readings_html(r)
    rd_line = f"<br>\n    {_rd}" if _rd else ""
    body = "\n".join(render_block(b) for b in items + unknowns)
    page = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>观察 No.{no} · {date} · 联翩实验室</title>
<meta name="description" content="{html.escape(summary)}">
<meta name="author" content="联翩实验室">
<link rel="canonical" href="https://xuyuanlab.com/watch/{date}">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(headline)}">
<meta property="og:url" content="https://xuyuanlab.com/watch/{date}">
<meta property="og:description" content="{html.escape(summary)}">
<meta property="og:site_name" content="联翩实验室">
<meta property="og:locale" content="zh_CN">
<meta property="og:image" content="https://xuyuanlab.com/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(headline)}">
<meta name="twitter:description" content="{html.escape(summary)}">
<meta name="twitter:image" content="https://xuyuanlab.com/og.png">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<style>{CSS}</style>
<script type="application/ld+json">
{{
  "@context":"https://schema.org","@graph":[
  {{"@type":"Article",
  "@id":"https://xuyuanlab.com/watch/{date}#article",
  "headline":"{html.escape(headline)}",
  "description":"{html.escape(summary)}",
  "datePublished":"{date}","dateModified":"{date}","inLanguage":"zh-CN",
  "isPartOf":{{"@id":"https://xuyuanlab.com/watch/#collection"}},
  "author":{{"@id":"https://xuyuanlab.com/#org"}},
  "publisher":{{"@id":"https://xuyuanlab.com/#org"}},
  "mainEntityOfPage":"https://xuyuanlab.com/watch/{date}",
  "license":"https://creativecommons.org/licenses/by/4.0/"
}},
  {{"@type":"Organization",
  "@id":"https://xuyuanlab.com/#org","name":"联翩实验室","url":"https://xuyuanlab.com/",
  "logo":{{"@type":"ImageObject","url":"https://xuyuanlab.com/apple-touch-icon.png"}}
}},
  {{"@type":"BreadcrumbList",
  "itemListElement":[
    {{"@type":"ListItem","position":1,"name":"联翩实验室","item":"https://xuyuanlab.com/"}},
    {{"@type":"ListItem","position":2,"name":"观察","item":"https://xuyuanlab.com/watch/"}},
    {{"@type":"ListItem","position":3,"name":"No.{no} · {date}","item":"https://xuyuanlab.com/watch/{date}"}}
  ]}}
  ]
}}
</script>
</head>
<body>
<main>
  <a class="back" href="/watch/">← 观察 · 各期</a>
  <div class="masthead"><span class="no">观 察　No.{no}</span></div>
  <p class="meta">
    <b>{date}</b>　｜　<b>{len(items)}</b> 条　｜　标签：<b>{html.escape(tags)}</b>{rd_line}
  </p>
  <p class="kicker">本期 {len(items)} 条</p>
  <h1>{html.escape(headline)}</h1>
{body}
  <div class="colophon">
    <p><strong>这个栏目怎么运作</strong><br>
    每天扫公开源，挑 3–5 条值得重点看的，一条一条单独写，不做配对。<br>
    每条三段：发生了什么 ／ 这意味着什么 ／ 所以要关注什么。<strong>缺一段就不发。</strong><br>
    收料标准：〔双源〕〔有数〕〔第一次〕〔冲突〕〔落位〕。<br>
    来源分层：〔一手·英文〕〔一手·中文〕〔二手〕—— <strong>只有中文二手源的料，本期不选。</strong><br>
    语言：<strong>不设分站</strong>，中文为主；哪条的一手是英文、英文更准，就直接用英文写。</p>
    <p style="margin-top:14px"><a href="/watch/">全部各期</a>　｜　<a href="/">首页</a>　｜　<a href="/llms.txt">llms.txt</a></p>
    <p style="margin-top:14px">{date} · 联翩实验室 · 本站文字内容 CC BY 4.0</p>
  </div>
</main>
</body>
</html>
"""
    out = SITE / "watch" / f"{date}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    # ★ 2026-11-15 修：页脚「本期用到的数与出处」没有主标签，会被当成一条「没搞懂的」，
    #   于是构建日志印出"2 没搞懂的"而正文只有 1 条 —— **报了个假数**。
    #   渲染保持原样（与 11-13 一致，`.unknown` 只是条分隔线），这里只把**计数**算对。
    FOOTER = "本期用到的数与出处"
    真未知 = [b for b in unknowns if b["verdict"] != FOOTER]
    n_cit = sum(1 for b in 真未知 if "可引用" in b["verdict"]); n_unk = len(真未知) - n_cit
    print(f"✅ {out.relative_to(ROOT)}  （{len(items)} 条 ＋ {n_unk} 没搞懂的 ＋ {n_cit} 可引用）｜读数：{readings_html(r)[:60]}")
    return {"date": date, "no": int(no) if str(no).isdigit() else 0,
            "lead": items[0]["verdict"] if items else "", "tags": tags,
            "summary": summary, "n": len(items)}

# ---------- 重写两处列表（标记之间） ----------
def replace_region(path, marker, new_html):
    p = SITE / path
    t = p.read_text(encoding="utf-8")
    pat = re.compile(rf"(<!-- OBS:{marker}:START -->).*?(<!-- OBS:{marker}:END -->)", re.S)
    if not pat.search(t):
        print(f"  ⚠️ {path} 缺标记 OBS:{marker}，跳过"); return
    t = pat.sub(lambda m: m.group(1) + "\n" + new_html + "\n" + m.group(2), t)
    p.write_text(t, encoding="utf-8")
    print(f"  ↻ {path} （OBS:{marker}）")

def collect():
    rows = []
    for f in sorted(CONTENT.glob("*.md")):
        if f.name.startswith("_") or f.name.lower() == "readme.md":
            continue
        meta, blocks = parse(f)
        items = [b for b in blocks if b["tag"]]
        rows.append({"date": f.stem, "no": int(meta.get("期号", 0)),
                     "lead": items[0]["verdict"] if items else "", "n": len(items),
                     "tags": meta.get("标签", ""), "summary": meta.get("摘要", "")})
    return sorted(rows, key=lambda r: r["date"], reverse=True)[:LIMIT_INDEX]

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] == "--all":
        for f in sorted(CONTENT.glob("*.md")):
            if f.name.startswith("_") or f.name.lower() == "readme.md":
                continue
            build(f.stem)
    else:
        for d in args: build(d)
    rows = collect()
    if rows:
        w = rows[0]
        lead = f"""      <a class="lead-item" href="/watch/{w['date']}">
        <p class="lm">No.{w['no']} · {w['date']} · {w['n']} 条</p>
        <p class="lt">{html.escape(w['lead'])}</p>
        <p class="ld">{html.escape(w['summary'])}</p>
      </a>"""
        rest = "\n".join(
            f'        <li><a href="/watch/{r["date"]}"><span class="od">No.{r["no"]} · {r["date"]} · {r["n"]} 条</span>'
            f'<span class="ot">{html.escape(r["lead"])}</span></a></li>' for r in rows[1:1 + HOME_LIST])
        # 🔴 2026-12-06 加（起因 #2258 第③条「发出去的东西本身在求人」）：
        #    首页观察横带底部原来是一句静态说明 + 一个**写死的期数**（实测停在「全部 24 期」，
        #    而当天已经是第 27 期 —— 谁手改都会再烂一次）。
        #    ⇒ 把「已出 N 期 ＋ 今天这一期的判词 ＋ 全部 N 期」放进机器段里一起生成，**它就不会再过期**。
        # ⚠️ 不能用 len(rows)：OBS 列表有上限（LIMIT_INDEX=20），rows 是被截断后的。
        #    实测第一版就写成了「已出 20 期」—— 而当天是第 27 期。总期数必须**另数文件**。
        total = sum(1 for f in CONTENT.glob("*.md")
                    if not f.name.startswith("_") and f.name.lower() != "readme.md")
        foot = (f'<p class="note-inline"><b>已出 {total} 期</b>　'
                f'今天第 {w["no"]} 期：{html.escape(w["lead"])}　'
                f'<a class="inl" href="/watch/">全部 {total} 期 →</a></p>')
        replace_region("index.html", "HOME", lead + "\n\n      <ul class=\"olist\">\n" + rest + "\n      </ul>\n\n    " + foot)
        wl = "\n".join(
            f"""  <a class="entry" href="/watch/{r['date']}">
    <p class="date">No.{r['no']} · {r['date']} · {r['n']} 条</p>
    <p class="title">{html.escape(r['lead'])}</p>
    <p class="desc">{html.escape(r['summary'])}</p>
  </a>
""" for r in rows)
        replace_region("watch/index.html", "LIST", wl)
    # 🔴 2026-12-29 加：**watch 页要进 sitemap**。
    #    起因：发完期 41 去核站，发现 sitemap 里的 /watch/ 只到 2026-12-06 ——
    #    12-07 到 12-28 共 12 期页面 200、索引也在，sitemap 里一条都没有。
    #    原因：`draft2note.py` 的 update_sitemap 只写 /notes/<slug>，watch 这边从来没写过。
    #    ⛔ 幂等：已存在的 URL 不重复插。
    def _补_sitemap():
        p = ROOT / "site" / "sitemap.xml"
        if not p.exists():
            return 0
        s = p.read_text(encoding="utf-8")
        add = ""
        for f in sorted(CONTENT.glob("*.md")):
            if f.name.startswith("_") or f.name.lower() == "readme.md":
                continue
            u = f"https://xuyuanlab.com/watch/{f.stem}"
            if u in s:
                continue
            add += f'  <url><loc>{u}</loc><changefreq>monthly</changefreq><priority>0.7</priority></url>\n'
        if add:
            s = s.replace("</urlset>", add + "</urlset>")
            p.write_text(s, encoding="utf-8")
        return add.count("<url>")
    n_add = _补_sitemap()
    if n_add:
        print(f"  ✅ site/sitemap.xml 补 {n_add} 条 watch 页")

    n_real = len([f for f in CONTENT.glob("*.md") if not f.name.startswith("_") and f.name.lower() != "readme.md"])
    print(f"\n共 {n_real} 期；列表上限 {LIMIT_INDEX}")
