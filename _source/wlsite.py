#!/usr/bin/env python3
"""Khung trang, helper định dạng và các thành phần dùng chung cho bản cải tổ."""
import html
import json
import re
import datetime

BASE = "https://whenlambovova.github.io/wl-revamp"
SITE_NAME = "When Lambo Vova"
TAGLINE = "Nhật ký đọc thị trường"
TZ = datetime.timezone(datetime.timedelta(hours=7))
NOW = datetime.datetime.now(TZ)
STAMP = NOW.strftime("%H:%M ngày %d/%m/%Y")


def esc(s):
    return html.escape(str(s), quote=True)


def orphan(text):
    """Giữ hai chữ cuối của một dòng tiêu đề không bị tách rời."""
    text = str(text).strip()
    if " " not in text:
        return text
    i = text.rfind(" ")
    return text[:i] + "\u00a0" + text[i + 1:]


def vn_num(x, dec=0):
    if x is None:
        return "—"
    s = f"{x:,.{dec}f}"
    return s.replace(",", "\u00a0").replace(".", ",").replace("\u00a0", ".")


def money_usd(x):
    if x is None:
        return "—"
    if x >= 1000:
        return "$" + vn_num(x, 0)
    if x >= 1:
        return "$" + vn_num(x, 2)
    return "$" + f"{x:.4f}".replace(".", ",")


def pct(x):
    if x is None:
        return ""
    sign = "+" if x > 0 else ""
    return sign + f"{x:.2f}".replace(".", ",") + "%"


def dt_local(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, TZ)


def vn_date(ms, short=False):
    d = dt_local(ms)
    if short:
        return d.strftime("%d/%m")
    return "Ngày %d tháng %d năm %d" % (d.day, d.month, d.year)


def iso(ms):
    return dt_local(ms).isoformat()


def plain(h):
    return re.sub(r"<[^>]+>", " ", h or "")


def reading_time(text):
    words = len(re.findall(r"\w+", plain(text)))
    return max(1, round(words / 200))


def head(path, title, desc, og_image=None, extra_head="", body_class="", ld=None):
    canon = BASE + path
    img = og_image or (BASE + "/assets/img/logo.png")
    ld_block = ""
    if ld:
        ld_block = ('<script type="application/ld+json">'
                    + json.dumps(ld, ensure_ascii=False, separators=(",", ":"))
                    + "</script>")
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#F7F2E8">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="vi_VN">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{img}">
<link rel="icon" href="/wl-revamp/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/wl-revamp/assets/img/logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:ital,wght@0,300;0,400;0,500;1,400&family=Playfair+Display:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/wl-revamp/assets/styles.css">
<script>(function(){{try{{var t=localStorage.getItem("wlv-theme");if(!t){{t=window.matchMedia&&matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";}}document.documentElement.dataset.theme=t;}}catch(e){{}}}})();</script>
{ld_block}
{extra_head}
</head>
<body class="{body_class}">
<a class="skip" href="#main">Bỏ qua điều hướng</a>
<div class="progress" id="progress" aria-hidden="true"></div>
"""


MONOGRAM = """<svg class="mark" viewBox="0 0 76 46" role="img" aria-label="Biểu trưng When Lambo Vova" focusable="false">
  <text x="1" y="32" class="mark-w">W</text>
  <text x="33" y="32" class="mark-l">L</text>
  <path class="mark-rule" d="M33 38.4H74"/>
  <circle class="mark-dot" cx="71.2" cy="38.4" r="1.9"/>
</svg>"""

NAV = [
    ("/tin/", "Tin tức"),
    ("/tam-ly-thi-truong/", "Tâm lý thị trường"),
    ("/bang-gia/", "Bảng giá"),
    ("/bai-hoc-qua-khu/", "Bài học quá khứ"),
    ("/kien-thuc/", "Kiến thức"),
    ("/giao-dich-demo/", "Giao dịch demo"),
    ("/video/", "Video"),
]


def header(active=""):
    parts = []
    for p, t in NAV:
        cls = ' class="on"' if p == active else ''
        parts.append('<a href="/wl-revamp' + p + '"' + cls + '>' + esc(t) + '</a>')
    nav = "".join(parts)
    d = NOW
    weekday = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"][d.weekday()]
    return f"""<header class="masthead">
  <div class="wrap">
    <div class="masthead-top">
      <span class="dateline">{weekday}, {d.day} tháng {d.month} năm {d.year}</span>
      <span class="edition">Ấn bản số {d.strftime('%j')} · Bản mẫu giao diện</span>
    </div>
    <a class="brand" href="/wl-revamp/">
      {MONOGRAM}
      <span class="brand-text">
        <span class="brand-name">When Lambo Vova</span>
        <span class="brand-tag">{TAGLINE}</span>
      </span>
    </a>
    <nav class="nav" aria-label="Mục chính">{nav}</nav>
  </div>
</header>
"""


def ticker(live, sentiment):
    """Dải giá. Số liệu lấy từ cùng nguồn với trang chủ, một nguồn duy nhất cho cả dải và các ô số."""
    tk = live.get("tickers") or {}
    items = []

    def add(label, value, chg=None):
        cls = "up" if (chg or 0) > 0 else ("down" if (chg or 0) < 0 else "")
        c = f'<span class="chg {cls}">{pct(chg)}</span>' if chg is not None else ""
        items.append(f'<span class="tk"><span class="tk-l">{label}</span>'
                     f'<span class="tk-v" data-tk="{label}">{value}</span>{c}</span>')

    for cid, label in (("bitcoin", "BTC"), ("ethereum", "ETH"), ("binancecoin", "BNB"),
                       ("solana", "SOL")):
        v = tk.get(cid)
        if v:
            add(label, money_usd(v["usd"]), v.get("usd_24h_change"))
    add("XAU", money_usd((live.get("xau") or {}).get("price")), None)
    add("SJC", "130,4–134,4 tr", None)
    add("USD/VND", vn_num(live.get("fx") or 0, 0), None)
    add("VN-Index", "1.556,94", -1.03)
    macro = live.get("macro") or {}
    if macro.get("wti"):
        add("WTI", money_usd(macro["wti"]["price"]), macro["wti"].get("changePct"))
    if macro.get("dxy"):
        add("DXY", vn_num(macro["dxy"]["price"], 2), macro["dxy"].get("changePct"))
    fng = (sentiment.get("gauges") or [{}])[0]
    add("F&amp;G", f'{int(fng.get("score", 0))}/100', None)
    inner = "".join(items)
    return f"""<div class="tickerbar">
  <div class="wrap ticker-inner">
    <span class="ticker-label">Giá lúc {NOW.strftime('%H:%M')} · {NOW.strftime('%d/%m')}</span>
    <div class="ticker-track" id="tickerTrack"><div class="ticker-move">{inner}</div></div>
  </div>
</div>
"""


def gauge(score, label, name, asof, source, raw, size="md"):
    """Đồng hồ tròn hình cung, kim chỉ điểm số."""
    score = max(0, min(100, float(score)))
    r = 46
    circ = 2 * 3.14159265 * r
    frac = score / 100.0
    dash = circ * frac * 0.75
    gap = circ - dash
    ang = -225 + 270 * frac
    return f"""<figure class="gauge {size}">
  <svg viewBox="0 0 120 120" aria-hidden="true">
    <circle class="g-track" cx="60" cy="60" r="{r}" transform="rotate(135 60 60)"
      stroke-dasharray="{circ*0.75:.1f} {circ:.1f}"/>
    <circle class="g-val" cx="60" cy="60" r="{r}" transform="rotate(135 60 60)"
      stroke-dasharray="{dash:.1f} {gap + circ:.1f}"/>
    <g class="g-needle" transform="rotate({ang:.1f} 60 60)">
      <line x1="60" y1="60" x2="60" y2="22"/>
      <circle cx="60" cy="60" r="3.2"/>
    </g>
  </svg>
  <figcaption>
    <span class="g-name">{esc(name)}</span>
    <span class="g-score">{vn_num(score, 1)}</span>
    <span class="g-label">{esc(label)}</span>
    <span class="g-raw">{esc(raw)}</span>
    <span class="g-src">{esc(source)} · {esc(asof)}</span>
  </figcaption>
</figure>"""


ORG_LD = {
    "@type": "Organization",
    "@id": BASE + "/#org",
    "name": SITE_NAME,
    "url": BASE + "/",
    "logo": {"@type": "ImageObject", "url": BASE + "/assets/img/logo.png"},
    "sameAs": ["https://www.youtube.com/@WhenLamboVova",
               "https://www.facebook.com/whenlambovova",
               "https://beacons.ai/hoangnguyen2511"],
    "description": "Nhật ký đọc thị trường bằng tiếng Việt của When Lambo Vova.",
}


def ld_graph(*nodes):
    return {"@context": "https://schema.org", "@graph": [ORG_LD] + list(nodes)}


def breadcrumb_ld(trail):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p}
            for i, (p, n) in enumerate(trail)
        ],
    }


def breadcrumb_html(trail):
    parts = []
    for i, (p, n) in enumerate(trail):
        if i == len(trail) - 1:
            parts.append(f'<span aria-current="page">{esc(n)}</span>')
        else:
            parts.append(f'<a href="/wl-revamp{p}">{esc(n)}</a>')
    return '<nav class="crumbs" aria-label="Bạn đang ở">' + "".join(
        f'<span class="crumb">{x}</span>' for x in parts) + "</nav>"


def footer():
    return f"""<footer class="foot">
  <div class="wrap foot-grid">
    <div class="foot-brand">
      {MONOGRAM}
      <p class="foot-name">When Lambo Vova</p>
      <p class="foot-line">Nhật ký đọc thị trường bằng tiếng Việt: giá trực tiếp, một bộ chỉ báo duy nhất, bài học từ lịch sử.</p>
    </div>
    <div class="foot-col">
      <p class="foot-h">Toà soạn</p>
      <a href="/wl-revamp/gioi-thieu/">Giới thiệu</a>
      <a href="/wl-revamp/phuong-phap-luan/">Phương pháp luận</a>
      <a href="/wl-revamp/tac-gia/">Tác giả &amp; biên tập</a>
    </div>
    <div class="foot-col">
      <p class="foot-h">Mục</p>
      <a href="/wl-revamp/tin/">Tin tức</a>
      <a href="/wl-revamp/tam-ly-thi-truong/">Tâm lý thị trường</a>
      <a href="/wl-revamp/bang-gia/">Bảng giá</a>
      <a href="/wl-revamp/kien-thuc/">Kiến thức</a>
    </div>
    <div class="foot-col">
      <p class="foot-h">Kênh</p>
      <a href="https://www.youtube.com/@WhenLamboVova" rel="noopener" target="_blank">YouTube</a>
      <a href="https://www.facebook.com/whenlambovova" rel="noopener" target="_blank">Facebook</a>
      <a href="https://beacons.ai/hoangnguyen2511" rel="noopener" target="_blank">Beacons</a>
    </div>
  </div>
  <div class="wrap foot-base">
    <p>Nội dung chỉ để đọc và học. Không phải khuyến nghị đầu tư, không phải lời mời mua bán.</p>
    <p>© 2026 When Lambo Vova · Bản mẫu giao diện, dữ liệu lấy từ web hiện tại.</p>
  </div>
</footer>
<button class="theme" id="theme" type="button" aria-label="Đổi nền sáng tối" aria-pressed="false">
  <svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.4v2.6M12 19v2.6M2.4 12h2.6M19 12h2.6M5.2 5.2l1.9 1.9M16.9 16.9l1.9 1.9M18.8 5.2l-1.9 1.9M7.1 16.9l-1.9 1.9"/></svg>
  <svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.6A8.4 8.4 0 1 1 9.4 4a6.8 6.8 0 0 0 10.6 10.6z"/></svg>
</button>
<script src="/wl-revamp/assets/app.js" defer></script>
</body>
</html>
"""
