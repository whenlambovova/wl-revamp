# When Lambo Vova — bản cải tổ giao diện

Bản dựng thử cấu trúc mới cho web When Lambo Vova, chạy tĩnh trên GitHub Pages.
Web chính vẫn ở https://whenlambovova.github.io/ — repo này không đụng vào web chính.

## Đang xem gì

- Toàn bộ bài viết, ảnh, số liệu lấy từ web hiện tại (131 bài tin, 48 bài kiến thức và bài học quá khứ).
- Giá crypto lấy trực tiếp từ CoinGecko, cùng nguồn web hiện tại dùng; vàng, bạc, tỷ giá, chỉ số lấy từ dữ liệu web hiện tại kèm mốc thời gian.
- Phần đặt lệnh của sàn thử chưa nối trong bản mẫu này; trang Giao dịch demo ghi rõ và dẫn về web chính.

## Cấu trúc

- `index.html`, `tin/`, `kien-thuc/`, `bai-hoc-qua-khu/`, `tam-ly-thi-truong/`, `bang-gia/`, `giao-dich-demo/`, `video/`, `gioi-thieu/`, `phuong-phap-luan/`, `tac-gia/`
- `sitemap.xml`, `robots.txt`, `404.html`
- `assets/` — CSS, JS, ảnh, favicon
- `_source/` — mã dựng trang và dữ liệu đầu vào (không phục vụ trực tiếp)

## Dựng lại

```bash
cd _source && python3 build.py
```
