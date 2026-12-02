#!/usr/bin/env python3
"""Tạo bộ ảnh Infographic dọc 4:5 (1080x1350) chuẩn bảng tin Facebook & Threads/Zalo
để tăng lượt Lưu (Save) và Chia sẻ (Share) tự nhiên — không chèn link vào caption.
"""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "output" / "infographics"
W, H = 1080, 1350

FONT_BOLD = Path(r"C:\Windows\Fonts\segoeuib.ttf")
FONT_REG = Path(r"C:\Windows\Fonts\segoeui.ttf")
if not FONT_BOLD.exists():
    FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")
if not FONT_REG.exists():
    FONT_REG = Path(r"C:\Windows\Fonts\arial.ttf")


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = f"{cur} {w}".strip()
        bb = draw.textbbox((0, 0), t, font=font)
        if bb[2] - bb[0] <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render_infographic(spec: dict) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_png = OUT_DIR / spec["filename"]

    im = Image.new("RGB", (W, H), (9, 15, 31))
    d = ImageDraw.Draw(im)
    accent = spec["accent"]

    # Gradient background
    for y in range(0, H, 3):
        frac = y / H
        r = int(9 + 14 * (1 - frac))
        g = int(15 + 22 * (1 - frac))
        b = int(31 + 36 * (1 - frac))
        d.rectangle((0, y, W, y + 3), fill=(r, g, b))

    f_tag = load_font(FONT_BOLD, 30)
    f_title = load_font(FONT_BOLD, 56)
    f_sub = load_font(FONT_REG, 30)
    f_num = load_font(FONT_BOLD, 34)
    f_item_t = load_font(FONT_BOLD, 34)
    f_item_d = load_font(FONT_REG, 27)
    f_foot = load_font(FONT_BOLD, 28)

    # Top pill badge
    tag_txt = spec["badge"]
    tb = d.textbbox((0, 0), tag_txt, font=f_tag)
    tw = tb[2] - tb[0]
    d.rounded_rectangle((64, 54, 64 + tw + 48, 110), radius=28, fill=accent)
    d.text((88, 64), tag_txt, font=f_tag, fill=(8, 14, 28))

    # Top-right save prompt
    save_txt = "LƯU LẠI DÙNG NGAY"
    sb = d.textbbox((0, 0), save_txt, font=f_tag)
    sw = sb[2] - sb[0]
    d.rounded_rectangle((W - 64 - sw - 36, 54, W - 64, 110), radius=28, outline=(148, 163, 184), width=2)
    d.text((W - 64 - sw - 18, 64), save_txt, font=f_tag, fill=(226, 232, 240))

    # Main Title
    y = 136
    for line in wrap(d, spec["title"], f_title, W - 128)[:2]:
        d.text((64, y), line, font=f_title, fill=(255, 255, 255))
        y += 68

    y += 8
    for line in wrap(d, spec["subtitle"], f_sub, W - 128)[:2]:
        d.text((64, y), line, font=f_sub, fill=(165, 185, 218))
        y += 40

    # Cards for items (4 items)
    y = 345
    card_h = 200
    gap = 22
    for idx, item in enumerate(spec["items"][:4], 1):
        d.rounded_rectangle((64, y, W - 64, y + card_h), radius=26, fill=(18, 29, 56), outline=(42, 65, 112), width=2)
        # Number circle
        d.rounded_rectangle((90, y + 28, 164, y + 102), radius=20, fill=accent)
        nb = d.textbbox((0, 0), f"0{idx}", font=f_num)
        d.text((127 - (nb[2] - nb[0]) // 2, y + 43), f"0{idx}", font=f_num, fill=(8, 14, 28))

        # Item title & body
        tx = 192
        ty = y + 24
        for ln in wrap(d, item["h"], f_item_t, W - tx - 90)[:1]:
            d.text((tx, ty), ln, font=f_item_t, fill=(255, 255, 255))
        ty += 48
        for ln in wrap(d, item["d"], f_item_d, W - tx - 90)[:3]:
            d.text((tx, ty), ln, font=f_item_d, fill=(203, 213, 225))
            ty += 37

        y += card_h + gap

    # Footer bar with CTA & Brand Watermark
    d.rounded_rectangle((64, H - 118, W - 64, H - 40), radius=24, fill=(20, 38, 72), outline=accent, width=2)
    foot_txt = spec["footer"]
    fb = d.textbbox((0, 0), foot_txt, font=f_foot)
    d.text(((W - (fb[2] - fb[0])) // 2, H - 96), foot_txt, font=f_foot, fill=(224, 242, 254))

    im.save(out_png, quality=95)
    print(f"[OK] Infographic: {out_png.name}")
    return out_png


SPECS = [
    {
        "filename": "info_01_don_o_c_windows11.png",
        "badge": "MẸO WINDOWS 11",
        "accent": (56, 189, 248),
        "title": "Ổ C Báo Đỏ? 4 Bước Dọn Ngay 20GB",
        "subtitle": "Chuẩn Microsoft — không cài phần mềm lạ, không mất dữ liệu cá nhân.",
        "items": [
            {"h": "Disk Cleanup -> Clean up system files", "d": "Tích chọn Windows Update Cleanup để xóa file cập nhật cũ (trống ngay 3–15GB)."},
            {"h": "Xóa sạch thư mục %temp%", "d": "Bấm Windows + R -> gõ %temp% -> Ctrl+A -> Shift+Delete (gặp file đang chạy bấm Skip)."},
            {"h": "Bật Storage Sense tự dọn mỗi tuần", "d": "Settings -> System -> Storage -> Bật Storage Sense & kiểm tra mục Downloads."},
            {"h": "Ổ 128–256GB hay đầy lại?", "d": "Nâng cấp SSD NVMe Gen 4 1TB (KIOXIA 5000MB/s, BH 5 năm) máy nhanh gấp nhiều lần."},
        ],
        "footer": "TRẠM MẸO TECH & AI  •  Xem link SSD Mall ở Bình luận đầu tiên!",
    },
    {
        "filename": "info_02_setup_chong_moi_mat.png",
        "badge": "GÓC LÀM VIỆC",
        "accent": (251, 191, 36),
        "title": "4 Món Nhỏ Cứu Mắt & Đỡ Đau Cổ Khi Làm Đêm",
        "subtitle": "Dân văn phòng, IT, sinh viên ngồi máy 8 tiếng/ngày nên lưu ngay.",
        "items": [
            {"h": "Đèn treo màn hình LYMAX (~519K)", "d": "Chiếu sáng bất đối xứng xuống bàn phím, không lóa màn hình, 3 màu dịu mắt."},
            {"h": "Giá đỡ laptop nhôm DELI (~177K)", "d": "Nâng màn hình ngang tầm mắt chống gù lưng, thoáng đáy tản nhiệt tốt hơn hẳn."},
            {"h": "Bàn phím cơ không dây AULA F75 (~1.18M)", "d": "Gasket mount gõ êm tay, 3 chế độ kết nối, pin 4000mAh dùng cả tuần."},
            {"h": "Hub Type-C UGREEN 7-in-1 (~820K)", "d": "Vỏ nhôm tản nhiệt, hỗ trợ sạc PD 100W an toàn cho main laptop mỏng."},
        ],
        "footer": "TRẠM MẸO TECH & AI  •  Kho deal Shopee Mall đã lọc kỹ ở Bình luận!",
    },
    {
        "filename": "info_03_toi_uu_ai_bao_mat.png",
        "badge": "BẢO MẬT & AI 2026",
        "accent": (52, 211, 153),
        "title": "4 Nguyên Tắc Dùng AI Không Lo Lộ Dữ Liệu",
        "subtitle": "Cách dùng ChatGPT, Gemini, Claude hiệu quả mà vẫn bảo vệ thông tin riêng tư.",
        "items": [
            {"h": "Tắt dùng lịch sử để huấn luyện AI", "d": "Vào Data Controls (ChatGPT) / Gemini Activity / Google AI Opt-out tắt chia sẻ dữ liệu."},
            {"h": "Che thông tin nhạy cảm trước khi dán", "d": "Thay tên thật, SĐT, mã số thuế bằng [Khách A], [Số X] trước khi nhờ AI sửa văn bản."},
            {"h": "Dùng Temporary Chat cho việc nội bộ", "d": "Các đoạn xử lý số liệu công ty nên mở chế độ chat tạm thời không lưu lịch sử."},
            {"h": "Sao lưu chuẩn 3-2-1", "d": "Giữ 1 bản trên SSD máy tính, 1 bản Cloud (Notion/Drive) và 1 bản ổ cứng dự phòng."},
        ],
        "footer": "TRẠM MẸO TECH & AI  •  Theo dõi Fanpage để nhận mẹo Tech & AI mỗi ngày!",
    },
    {
        "filename": "info_04_chon_ban_phim_aula_f75.png",
        "badge": "REVIEW THẬT",
        "accent": (167, 139, 250),
        "title": "AULA F75 Hơn 1 Triệu: Ai Nên Mua & Không Nên?",
        "subtitle": "Tóm tắt thẳng thắn ưu nhược điểm mẫu phím cơ 2.000+ lượt bán/tháng.",
        "items": [
            {"h": "Ưu điểm: Gõ êm & trầm ngay khi mở hộp", "d": "Có sẵn Gasket Mount + foam lót hãng, mua về gõ luôn không cần biết mod."},
            {"h": "Ưu điểm: 3 Mode + Pin 4000mAh + Núm xoay", "d": "Kết nối dây, 2.4GHz và Bluetooth 3 thiết bị, chỉnh âm lượng cực nhanh."},
            {"h": "Nhược điểm: Không có cụm phím số Numpad", "d": "Nếu làm kế toán nhập số cả ngày nên cân nhắc phím full-size hoặc numpad rời."},
            {"h": "Mẹo chọn shop tránh hàng giả", "d": "Ưu tiên Shopee Yêu Thích/Mall >4.9 sao, có bảo hành rõ ràng (link dưới bình luận)."},
        ],
        "footer": "TRẠM MẸO TECH & AI  •  Bạn đang dùng phím gì? Comment bên dưới nhé!",
    },
]


def main() -> None:
    for s in SPECS:
        render_infographic(s)
    print(f"[DONE] Đã xuất {len(SPECS)} ảnh Infographic 4:5 vào {OUT_DIR}")


if __name__ == "__main__":
    main()
