#!/usr/bin/env python3
"""Dựng bản cải tổ tĩnh của web When Lambo Vova."""
import json
import os
import shutil
import datetime

import wlsite as S

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out")

news = json.load(open(os.path.join(ROOT, "content/news.json")))
know = json.load(open(os.path.join(ROOT, "content/knowledge.json")))
videos = json.load(open(os.path.join(ROOT, "content/videos.json")))["videos"]
live = json.load(open(os.path.join(ROOT, "content/live.json")))
sent = json.load(open(os.path.join(ROOT, "content/sentiment.json")))

KN_KIENTHUC = [k for k in know if k["sect"] == "kien-thuc"]
KN_NHAN = [k for k in know if k["sect"] == "nhan-dinh"]
KN_BAIHOC = [k for k in know if k["sect"] == "bai-hoc"]

pages = []          # (path, priority, changefreq)



def write(path, html):
    p = os.path.join(OUT, path.strip("/"))
    if path.endswith("/"):
        p = os.path.join(p, "index.html")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(html)


def card(a, base):
    img = f'<figure><img src="/wl-revamp/assets/{a["image"]}" alt="{S.esc(a["imageAlt"] or a["title"])}" loading="lazy"></figure>' if a["image"] else ""
    return f"""<article class="card">
  {img}
  <span class="cat">{S.esc(a["cat"])}</span>
  <h3><a href="/wl-revamp{base}{a["id"]}/">{S.esc(S.orphan(a["title"]))}</a></h3>
  <p>{S.esc(a["summary"][:150])}…</p>
  <span class="when">{S.vn_date(a["at"], short=True)} · {S.reading_time(a["body"])} phút đọc</span>
</article>"""


def kcard(k, base):
    img = f'<figure><img src="/wl-revamp/assets/{k["image"]}" alt="{S.esc(k["title"])}" loading="lazy"></figure>' if k["image"] else ""
    intro = S.plain(k["intro"])[:150]
    return f"""<article class="card">
  {img}
  <span class="cat">{S.esc(k["tag"].split(" · ")[-1])}</span>
  <h3><a href="/wl-revamp{base}{k["slug"]}/">{S.esc(S.orphan(k["title"]))}</a></h3>
  <p>{S.esc(intro)}…</p>
  <span class="when">{S.reading_time(k["body"])} phút đọc</span>
</article>"""


# ---------------------------------------------------------------- trang chủ
def home():
    lead = news[0]
    side = news[1:5]
    vnindex = {"v": "1.556,94", "c": "-1,03%", "n": "Đóng cửa 28/12 · HOSE"}
    btc = (live.get("tickers") or {}).get("bitcoin") or {}
    sjc = (live.get("vang") or {}).get("sjc") or {}
    stats = f"""<div class="stat-band">
  <div class="stat"><p class="stat-l">VN-Index</p><p class="stat-v">{vnindex["v"]}</p>
    <p class="stat-c down">{vnindex["c"]}</p><p class="stat-n">{vnindex["n"]}</p></div>
  <div class="stat"><p class="stat-l">Bitcoin</p><p class="stat-v" data-px="bitcoin">{S.money_usd(btc.get("usd"))}</p>
    <p class="stat-c {"up" if (btc.get("usd_24h_change") or 0) > 0 else "down"}" data-pc="bitcoin">{S.pct(btc.get("usd_24h_change"))}</p>
    <p class="stat-n">CoinGecko · 24 giờ</p></div>
  <div class="stat"><p class="stat-l">Vàng miếng SJC</p><p class="stat-v">{S.vn_num((sjc.get("sell") or 0)/1e6, 1)} tr</p>
    <p class="stat-c">mua {S.vn_num((sjc.get("buy") or 0)/1e6, 1)} tr</p><p class="stat-n">Giá bán ra một lượng</p></div>
  <div class="stat"><p class="stat-l">USD / VND</p><p class="stat-v">{S.vn_num(live.get("fx") or 0, 0)}</p>
    <p class="stat-c">tỷ giá trung tâm 25.700</p><p class="stat-n">Frankfurter · ER-API</p></div>
</div>"""

    g = {x["id"]: x for x in sent.get("gauges", [])}
    pick = [g[k] for k in ("crypto", "vn", "us") if k in g]
    gauges = "".join(S.gauge(x["score"], x["label"], x["name"], x["asof"], x["source"], x["raw"]) for x in pick)

    bh = "".join(kcard(k, "/bai-hoc-qua-khu/") for k in KN_BAIHOC[:3])
    kt = "".join(kcard(k, "/kien-thuc/") for k in KN_KIENTHUC[:3])
    vd = "".join(f"""<article class="video">
  <a href="{v["url"]}" target="_blank" rel="noopener">
    <img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="{S.esc(v["title"])}" loading="lazy">
    <h3>{S.esc(S.orphan(v["title"]))}</h3>
  </a>
  <span class="when">Video dài {v.get("duration","")} · Kênh When Lambo Vova</span>
</article>""" for v in videos[:3])

    ld = S.ld_graph({
        "@type": "WebSite", "@id": S.BASE + "/#site", "url": S.BASE + "/",
        "name": S.SITE_NAME, "inLanguage": "vi-VN", "publisher": {"@id": S.BASE + "/#org"},
    })

    body = f"""{S.head("/", "When Lambo Vova — Nhật ký đọc thị trường",
        "Nhật ký đọc thị trường bằng tiếng Việt: giá trực tiếp, tâm lý thị trường, bài học quá khứ và kiến thức đầu tư. Không phải khuyến nghị đầu tư.", ld=ld)}
{S.header("")}
{S.ticker(live, sent)}
<main id="main">
  <div class="wrap">
    <section class="lead-grid">
      <div class="lead">
        <span class="kicker">{S.esc(lead["cat"])}</span>
        <h2><a href="/wl-revamp/tin/{lead["id"]}/">{S.esc(S.orphan(lead["title"]))}</a></h2>
        <p class="sapo">{S.esc(lead["summary"])}</p>
        <div class="meta"><span>{S.vn_date(lead["at"])}</span><span class="dot">·</span>
          <span>{S.reading_time(lead["body"])} phút đọc</span><span class="dot">·</span>
          <span>Khiêm tốn, không kèo</span></div>
        <figure style="margin-top:26px">
          <img src="/wl-revamp/assets/{lead["image"]}" alt="{S.esc(lead["imageAlt"])}" fetchpriority="high">
        </figure>
      </div>
      <div>
        <p class="sect-more" style="margin:0 0 10px">Mới nhất</p>
        <div class="stack">
        {''.join(f'''<div class="stack-item">
          <span class="idx">{i+1:02d}</span>
          <div><h3><a href="/wl-revamp/tin/{a["id"]}/">{S.esc(S.orphan(a["title"]))}</a></h3>
          <span class="when">{S.esc(a["cat"])} · {S.vn_date(a["at"], short=True)}</span></div>
        </div>''' for i, a in enumerate(side))}
        </div>
      </div>
    </section>

    <section style="padding:34px 0 8px">{stats}
      <p class="small" style="margin-top:10px">Giá cập nhật lúc <span id="px-stamp">{S.NOW.strftime("%H:%M")}</span>, tự làm mới mỗi 2 phút từ CoinGecko. VN-Index và vàng SJC lấy từ dữ liệu web hiện tại, đóng cửa phiên 28/12.</p>
    </section>

    <section class="sect">
      <div class="sect-head"><h2 class="sect-title">Tâm lý thị trường</h2>
        <a class="sect-more" href="/wl-revamp/tam-ly-thi-truong/">Cả 6 thị trường</a></div>
      <div class="gauges">{gauges}</div>
    </section>

    <section class="sect">
      <div class="sect-head"><h2 class="sect-title">Bài học quá khứ</h2>
        <a class="sect-more" href="/wl-revamp/bai-hoc-qua-khu/">Tất cả bài học</a></div>
      <div class="cards">{bh}</div>
    </section>

    <section class="sect">
      <div class="sect-head"><h2 class="sect-title">Kiến thức</h2>
        <a class="sect-more" href="/wl-revamp/kien-thuc/">Vào thư viện</a></div>
      <div class="cards">{kt}</div>
    </section>

    <section class="sect">
      <div class="sect-head"><h2 class="sect-title">Video nhận định</h2>
        <a class="sect-more" href="/wl-revamp/video/">Tất cả video</a></div>
      <div class="videos">{vd}</div>
    </section>
  </div>
</main>
{S.footer()}"""
    write("/", body)
    pages.append(("/", "1.0", "hourly"))


# ---------------------------------------------------------------- bài viết
def article(a, base, kind, prev, nxt, trail):
    path = f"{base}{a.get('id') or a.get('slug')}/"
    title = a["title"]
    desc = a.get("summary") or S.plain(a.get("intro"))[:180]
    img = a["image"]
    og = S.BASE + "/assets/" + img if img else None
    rt = S.reading_time(a["body"])
    date = S.vn_date(a["at"]) if a.get("at") else a.get("date", "")
    cat = a.get("cat") or a.get("tag", "")
    fig = ""
    if img:
        fig = f"""<figure class="article-figure">
  <img src="/wl-revamp/assets/{img}" alt="{S.esc(a.get("imageAlt") or title)}">
  {f'<figcaption>{S.esc(a["captext"])}</figcaption>' if a.get("captext") else ''}
</figure>"""
    nd = ""
    if a.get("note"):
        nd = f"""<aside class="nhan-dinh">
  <p class="nd-label">Nhận định</p>
  <p>{S.esc(a["note"])}</p>
</aside>"""
    src = ""
    if a.get("source_html"):
        src = f'<div class="source">{a["source_html"]}</div>'
    elif a.get("link"):
        src = f'<div class="source">Nguồn: <a href="{S.esc(a["link"])}" target="_blank" rel="noopener">{S.esc(a.get("source") or "bài gốc")}</a></div>'

    pn = ""
    if prev or nxt:
        left = f'<a href="/wl-revamp{base}{prev.get("id") or prev.get("slug")}/"><span class="lbl">Bài trước</span><span class="ttl">{S.esc(S.orphan(prev["title"]))}</span></a>' if prev else "<span></span>"
        right = f'<a class="next" href="/wl-revamp{base}{nxt.get("id") or nxt.get("slug")}/"><span class="lbl">Bài sau</span><span class="ttl">{S.esc(S.orphan(nxt["title"]))}</span></a>' if nxt else "<span></span>"
        pn = f'<div class="prevnext">{left}{right}</div>'

    ld = S.ld_graph(S.breadcrumb_ld(trail), {
        "@type": "NewsArticle" if kind == "tin" else "Article",
        "@id": S.BASE + path + "#article",
        "headline": title,
        "description": desc,
        "inLanguage": "vi-VN",
        "datePublished": S.iso(a["at"]) if a.get("at") else None,
        "dateModified": S.iso(a["at"]) if a.get("at") else None,
        "articleSection": cat,
        "image": [og] if og else [],
        "mainEntityOfPage": {"@type": "WebPage", "@id": S.BASE + path},
        "author": {"@type": "Organization", "name": S.SITE_NAME, "url": S.BASE + "/tac-gia/"},
        "publisher": {"@id": S.BASE + "/#org"},
        "isAccessibleForFree": True,
    })
    ld["@graph"] = [n for n in ld["@graph"] if n.get("datePublished") or n.get("@type") != "NewsArticle"]

    body = f"""{S.head(path, f"{title} — When Lambo Vova", desc, og_image=og, ld=ld, body_class="reading")}
{S.header(base if base != '/tin/' else '/tin/')}
{S.ticker(live, sent)}
<main id="main">
  <div class="wrap">
    {S.breadcrumb_html(trail)}
    <article>
      <header class="article-head">
        <span class="kicker">{S.esc(cat)}</span>
        <h1>{S.esc(S.orphan(title))}</h1>
        <p class="sapo">{S.esc(desc)}</p>
        <div class="meta"><span>{date}</span><span class="dot">·</span>
          <span>{rt} phút đọc</span><span class="dot">·</span>
          <span>When Lambo Vova</span></div>
      </header>
      {fig}
      <div class="prose">{a["body"]}</div>
      {nd}
      {src}
      {pn}
    </article>
  </div>
</main>
{S.footer()}"""
    write(path, body)
    pages.append((path, "0.8", "daily"))


# ---------------------------------------------------------------- danh sách tin
def news_index():
    cats = []
    for a in news:
        if a["cat"] not in cats:
            cats.append(a["cat"])
    chips = '<button class="chip" data-filter="all" aria-pressed="true">Tất cả</button>' + "".join(
        f'<button class="chip" data-filter="{S.esc(c)}" aria-pressed="false">{S.esc(c)}</button>' for c in cats)
    rows = "".join(f"""<article class="row" data-cat="{S.esc(a["cat"])}">
  <img src="/wl-revamp/assets/{a["image"]}" alt="{S.esc(a["imageAlt"] or a["title"])}" loading="lazy">
  <div><span class="cat">{S.esc(a["cat"])}</span>
    <h3><a href="/wl-revamp/tin/{a["id"]}/">{S.esc(S.orphan(a["title"]))}</a></h3>
    <p>{S.esc(a["summary"][:180])}…</p>
    <span class="when">{S.vn_date(a["at"])} · {S.reading_time(a["body"])} phút đọc</span></div>
</article>""" for a in news)
    ld = S.ld_graph(S.breadcrumb_ld([("/", "Trang chủ"), ("/tin/", "Tin tức")]),
                    {"@type": "CollectionPage", "name": "Tin tức", "url": S.BASE + "/tin/"})
    body = f"""{S.head("/tin/", "Tin tức — When Lambo Vova",
        "Toàn bộ bài viết thị trường: chứng khoán Việt Nam, chứng khoán Mỹ, crypto, vàng bạc, tỷ giá và hàng hoá. Có nhận định, có nguồn.", ld=ld)}
{S.header("/tin/")}
{S.ticker(live, sent)}
<main id="main"><div class="wrap">
  {S.breadcrumb_html([("/", "Trang chủ"), ("/tin/", "Tin tức")])}
  <div class="page-head">
    <span class="kicker">Tin tức</span>
    <h1>Chuyện gì xảy ra trên thị trường, kể lại bằng số</h1>
    <p class="sapo">{len(news)} bài đã đăng. Mỗi bài một sự kiện, có số liệu, có nguồn, và một đoạn nhận định ngắn ở cuối.</p>
  </div>
  <div class="filters">{chips}</div>
  <div class="list">{rows}</div>
</div></main>
{S.footer()}"""
    write("/tin/", body)
    pages.append(("/tin/", "0.9", "hourly"))


# ---------------------------------------------------------------- mục kiến thức / bài học
def section_index(path, kicker, title, sapo, items, base, kind_label):
    cards = "".join(kcard(k, base) for k in items)
    trail = [("/", "Trang chủ"), (path, title)]
    ld = S.ld_graph(S.breadcrumb_ld(trail),
                    {"@type": "CollectionPage", "name": title, "url": S.BASE + path})
    body = f"""{S.head(path, f"{title} — When Lambo Vova", sapo, ld=ld)}
{S.header(path)}
{S.ticker(live, sent)}
<main id="main"><div class="wrap">
  {S.breadcrumb_html(trail)}
  <div class="page-head">
    <span class="kicker">{kicker}</span>
    <h1>{S.esc(title)}</h1>
    <p class="sapo">{S.esc(sapo)}</p>
  </div>
  <div class="cards">{cards}</div>
</div></main>
{S.footer()}"""
    write(path, body)
    pages.append((path, "0.8", "weekly"))


def build():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT, exist_ok=True)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    shutil.copy(os.path.join(ROOT, "assets/favicon.svg"), os.path.join(OUT, "favicon.svg"))

    home()
    news_index()

    # bài tin
    for i, a in enumerate(news):
        prev = news[i - 1] if i > 0 else None
        nxt = news[i + 1] if i + 1 < len(news) else None
        article(a, "/tin/", "tin", prev, nxt,
                [("/", "Trang chủ"), ("/tin/", "Tin tức"), (f"/tin/{a['id']}/", a["title"])])

    # kiến thức + nhận định + bài học
    for lst, base, label in ((KN_KIENTHUC, "/kien-thuc/", "Kiến thức"),
                             (KN_NHAN, "/kien-thuc/", "Kiến thức"),
                             (KN_BAIHOC, "/bai-hoc-qua-khu/", "Bài học quá khứ")):
        for i, k in enumerate(lst):
            prev = lst[i - 1] if i > 0 else None
            nxt = lst[i + 1] if i + 1 < len(lst) else None
            article(k, base, "kien-thuc", prev, nxt,
                    [("/", "Trang chủ"), (base, label), (f"{base}{k['slug']}/", k["title"])])

    import sections
    sections.LIVE[0] = live
    sections.LIVE[1] = sent
    sections.tam_ly(S, write, pages, live, sent)
    sections.bang_gia(S, write, pages, live, sent)
    sections.giao_dich_demo(S, write, pages, live, sent)
    sections.video(S, write, pages, videos, live, sent)
    sections.eat(S, write, pages, live, sent)
    section_index("/kien-thuc/", "Kiến thức", "Đọc một lần, dùng cả đời",
                  "Khái niệm, tâm lý và những cuốn sách đã thành kinh điển. Viết cho người mới đọc hiểu, người cũ đọc thấy không sai.",
                  KN_KIENTHUC + KN_NHAN, "/kien-thuc/", "Kiến thức")
    section_index("/bai-hoc-qua-khu/", "Bài học quá khứ", "Những cú sập đã xảy ra rồi",
                  "Mỗi bài một sự kiện có thật: chuyện gì xảy ra, ai mất tiền, và điều gì còn dùng được hôm nay.",
                  KN_BAIHOC, "/bai-hoc-qua-khu/", "Bài học quá khứ")

    # sitemap + robots
    urls = "".join(f"""  <url><loc>{S.BASE}{p}</loc><changefreq>{cf}</changefreq><priority>{pr}</priority></url>\n""" for p, pr, cf in pages)
    write("/sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')
    write("/robots.txt", f"""User-agent: *
Allow: /

Sitemap: {S.BASE}/sitemap.xml
""")
    # 404
    body = f"""{S.head("/404.html", "Không tìm thấy trang — When Lambo Vova", "Địa chỉ này không còn hoặc chưa từng tồn tại.")}
{S.header("")}
{S.ticker(live, sent)}
<main id="main"><div class="wrap" style="padding:80px 0">
  <span class="kicker">Lỗi 404</span>
  <h1 style="font-size:44px;margin-bottom:14px">Trang này không có ở đây</h1>
  <p class="sapo">Có thể đường dẫn đã đổi. Từ trang chủ, mọi mục đều còn nguyên.</p>
  <p style="margin-top:26px"><a class="sect-more" href="/wl-revamp/">Về trang chủ →</a></p>
</div></main>
{S.footer()}"""
    write("/404.html", body)
    print("pages:", len(pages))


if __name__ == "__main__":
    build()
