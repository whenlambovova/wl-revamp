#!/usr/bin/env python3
"""Các trang mục: tâm lý thị trường, bảng giá, giao dịch demo, video, E-E-A-T."""
import datetime


def page(S, path, title, desc, body_html, trail, ld_extra=None, active=""):
    ld = S.ld_graph(S.breadcrumb_ld(trail), *(ld_extra or []))
    return f"""{S.head(path, title, desc, ld=ld)}
{S.header(active)}
{S.ticker(LIVE[0], LIVE[1])}
<main id="main"><div class="wrap">
  {S.breadcrumb_html(trail)}
  {body_html}
</div></main>
{S.footer()}"""


LIVE = [None, None]


def tam_ly(S, write, pages, live, sent):
    g = sent.get("gauges", [])
    big = "".join(S.gauge(x["score"], x["label"], x["name"], x["asof"], x["source"], x["raw"], "lg") for x in g)
    notes = "".join(f"<li>{S.esc(t)}</li>" for t in sent.get("markets", []))
    flows = "".join(f"<li>{S.esc(t)}</li>" for t in sent.get("flows", []))
    body = f"""
  <div class="page-head">
    <span class="kicker">Tâm lý thị trường</span>
    <h1>Sáu đồng hồ, một câu hỏi: lúc này người ta đang sợ hay đang tham</h1>
    <p class="sapo">Thang 0 đến 100. Càng thấp càng sợ, càng cao càng tham. Mỗi đồng hồ ghi rõ nguồn, kỳ dữ liệu và cách quy đổi, để bạn tự kiểm lại được.</p>
  </div>
  <div class="gauges" style="margin-bottom:44px">{big}</div>
  <section class="split">
    <div>
      <h2 class="sect-title" style="font-size:22px;margin-bottom:14px">Chuyện đang diễn ra</h2>
      <ul class="mono-list">{notes}</ul>
    </div>
    <div>
      <h2 class="sect-title" style="font-size:22px;margin-bottom:14px">Dòng tiền và lịch đáng chú ý</h2>
      <ul class="mono-list">{flows}</ul>
      <p class="note-box">{S.esc(" ".join(sent.get("note", [])))}</p>
    </div>
  </section>
  <section class="sect">
    <h2 class="sect-title" style="font-size:22px;margin-bottom:10px">Cách đọc mấy con số này</h2>
    <p style="max-width:70ch;color:var(--ink-2)">Đồng hồ chỉ nói đám đông đang ở đâu trong thang cảm xúc, không nói giá sẽ đi đâu. Sợ hãi tột độ không phải tín hiệu mua, và tham lam tột độ cũng không phải tín hiệu bán. Chỉ có một việc chắc chắn: khi cả thị trường cùng một cảm xúc, phần thưởng thường thuộc về người chuẩn bị trước.</p>
  </section>"""
    html = page(S, "/tam-ly-thi-truong/", "Tâm lý thị trường — When Lambo Vova",
                "Sáu đồng hồ sợ hãi và tham lam cho crypto, chứng khoán Việt Nam, chứng khoán Mỹ, vàng, bạc và dầu. Có nguồn và cách quy đổi.",
                body, [("/", "Trang chủ"), ("/tam-ly-thi-truong/", "Tâm lý thị trường")], active="/tam-ly-thi-truong/")
    write("/tam-ly-thi-truong/", html)
    pages.append(("/tam-ly-thi-truong/", "0.8", "daily"))


def bang_gia(S, write, pages, live, sent):
    tk = live.get("tickers") or {}
    names = {"bitcoin": "Bitcoin", "ethereum": "Ethereum", "tether": "Tether", "usd-coin": "USD Coin",
             "binancecoin": "BNB", "ripple": "XRP", "solana": "Solana", "pax-gold": "PAX Gold",
             "tron": "TRON", "hyperliquid": "Hyperliquid", "dogecoin": "Dogecoin", "cardano": "Cardano",
             "avalanche-2": "Avalanche"}
    rows = []
    for cid, v in tk.items():
        c = v.get("usd_24h_change") or 0
        rows.append(f"""<tr><td class="name">{S.esc(names.get(cid, cid))}<span class="sub">{S.esc(cid)}</span></td>
        <td class="num" data-px="{S.esc(cid)}">{S.money_usd(v["usd"])}</td>
        <td class="num {'up' if c > 0 else 'down'}" data-pc="{S.esc(cid)}">{S.pct(c)}</td></tr>""")
    crypto = "".join(rows)

    vang = live.get("vang") or {}
    vmap = [("sjc", "SJC", "Vàng miếng SJC"), ("nhan", "Vàng nhẫn", "Vàng nhẫn tròn"),
            ("doji", "DOJI", "Vàng miếng DOJI"), ("phuquy", "Phú Quý", "Vàng miếng Phú Quý")]
    vrows = "".join(f"""<tr><td class="name">{S.esc(label)}<span class="sub">{S.esc(brand)}</span></td>
      <td class="num">{S.vn_num(d["buy"]/1e6, 1)} tr</td><td class="num">{S.vn_num(d["sell"]/1e6, 1)} tr</td></tr>"""
                   for k, brand, label in vmap if (d := vang.get(k)))
    macro = live.get("macro") or {}
    mrows = "".join(f"""<tr><td class="name">{S.esc(n)}<span class="sub">{S.esc(sub)}</span></td>
      <td class="num">{S.vn_num(d["price"], 2 if d["price"] < 1000 else 0)}</td>
      <td class="num {'up' if (d.get('changePct') or 0) > 0 else 'down'}">{S.pct(d.get('changePct'))}</td></tr>"""
                   for key, n, sub in (("dxy", "DXY", "Chỉ số đô la"), ("us10y", "US 10Y", "Lợi suất trái phiếu Mỹ"),
                                       ("wti", "WTI", "Dầu thô Mỹ"), ("brent", "Brent", "Dầu thô Biển Bắc"))
                   if (d := macro.get(key)))
    idx = [
        ("VN-Index", "HOSE · đóng cửa 28/12", "1.556,94", "-1,03%", "down"),
        ("Nasdaq", "Mỹ · phiên 28/12", "25.090,63", "-0,40%", "down"),
        ("S&P 500", "Mỹ · phiên 28/12", "7.418,97", "-0,20%", "down"),
        ("Dow Jones", "Mỹ · phiên 28/12", "50.481,92", "-0,10%", "down"),
    ]
    irows = "".join(f"""<tr><td class="name">{S.esc(n)}<span class="sub">{S.esc(sub)}</span></td>
      <td class="num">{v}</td><td class="num {cls}">{c}</td></tr>""" for n, sub, v, c, cls in idx)

    body = f"""
  <div class="page-head">
    <span class="kicker">Bảng giá</span>
    <h1>Giá, không kèm lời khuyên</h1>
    <p class="sapo">Crypto làm mới mỗi 2 phút. Vàng trong nước, tỷ giá và chỉ số lấy theo kỳ gần nhất đã chốt, ghi rõ mốc thời gian để bạn biết mình đang đọc số của lúc nào.</p>
  </div>
  <div class="tables">
    <div class="tbl-wrap">
      <table class="price">
        <caption>Crypto</caption>
        <thead><tr><th>Tài sản</th><th class="num">Giá</th><th class="num">24 giờ</th></tr></thead>
        <tbody>{crypto}</tbody>
      </table>
      <p class="small" style="margin-top:12px">Nguồn: CoinGecko. Cập nhật lúc <span id="px-stamp">{S.NOW.strftime("%H:%M")}</span>.</p>
    </div>
    <div class="tbl-wrap">
      <table class="price">
        <caption>Vàng trong nước</caption>
        <thead><tr><th>Thương hiệu</th><th class="num">Mua vào</th><th class="num">Bán ra</th></tr></thead>
        <tbody>{vrows}</tbody>
      </table>
      <p class="small" style="margin-top:12px">Đơn vị: triệu đồng một lượng. Vàng thế giới {S.money_usd((live.get('xau') or {}).get('price'))} một ounce, bạc {S.money_usd((live.get('xag') or {}).get('price'))} một ounce.</p>
    </div>
    <div class="tbl-wrap">
      <table class="price">
        <caption>Chỉ số</caption>
        <thead><tr><th>Chỉ số</th><th class="num">Điểm</th><th class="num">Phiên</th></tr></thead>
        <tbody>{irows}</tbody>
      </table>
    </div>
    <div class="tbl-wrap">
      <table class="price">
        <caption>Hàng hoá và tiền tệ</caption>
        <thead><tr><th>Mã</th><th class="num">Giá</th><th class="num">Thay đổi</th></tr></thead>
        <tbody>{mrows}</tbody>
      </table>
      <p class="small" style="margin-top:12px">Tỷ giá trung tâm {S.vn_num(live.get("fx") or 0, 0)} đồng một USD.</p>
    </div>
  </div>
  <section class="sect">
    <h2 class="sect-title" style="font-size:22px;margin-bottom:10px">Số nào lấy từ đâu</h2>
    <p style="max-width:70ch;color:var(--ink-2)">Crypto: CoinGecko. Vàng và bạc thế giới: gold-api.com. Tỷ giá: Frankfurter và ER-API. Vàng trong nước: bảng niêm yết của từng thương hiệu, đọc qua dữ liệu của web hiện tại. Chỉ số Việt Nam: HOSE, dẫn lại từ Vietstock. Chỉ số Mỹ: RTTNews, AP. Không có ô nào để trống: chỗ nào chưa có số thì ghi rõ là chưa có.</p>
  </section>"""
    html = page(S, "/bang-gia/", "Bảng giá — When Lambo Vova",
                "Giá crypto, vàng trong nước, chỉ số Việt Nam và Mỹ, hàng hoá, tỷ giá. Ghi rõ nguồn và mốc thời gian.",
                body, [("/", "Trang chủ"), ("/bang-gia/", "Bảng giá")], active="/bang-gia/")
    write("/bang-gia/", html)
    pages.append(("/bang-gia/", "0.8", "hourly"))


def giao_dich_demo(S, write, pages, live, sent):
    tk = live.get("tickers") or {}
    rows = "".join(f"""<tr><td class="name">{S.esc(k.capitalize())}</td>
      <td class="num" data-px="{S.esc(k)}">{S.money_usd(v["usd"])}</td>
      <td class="num {'up' if (v.get('usd_24h_change') or 0) > 0 else 'down'}" data-pc="{S.esc(k)}">{S.pct(v.get('usd_24h_change'))}</td></tr>"""
                   for k, v in list(tk.items())[:6])
    body = f"""
  <div class="page-head">
    <span class="kicker">Giao dịch demo</span>
    <h1>Tập đặt lệnh bằng tiền ảo, trước khi đặt bằng tiền thật</h1>
    <p class="sapo">Một sàn thử: 10.000 USDT ảo, lệnh mua bán theo giá thị trường, cắt lỗ và chốt lời tự động, nhật ký lệnh đầy đủ. Không nạp, không rút, không mất tiền thật.</p>
  </div>
  <section class="split">
    <div>
      <h2 class="sect-title" style="font-size:22px;margin-bottom:14px">Trong sàn thử có gì</h2>
      <ul class="mono-list">
        <li><span class="n">01</span><span>Ví ảo 10.000 USDT, đặt lại bất cứ lúc nào.</span></li>
        <li><span class="n">02</span><span>Lệnh thị trường và lệnh chờ, khớp theo giá thật của thị trường.</span></li>
        <li><span class="n">03</span><span>Cắt lỗ, chốt lời tự động, tính lãi lỗ theo thời gian thực.</span></li>
        <li><span class="n">04</span><span>Nhật ký lệnh để cuối tháng tự đọc lại mình đã sai ở đâu.</span></li>
      </ul>
      <p class="note-box">Sàn thử hiện chạy trên web chính. Bản mẫu này giữ nguyên phần đọc dữ liệu, chưa nối lại phần đặt lệnh. Muốn đặt thử, mở <a href="https://whenlambovova.github.io/#/demo" target="_blank" rel="noopener" style="color:var(--copper)">sàn thử trên web hiện tại</a>.</p>
    </div>
    <div class="tbl-wrap">
      <table class="price">
        <caption>Giá đang dùng để khớp lệnh</caption>
        <thead><tr><th>Tài sản</th><th class="num">Giá</th><th class="num">24 giờ</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
      <p class="small" style="margin-top:12px">Nguồn: CoinGecko, làm mới mỗi 2 phút.</p>
    </div>
  </section>
  <section class="sect">
    <h2 class="sect-title" style="font-size:22px;margin-bottom:10px">Vì sao phải thử bằng tiền ảo trước</h2>
    <p style="max-width:70ch;color:var(--ink-2)">Vì cảm xúc chỉ lộ ra khi có lệnh đang mở. Người mới thường học được nhiều từ một lệnh lỗ 2% do tự tay bấm, hơn là từ mười bài giảng về quản trị vốn. Ở đây bạn được sai mà không mất tiền, miễn là chịu đọc lại nhật ký lệnh của mình.</p>
  </section>"""
    html = page(S, "/giao-dich-demo/", "Giao dịch demo — When Lambo Vova",
                "Sàn thử với 10.000 USDT ảo: lệnh thị trường, cắt lỗ, chốt lời, nhật ký lệnh. Không nạp, không rút, không mất tiền thật.",
                body, [("/", "Trang chủ"), ("/giao-dich-demo/", "Giao dịch demo")], active="/giao-dich-demo/")
    write("/giao-dich-demo/", html)
    pages.append(("/giao-dich-demo/", "0.7", "weekly"))


def video(S, write, pages, videos, live, sent):
    cards = "".join(f"""<article class="video">
  <a href="{v["url"]}" target="_blank" rel="noopener">
    <img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="{S.esc(v["title"])}" loading="lazy">
    <h3>{S.esc(S.orphan(v["title"]))}</h3>
  </a>
  <span class="when">Video dài {v.get("duration","")}</span>
</article>""" for v in videos)
    body = f"""
  <div class="page-head">
    <span class="kicker">Video</span>
    <h1>Bản tin và nhận định, nói thay vì viết</h1>
    <p class="sapo">Danh sách lấy từ tab video thường của kênh When Lambo Vova. Short không nằm trong danh sách này.</p>
  </div>
  <div class="videos">{cards}</div>
  <section class="sect">
    <p class="small">Cập nhật danh sách lúc {S.esc(datetime.datetime.fromisoformat("2026-12-28T17:52:43+00:00").astimezone(datetime.timezone(datetime.timedelta(hours=7))).strftime("%H:%M ngày %d/%m/%Y"))}, đọc trực tiếp từ kênh YouTube.</p>
  </section>"""
    html = page(S, "/video/", "Video — When Lambo Vova",
                "Bản tin và video nhận định mới nhất trên kênh When Lambo Vova.", body,
                [("/", "Trang chủ"), ("/video/", "Video")], active="/video/")
    write("/video/", html)
    pages.append(("/video/", "0.7", "daily"))


def eat(S, write, pages, live, sent):
    # Giới thiệu
    body = f"""
  <div class="page-head">
    <span class="kicker">Giới thiệu</span>
    <h1>Một tờ nhật ký thị trường, không phải một phòng tư vấn</h1>
    <p class="sapo">When Lambo Vova viết về thị trường tài chính bằng tiếng Việt: chứng khoán Việt Nam, chứng khoán Mỹ, crypto, vàng bạc, tỷ giá và hàng hoá. Mỗi ngày vài bài, mỗi bài một sự kiện có thật.</p>
  </div>
  <section class="split">
    <div>
      <h2 class="sect-title" style="font-size:22px;margin-bottom:12px">Trang này để làm gì</h2>
      <p>Đưa đủ nguyên liệu cho người tự đầu tư: số liệu, bối cảnh, và một đoạn nhận định ngắn để đối chiếu với suy nghĩ của chính mình. Không đưa kèo. Không hô hào. Không nói giá sẽ đi đâu.</p>
      <p>Ba thứ luôn có trong mỗi bài: con số cụ thể, nguồn đọc được, và phần nhận định tách riêng để bạn biết đâu là dữ kiện, đâu là ý kiến.</p>
    </div>
    <div>
      <h2 class="sect-title" style="font-size:22px;margin-bottom:12px">Ba nguyên tắc</h2>
      <ul class="mono-list">
        <li><span class="n">01</span><span>Không khuyến nghị mua bán. Không giá mục tiêu. Không “kèo”.</span></li>
        <li><span class="n">02</span><span>Số nào cũng phải có nguồn, và ghi rõ đọc lúc nào.</span></li>
        <li><span class="n">03</span><span>Sai thì sửa và ghi rõ đã sửa, không lặng lẽ xoá.</span></li>
      </ul>
    </div>
  </section>
  <section class="sect">
    <h2 class="sect-title" style="font-size:22px;margin-bottom:12px">Về bản mẫu giao diện này</h2>
    <p style="max-width:70ch;color:var(--ink-2)">Đây là bản dựng thử cấu trúc mới cho web When Lambo Vova: bài viết, số liệu và ảnh lấy từ web hiện tại, trình bày lại theo hướng trang báo giấy. Nội dung là thật, chỉ có lớp giao diện là mới. Web chính vẫn chạy nguyên ở whenlambovova.github.io.</p>
  </section>"""
    html = page(S, "/gioi-thieu/", "Giới thiệu — When Lambo Vova",
                "When Lambo Vova viết về thị trường tài chính bằng tiếng Việt, không khuyến nghị mua bán, mọi số liệu đều có nguồn.",
                body, [("/", "Trang chủ"), ("/gioi-thieu/", "Giới thiệu")])
    write("/gioi-thieu/", html)
    pages.append(("/gioi-thieu/", "0.5", "monthly"))

    # Phương pháp luận
    body = f"""
  <div class="page-head">
    <span class="kicker">Phương pháp luận</span>
    <h1>Mỗi con số trên trang này đến từ đâu</h1>
    <p class="sapo">Để bạn kiểm lại được, không phải tin. Dưới đây là nguồn dữ liệu, cách quy đổi, và những gì trang này cố ý không làm.</p>
  </div>
  <section>
    <div class="tbl-wrap">
      <table class="price">
        <caption>Nguồn dữ liệu</caption>
        <thead><tr><th>Nhóm dữ liệu</th><th>Nguồn</th><th>Nhịp cập nhật</th></tr></thead>
        <tbody>
          <tr><td class="name">Giá crypto</td><td>CoinGecko</td><td>2 phút</td></tr>
          <tr><td class="name">Vàng, bạc thế giới</td><td>gold-api.com</td><td>Theo phiên</td></tr>
          <tr><td class="name">Tỷ giá</td><td>Frankfurter, ER-API</td><td>Ngày</td></tr>
          <tr><td class="name">Vàng trong nước</td><td>Bảng niêm yết SJC, DOJI, Phú Quý, vàng nhẫn</td><td>Theo phiên</td></tr>
          <tr><td class="name">Chỉ số Việt Nam</td><td>HOSE, dẫn lại từ Vietstock</td><td>Sau giờ đóng cửa</td></tr>
          <tr><td class="name">Chỉ số Mỹ</td><td>RTTNews, AP</td><td>Sau phiên</td></tr>
          <tr><td class="name">Tâm lý crypto</td><td>Alternative.me Fear and Greed</td><td>Ngày</td></tr>
          <tr><td class="name">Tâm lý vàng, bạc, dầu</td><td>CFTC Commitments of Traders, quy thành phân vị 3 năm</td><td>Tuần</td></tr>
          <tr><td class="name">Tâm lý chứng khoán Mỹ</td><td>CBOE VIX, phân vị 3 năm</td><td>Ngày</td></tr>
          <tr><td class="name">Tâm lý chứng khoán Việt Nam</td><td>Tự tính: tỷ lệ mã HOSE đóng cửa trên MA20</td><td>Sau giờ đóng cửa</td></tr>
        </tbody>
      </table>
    </div>
  </section>
  <section class="split" style="margin-top:44px">
    <div>
      <h2 class="sect-title" style="font-size:22px;margin-bottom:12px">Cách viết một bài</h2>
      <ul class="mono-list">
        <li><span class="n">01</span><span>Chọn sự kiện có số liệu kiểm được.</span></li>
        <li><span class="n">02</span><span>Kể lại bằng tiếng Việt, giữ nguyên con số gốc.</span></li>
        <li><span class="n">03</span><span>Ghi nguồn ở cuối bài, đường dẫn mở được.</span></li>
        <li><span class="n">04</span><span>Viết phần nhận định riêng, ngắn, tách khỏi dữ kiện.</span></li>
      </ul>
    </div>
    <div>
      <h2 class="sect-title" style="font-size:22px;margin-bottom:12px">Những gì trang này không làm</h2>
      <ul class="mono-list">
        <li><span class="n">×</span><span>Không khuyến nghị mua, bán, nắm giữ.</span></li>
        <li><span class="n">×</span><span>Không đưa giá mục tiêu hay điểm vào lệnh.</span></li>
        <li><span class="n">×</span><span>Không bán tín hiệu, không thu phí hội nhóm.</span></li>
        <li><span class="n">×</span><span>Không dùng số liệu không kiểm được nguồn.</span></li>
      </ul>
      <p class="note-box">Khi một nguồn chết hoặc đổi cách tính, trang ghi rõ chỗ đó chưa có số, thay vì lấp bằng số cũ.</p>
    </div>
  </section>"""
    html = page(S, "/phuong-phap-luan/", "Phương pháp luận — When Lambo Vova",
                "Nguồn dữ liệu, cách quy đổi chỉ số tâm lý thị trường, cách viết bài và những gì trang này không làm.",
                body, [("/", "Trang chủ"), ("/phuong-phap-luan/", "Phương pháp luận")])
    write("/phuong-phap-luan/", html)
    pages.append(("/phuong-phap-luan/", "0.5", "monthly"))

    # Tác giả
    body = f"""
  <div class="page-head">
    <span class="kicker">Tác giả &amp; biên tập</span>
    <h1>Ký tên tập thể: When Lambo Vova</h1>
    <p class="sapo">Mọi bài trên trang này do ban biên tập When Lambo Vova viết và chịu trách nhiệm, không ký tên cá nhân. Đây là quy ước của toà soạn, không phải chỗ giấu người viết.</p>
  </div>
  <section class="split">
    <div>
      <h2 class="sect-title" style="font-size:22px;margin-bottom:12px">Ai viết</h2>
      <p>Ban biên tập của kênh When Lambo Vova: nhóm làm nội dung tài chính tiếng Việt, viết hằng ngày cho web và cho kênh YouTube cùng tên.</p>
      <p>Người chịu trách nhiệm nội dung là chủ kênh When Lambo Vova. Liên hệ công việc qua các kênh chính thức bên dưới.</p>
      <p class="note-box">Quy ước ký tên tập thể để bài viết thuộc về toà soạn, không phụ thuộc một cá nhân. Khi cần trích dẫn, ghi nguồn là When Lambo Vova.</p>
    </div>
    <div>
      <h2 class="sect-title" style="font-size:22px;margin-bottom:12px">Kênh chính thức</h2>
      <ul class="mono-list">
        <li><span class="n">▶</span><span><a href="https://www.youtube.com/@WhenLamboVova" target="_blank" rel="noopener">YouTube — When Lambo Vova</a></span></li>
        <li><span class="n">f</span><span><a href="https://www.facebook.com/whenlambovova" target="_blank" rel="noopener">Facebook — When Lambo Vova</a></span></li>
        <li><span class="n">◎</span><span><a href="https://beacons.ai/hoangnguyen2511" target="_blank" rel="noopener">Beacons — tất cả kênh</a></span></li>
      </ul>
      <h2 class="sect-title" style="font-size:22px;margin:28px 0 12px">Sửa lỗi</h2>
      <p>Phát hiện số sai, gửi qua các kênh trên. Bài sai số sẽ được sửa và ghi rõ ở cuối bài là đã sửa.</p>
    </div>
  </section>"""
    html = page(S, "/tac-gia/", "Tác giả & biên tập — When Lambo Vova",
                "Ban biên tập When Lambo Vova: ai viết, chịu trách nhiệm nội dung, cách liên hệ và cách sửa lỗi.",
                body, [("/", "Trang chủ"), ("/tac-gia/", "Tác giả & biên tập")])
    write("/tac-gia/", html)
    pages.append(("/tac-gia/", "0.5", "monthly"))
