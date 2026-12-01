# AI Content & Affiliate Studio

Hệ thống vận hành nội dung công nghệ + tiếp thị liên kết (Affiliate) gọn nhẹ, chạy thuần bằng Python chuẩn — sẵn sàng xuất web tĩnh lên **GitHub Pages (miễn phí)** và đóng gói bài đăng cho **Facebook / Instagram / TikTok Reels**.

## Cấu trúc thư mục

- `config/site.json`: Tên kênh, mô tả, thông tin mạng xã hội.
- `config/affiliate_links.json`: Kho link Affiliate tập trung (chỉ cần sửa link tại đây, toàn bộ web và bài mạng xã hội sẽ tự đồng bộ).
- `config/social_api.example.json`: Mẫu cấu hình Meta Graph API chính chủ để tự động đăng lên Facebook Page & Instagram Business.
- `content/posts/*.md`: Kho bài viết gốc (Markdown kèm metadata + mã sản phẩm affiliate).
- `assets/images/`: Ảnh bìa cho từng bài viết.
- `scripts/`:
  - `fetch_trends.py`: Quét tin công nghệ/AI mới nhất từ các nguồn RSS công khai lưu về `inbox/trends.json`.
  - `build_site.py`: Tạo website Blog Affiliate hoàn chỉnh vào thư mục `docs/` (kèm trang chuyển hướng `/go/<id>/` để dễ theo dõi & cập nhật link).
  - `generate_social_pack.py`: Xuất sẵn gói nội dung cho Facebook, Instagram và kịch bản video ngắn 45 giây vào `output/social/`.
  - `publish_meta.py`: Đăng bài lên Facebook Page / Instagram qua Meta Graph API (mặc định chạy thử `--dry-run`, chỉ đăng thật khi truyền `--live`).
  - `run_all.py`: Chạy toàn bộ quy trình 1 lệnh duy nhất.

## Cách chạy nhanh

```powershell
cd C:\Users\BTP\.gemini\antigravity\scratch\ai-affiliate-studio
python scripts/run_all.py
```

Xem trước website ngay trên máy:

```powershell
python -m http.server 8080 --directory docs
```

Sau đó mở trình duyệt tại `http://localhost:8080`.

## Quy trình đưa lên mạng thật (3 bước)

1. **Dán link Affiliate thật của anh** vào `config/affiliate_links.json` (từ Shopee Affiliate, TikTok Shop, AccessTrade hoặc SaaS Affiliate), rồi chạy lại `python scripts/run_all.py`.
2. **Đưa web lên GitHub Pages miễn phí:** Tạo 1 repo công khai trên GitHub, đẩy dự án này lên và bật **Settings -> Pages -> Source: main branch / `/docs` folder**.
3. **Đăng Facebook / Instagram:**
   - Cách nhanh: Mở thư mục `output/social/` lấy bài + ảnh đăng lên Page/IG.
   - Cách tự động 100%: Tạo file `config/social_api.json` theo mẫu `social_api.example.json` rồi chạy `python scripts/publish_meta.py --post 01-meo-tang-toc-windows-11 --live`.
