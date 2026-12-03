#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""首页「实践」栏 ← site/notes/index.html 最新 N 篇。

起因：2026-11-10 发了四篇稿，首页一个字没动 —— 因为那三个 <li> 是写死的。
      观察栏有 OBS:HOME 标记位会自动重排，实践栏没有，于是新稿只出现在 /notes/ 里。

用法: python3 build/notes_build.py      # 重排 site/index.html 里 NOTES:PRACTICE 之间那一段
⛔ 不引第三方库。⛔ 不动「思考」栏（那一栏是人工挑的一句话，不是列表）。
"""
import html, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
LIMIT = 7          # 大卡 1 篇 ＋ 列表 6 篇 —— 与观察横带一致（2 列 × 3 行），
                   # 2026-12-03 导演令：列表高度要和大卡齐平，两条横带才齐
START = "<!-- NOTES:PRACTICE:START -->"
END = "<!-- NOTES:PRACTICE:END -->"


def entries():
    """从 notes/index.html 抓条目（新→旧，页面顺序就是时间顺序）"""
    s = (SITE / "notes" / "index.html").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(
        r'<a class="entry" href="/notes/([^"]+)">\s*'
        r'<p class="date">(.*?)</p>\s*'
        r'<p class="title">(.*?)</p>\s*'
        r'<p class="desc">(.*?)</p>',
        s, re.S,
    ):
        slug, date, title, desc = m.group(1), m.group(2).strip(), m.group(3).strip(), m.group(4).strip()
        # date 形如「2026-11-10 · 媒体 · Le Point」→ 取项目/标签部分
        parts = [x.strip() for x in date.split("·", 1)]
        tag = parts[1] if len(parts) > 1 else ""
        segs = [x.strip() for x in tag.split("·") if x.strip()]
        proj = segs[0] if segs else "笔记"
        kind = segs[1] if len(segs) > 1 else ""
        day = parts[0].strip()
        out.append((slug, proj, kind, day, title, desc))
    return out


def build():
    items = entries()[:LIMIT]
    if not items:
        print("⚠️ notes/index.html 里没抓到条目，不动首页")
        return
    slug0, proj0, kind0, day0, title0, desc0 = items[0]
    meta0 = " · ".join(x for x in (day0, proj0, kind0) if x)
    lead = f'''        <a class="lead-item" href="/notes/{slug0}">
          <p class="lm">{html.escape(meta0)}</p>
          <p class="lt">{html.escape(title0)}</p>
          <p class="ld">{html.escape(desc0)}</p>
        </a>

        <ul class="olist">'''
    rows = "".join(
        f'''          <li><a href="/notes/{slug}"><span class="od">{html.escape(day)} · {html.escape(proj)}</span><span class="ot">{html.escape(title)}</span></a></li>\n'''
        for slug, proj, kind, day, title, desc in items[1:]
    )
    block = f'{START}\n{lead}\n{rows}        </ul>\n        {END}'
    p = SITE / "index.html"
    s = p.read_text(encoding="utf-8")
    if START not in s or END not in s:
        raise SystemExit("🔴 首页缺 NOTES:PRACTICE 标记位，拒绝静默跳过")
    s = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, s, flags=re.S)
    p.write_text(s, encoding="utf-8")
    print(f"  ↻ index.html（NOTES:PRACTICE）{len(items)} 条：")
    for i, (slug, proj, kind, day, title, desc) in enumerate(items):
        mark = "★大卡" if i == 0 else "     "
        print(f"      {mark} {proj:4s} {title[:36]}")


if __name__ == "__main__":
    build()
