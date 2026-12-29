#!/usr/bin/env python3
"""Chuẩn bị dữ liệu thật cho bản cải tổ: bài viết, kiến thức, video, giá, tâm lý thị trường.

Nguồn: repo whenlambovova/whenlambovova.github.io (clone ở /workspace/live-site).
"""
import json, os, re, shutil, collections

SRC = '/workspace/live-site'
OUT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(OUT, 'assets/img')
os.makedirs(IMG, exist_ok=True)

raw_news = json.load(open('/tmp/news-articles.json'))
know = json.load(open('/tmp/articles.json'))
vids = json.load(open(os.path.join(SRC, 'long.json')))
live = json.load(open(os.path.join(SRC, 'data/live.json')))
sent = json.load(open(os.path.join(SRC, 'data/sentiment.json')))

CATS = [
    (r'vn-index|hose|hnx|upcom|vn30|cổ phiếu|chứng khoán việt|thanh khoản|khối ngoại|niêm yết|bảng chính|giải chấp|chào bán', 'Chứng khoán VN'),
    (r'bitcoin|btc|ethereum|crypto|etf bitcoin|coinbase|binance|solana|altcoin|stablecoin|usdt|on-chain', 'Crypto'),
    (r'sjc|vàng|bạc|kim loại quý', 'Vàng bạc'),
    (r'tỷ giá|usd/vnd|ngoại tệ|dxy|eur/usd|nhân dân tệ|đồng yên', 'Tỷ giá'),
    (r'nasdaq|s&p|dow jones|phố wall|chứng khoán mỹ|fed|federal reserve|lợi suất|trái phiếu', 'Chứng khoán Mỹ'),
    (r'dầu|xăng|brent|wti|hàng hóa|thép|cà phê|gạo|heo', 'Hàng hóa'),
]


def cat_for(text):
    low = text.lower()
    for pat, name in CATS:
        if re.search(pat, low):
            return name
    return 'Kinh tế'


def split_body(body):
    """Tách đoạn Nhận định và đoạn Nguồn ra khỏi thân bài."""
    note = ''
    m = re.search(r'Nhận định\s*[:：]', body)
    if m:
        # đoạn chứa "Nhận định:" -> lấy từ mốc đó tới </p> gần nhất
        end = body.find('</p>', m.start())
        if end < 0:
            end = len(body)
        chunk = body[m.start():end]
        note = re.sub(r'^Nhận định\s*[:：]\s*', '', chunk).strip()
        # bỏ cả thẻ <p> mở nếu đoạn bắt đầu đúng ở đó
        start = m.start()
        p_open = body.rfind('<p>', 0, start)
        if p_open >= 0 and body[p_open:start].strip() in ('<p>', '<p><strong>', ''):
            start = p_open
        body = body[:start] + body[end + 4:]
    src_html = ''
    m = re.search(r'<p>\s*Nguồn\s*[:：].*?</p>\s*$', body, re.S)
    if m:
        src_html = m.group(0)
        body = body[:m.start()] + body[m.end():]
    return body.strip(), note, src_html.strip()


def local_image(name):
    if not name or name.startswith('http') or name.startswith('data:'):
        return name or ''
    p = os.path.join(SRC, name)
    if os.path.exists(p):
        base = os.path.basename(name)
        shutil.copy(p, os.path.join(IMG, base))
        return 'img/' + base
    return ''


news = []
missing = []
for a in raw_news:
    body, note, src_html = split_body(a['body'])
    img = local_image(a.get('image'))
    if not img:
        missing.append(a.get('image'))
    news.append(dict(
        id=a['id'], title=a['title'], summary=a['summary'], body=body, note=note,
        source_html=src_html, image=img, imageAlt=a.get('imageAlt', ''),
        captext=a.get('captext', ''), source=a.get('source', ''), link=a.get('link', ''),
        at=a['at'], cat=cat_for(a['title'] + ' ' + a['summary']), kind='tin'))
news.sort(key=lambda x: x['at'], reverse=True)

kn = []
for slug, v in know.items():
    img = local_image(v.get('image'))
    tag = v.get('tag', '')
    if tag.startswith('Bài học'):
        sect = 'bai-hoc'
    elif tag.startswith('Tin tức'):
        sect = 'nhan-dinh'
    else:
        sect = 'kien-thuc'
    body, note, src_html = split_body(v.get('body', ''))
    kn.append(dict(slug=slug, title=v.get('title', ''), intro=v.get('intro', ''), body=body,
                   note=note, source_html=src_html, image=img, captext=v.get('captext', ''),
                   tag=tag, date=v.get('date', ''), sect=sect))

json.dump(news, open(os.path.join(OUT, 'content/news.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(kn, open(os.path.join(OUT, 'content/knowledge.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(vids, open(os.path.join(OUT, 'content/videos.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(dict(live_at=live['at'], tickers=live['tickers'], vang=live.get('vang'),
               macro=live.get('macro'), fx=live.get('fx'), xau=live.get('xau'), xag=live.get('xag')),
          open(os.path.join(OUT, 'content/live.json'), 'w'), ensure_ascii=False, indent=1)
json.dump(sent, open(os.path.join(OUT, 'content/sentiment.json'), 'w'), ensure_ascii=False, indent=1)

print('news', len(news), 'with note', sum(1 for x in news if x['note']),
      'with source line', sum(1 for x in news if x['source_html']))
print('knowledge', len(kn), collections.Counter(x['sect'] for x in kn))
print('cats', collections.Counter(x['cat'] for x in news))
print('missing images', missing)
print('videos', len(vids['videos']))
