#!/usr/bin/env python3
"""Tự động dựng video ngắn dọc 9:16 (1080x1920 MP4) có giọng đọc AI tiếng Việt (edge-tts)
và khung hình chuyển khớp từng câu thoại — sẵn sàng đăng Facebook Reels, TikTok, YouTube Shorts.
"""

from __future__ import annotations

import asyncio
import json
import re
import subprocess
import tempfile
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = ROOT / "assets" / "images"
OUT_DIR = ROOT / "output" / "videos"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

W, H = 1080, 1920
VOICE = "vi-VN-NamMinhNeural"
RATE = "+12%"

FONT_BOLD = Path(r"C:\Windows\Fonts\segoeuib.ttf")
FONT_REG = Path(r"C:\Windows\Fonts\segoeui.ttf")
if not FONT_BOLD.exists():
    FONT_BOLD = Path(r"C:\Windows\Fonts\arialbd.ttf")
if not FONT_REG.exists():
    FONT_REG = Path(r"C:\Windows\Fonts\arial.ttf")


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=size)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        test = f"{cur} {w}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def make_rounded_cover(img_path: Path, target_w: int, target_h: int, radius: int = 36) -> Image.Image:
    im = Image.open(img_path).convert("RGB")
    src_w, src_h = im.size
    scale = max(target_w / src_w, target_h / src_h)
    nw, nh = int(src_w * scale), int(src_h * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - target_w) // 2
    top = (nh - target_h) // 2
    im = im.crop((left, top, left + target_w, top + target_h)).convert("RGBA")

    mask = Image.new("L", (target_w, target_h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, target_w, target_h), radius=radius, fill=255)
    im.putalpha(mask)
    return im


def render_slide(
    cover_path: Path,
    badge: str,
    headline: str,
    subtext: str,
    cta: str,
    step_idx: int,
    total_steps: int,
    out_png: Path,
) -> None:
    # Dark navy vertical gradient background
    bg = Image.new("RGB", (W, H), (8, 15, 32))
    draw = ImageDraw.Draw(bg)
    for y in range(0, H, 4):
        frac = y / H
        r = int(10 + 14 * (1 - abs(frac - 0.35)))
        g = int(18 + 26 * (1 - abs(frac - 0.35)))
        b = int(38 + 44 * (1 - abs(frac - 0.35)))
        draw.rectangle((0, y, W, y + 4), fill=(r, g, b))

    bg_rgba = bg.convert("RGBA")
    draw = ImageDraw.Draw(bg_rgba)

    f_brand = load_font(FONT_BOLD, 34)
    f_badge = load_font(FONT_BOLD, 36)
    f_head = load_font(FONT_BOLD, 60)
    f_sub = load_font(FONT_REG, 40)
    f_cta = load_font(FONT_BOLD, 34)

    # Top brand header pill
    brand_txt = "TRẠM MẸO TECH & AI"
    bb = draw.textbbox((0, 0), brand_txt, font=f_brand)
    bw = bb[2] - bb[0]
    px = (W - bw) // 2
    draw.rounded_rectangle((px - 34, 86, px + bw + 34, 150), radius=32, fill=(18, 34, 66, 235), outline=(56, 189, 248, 220), width=3)
    draw.text((px, 98), brand_txt, font=f_brand, fill=(125, 211, 252, 255))

    # Cover image with glowing border
    cov_w, cov_h = 940, 540
    cov_x, cov_y = (W - cov_w) // 2, 195
    draw.rounded_rectangle((cov_x - 6, cov_y - 6, cov_x + cov_w + 6, cov_y + cov_h + 6), radius=40, outline=(56, 189, 248, 180), width=5)
    cov = make_rounded_cover(cover_path, cov_w, cov_h, radius=36)
    bg_rgba.alpha_composite(cov, (cov_x, cov_y))

    # Main content card
    card_x1, card_y1, card_x2, card_y2 = 64, 790, W - 64, 1520
    draw.rounded_rectangle((card_x1, card_y1, card_x2, card_y2), radius=36, fill=(17, 27, 52, 240), outline=(45, 70, 120, 220), width=3)
    # Left glowing accent bar
    draw.rounded_rectangle((card_x1 + 26, card_y1 + 40, card_x1 + 40, card_y2 - 40), radius=7, fill=(56, 189, 248, 255))

    # Badge pill inside card
    bx1 = card_x1 + 72
    by1 = card_y1 + 46
    b_box = draw.textbbox((0, 0), badge, font=f_badge)
    draw.rounded_rectangle((bx1, by1, bx1 + (b_box[2] - b_box[0]) + 44, by1 + 60), radius=30, fill=(251, 191, 36, 255))
    draw.text((bx1 + 22, by1 + 8), badge, font=f_badge, fill=(10, 18, 36, 255))

    # Headline
    tx = card_x1 + 72
    ty = by1 + 92
    max_tw = card_x2 - tx - 46
    for line in wrap_text(draw, headline, f_head, max_tw)[:4]:
        draw.text((tx, ty), line, font=f_head, fill=(255, 255, 255, 255))
        ty += 76

    # Subtext
    ty += 26
    for line in wrap_text(draw, subtext, f_sub, max_tw)[:5]:
        draw.text((tx, ty), line, font=f_sub, fill=(203, 213, 225, 255))
        ty += 56

    # Bottom CTA pill
    cta_y1, cta_y2 = 1575, 1695
    draw.rounded_rectangle((74, cta_y1, W - 74, cta_y2), radius=30, fill=(56, 189, 248, 255))
    cta_lines = wrap_text(draw, cta, f_cta, W - 200)
    cy = cta_y1 + (120 - len(cta_lines) * 44) // 2 - 4
    for line in cta_lines[:2]:
        lb = draw.textbbox((0, 0), line, font=f_cta)
        lw = lb[2] - lb[0]
        draw.text(((W - lw) // 2, cy), line, font=f_cta, fill=(7, 16, 33, 255))
        cy += 44

    # Progress bar at very bottom
    bar_x1, bar_x2, bar_y = 90, W - 90, 1765
    draw.rounded_rectangle((bar_x1, bar_y, bar_x2, bar_y + 14), radius=7, fill=(30, 46, 82, 255))
    fill_x = bar_x1 + int((bar_x2 - bar_x1) * ((step_idx + 1) / total_steps))
    draw.rounded_rectangle((bar_x1, bar_y, fill_x, bar_y + 14), radius=7, fill=(52, 211, 153, 255))

    bg_rgba.convert("RGB").save(out_png, quality=95)


async def _edge_synth(text: str, out_mp3: Path) -> None:
    comm = edge_tts.Communicate(text, VOICE, rate=RATE)
    await comm.save(str(out_mp3))


def synth_tts(text: str, out_mp3: Path) -> bool:
    """Trả về True nếu dùng edge_tts (đã chỉnh tốc độ), False nếu dùng gTTS (cần atempo=1.22)."""
    try:
        asyncio.run(_edge_synth(text, out_mp3))
        if out_mp3.exists() and out_mp3.stat().st_size > 500:
            return True
    except Exception:
        pass
    from gtts import gTTS
    raw_mp3 = out_mp3.with_suffix(".raw.mp3")
    gTTS(text=text, lang="vi", slow=False).save(str(raw_mp3))
    subprocess.run(
        [FFMPEG, "-y", "-i", str(raw_mp3), "-filter:a", "atempo=1.22", str(out_mp3)],
        check=True,
        capture_output=True,
    )
    raw_mp3.unlink(missing_ok=True)
    return False


def get_audio_duration(audio_path: Path) -> float:
    res = subprocess.run(
        [FFMPEG, "-i", str(audio_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr)
    if not m:
        return 3.5
    h, mn, s = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return h * 3600 + mn * 60 + s


def build_video(spec: dict) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_mp4 = OUT_DIR / spec["filename"]
    cover_path = IMG_DIR / spec["cover"]
    scenes = spec["scenes"]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        seg_files: list[Path] = []

        for idx, sc in enumerate(scenes):
            png_path = tmp_dir / f"slide_{idx:02d}.png"
            mp3_path = tmp_dir / f"voice_{idx:02d}.mp3"
            seg_path = tmp_dir / f"seg_{idx:02d}.mp4"

            render_slide(
                cover_path=cover_path,
                badge=sc["badge"],
                headline=sc["headline"],
                subtext=sc["subtext"],
                cta=spec["cta"],
                step_idx=idx,
                total_steps=len(scenes),
                out_png=png_path,
            )
            synth_tts(sc["voice"], mp3_path)
            dur = get_audio_duration(mp3_path) + 0.30

            # Build synchronized segment with subtle smooth zoom/still encoding
            cmd = [
                FFMPEG, "-y",
                "-loop", "1", "-i", str(png_path),
                "-i", str(mp3_path),
                "-t", f"{dur:.3f}",
                "-vf", "scale=1080:1920,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-r", "30",
                "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
                "-shortest",
                str(seg_path),
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            seg_files.append(seg_path)

        concat_txt = tmp_dir / "concat.txt"
        concat_txt.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in seg_files) + "\n",
            encoding="utf-8",
        )
        subprocess.run(
            [
                FFMPEG, "-y",
                "-f", "concat", "-safe", "0", "-i", str(concat_txt),
                "-c", "copy", "-movflags", "+faststart",
                str(out_mp4),
            ],
            check=True,
            capture_output=True,
        )

    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"[OK] Đã xuất video: {out_mp4.name} ({size_mb:.2f} MB)")
    return out_mp4


VIDEO_SPECS = [
    {
        "filename": "video_01_windows_11.mp4",
        "cover": "cover-windows-speed.jpg",
        "cta": "Xem link SSD/RAM Mall & bài chi tiết ở Bình luận / Bio!",
        "scenes": [
            {
                "badge": "MẸO WINDOWS 11",
                "headline": "Máy tính ì ạch, mở Chrome là giật?",
                "subtext": "Đừng vội cài phần mềm dọn rác! Thử ngay 4 nút có sẵn này trong 60 giây.",
                "voice": "Máy Windows 11 của bạn tự dưng chậm rì, mở vài tab trình duyệt đã giật? Đừng vội tải phần mềm dọn rác nặng máy, bật tắt ngay bốn mục có sẵn này nhé!",
            },
            {
                "badge": "BƯỚC 1 / 4",
                "headline": "Tắt App tự khởi động ngầm",
                "subtext": "Bấm Ctrl + Shift + Esc -> Startup apps -> Disable các ứng dụng không cần thiết.",
                "voice": "Thứ nhất, bấm tổ hợp phím Control Shift Escape mở Task Manager, vào mục Startup apps và tắt hết các ứng dụng không cần chạy ngay khi mở máy.",
            },
            {
                "badge": "BƯỚC 2 / 4",
                "headline": "Bật Storage Sense tự dọn rác",
                "subtext": "Vào Settings -> System -> Storage -> Bật Storage Sense để Windows tự xóa file tạm.",
                "voice": "Thứ hai, vào Settings, chọn System, Storage và bật Storage Sense để Windows tự động dọn sạch bộ nhớ đệm và file tạm mỗi tuần.",
            },
            {
                "badge": "BƯỚC 3 / 4",
                "headline": "Chuyển nguồn sang Best Performance",
                "subtext": "Settings -> Power & battery -> Power mode -> Chọn Best performance khi cắm sạc.",
                "voice": "Thứ ba, khi cắm sạc làm việc, vào Power and battery chuyển chế độ nguồn sang Best Performance để mở khóa hết hiệu năng CPU.",
            },
            {
                "badge": "BƯỚC 4 / 4",
                "headline": "Kiểm tra nút thắt SSD & RAM",
                "subtext": "Nếu Disk luôn 100% hoặc RAM trên 85%, nâng lên SSD NVMe + 16GB RAM sẽ khác biệt rõ rệt!",
                "voice": "Cuối cùng, nếu mở Task Manager thấy ổ đĩa luôn đầy một trăm phần trăm hoặc RAM trên tám lăm phần trăm, nâng lên ổ SSD NVMe và mười sáu ghi RAM là đáng tiền nhất. Mình để link đồ chính hãng Shopee Mall ngay dưới bình luận nhé!",
            },
        ],
    },
    {
        "filename": "video_02_phu_kien_ban_lam_viec.mp4",
        "cover": "cover-desk-setup.jpg",
        "cta": "Link 4 món Shopee Mall chuẩn giá ở ngay Bình luận / Bio!",
        "scenes": [
            {
                "badge": "SETUP GÓC MÁY",
                "headline": "4 món phụ kiện máy tính đáng mua nhất từ 177K",
                "subtext": "Gọn bàn, đỡ mỏi cổ, đỡ cay mắt khi ngồi làm việc 6–8 tiếng mỗi ngày.",
                "voice": "Ngồi máy tính sáu đến tám tiếng mỗi ngày mà hay đau vai gáy, cay mắt? Đừng mua đồ trang trí vô ích, ưu tiên đúng bốn món phụ kiện thực dụng từ một trăm bảy bảy nghìn này trước!",
            },
            {
                "badge": "MÓN 1 — ~177K",
                "headline": "Giá đỡ Laptop hợp kim nhôm DELI",
                "subtext": "Nâng màn hình ngang tầm mắt, gõ đỡ mỏi cổ, tản nhiệt thoáng hơn 5–8 độ.",
                "voice": "Đầu tiên là giá đỡ laptop hợp kim nhôm của Deli, giá chỉ khoảng một trăm bảy mươi bảy nghìn. Nâng màn hình ngang tầm mắt đỡ mỏi cổ và giúp máy tản nhiệt mát hơn hẳn.",
            },
            {
                "badge": "MÓN 2 — ~519K",
                "headline": "Đèn treo màn hình chống chói LYMAX",
                "subtext": "Chiếu sáng rõ bàn phím mà không hắt bóng màn hình, chỉnh được 3 màu ánh sáng.",
                "voice": "Thứ hai là đèn treo màn hình Lymax chống chói, chiếu sáng thẳng xuống bàn phím mà không hắt vào mắt, tiết kiệm sạch diện tích mặt bàn.",
            },
            {
                "badge": "MÓN 3 — ~820K",
                "headline": "Hub Type-C UGREEN 7-in-1 PD 100W",
                "subtext": "Cắm 1 dây ra màn 4K, sạc nhanh 100W, đủ cổng USB cho chuột và ổ cứng rời.",
                "voice": "Thứ ba là Hub chuyển đổi Type-C Ugreen bảy trong một vỏ nhôm, cắm một dây duy nhất ra màn hình bốn ca và sạc nhanh một trăm oát cực gọn.",
            },
            {
                "badge": "MÓN 4 — ~1.18TR",
                "headline": "Bàn phím cơ không dây AULA F75",
                "subtext": "Layout 75% gọn gàng, 3 chế độ kết nối, pin 4000mAh gõ cực êm tay.",
                "voice": "Cuối cùng là bàn phím cơ không dây Aula ép bảy lăm, layout nhỏ gọn ba chế độ kết nối giúp mặt bàn cực sạch. Anh em xem link gian hàng Shopee Mall chuẩn giá ngay dưới bình luận nhé!",
            },
        ],
    },
    {
        "filename": "video_03_google_ai_privacy.mp4",
        "cover": "cover-ai-tools.jpg",
        "cta": "Lưu video & xem thêm mẹo công nghệ tại Trạm Mẹo Tech & AI!",
        "scenes": [
            {
                "badge": "TIN NÓNG CÔNG NGHỆ",
                "headline": "Tắt Google dùng lịch sử tìm kiếm dạy AI",
                "subtext": "Mà vẫn giữ nguyên lịch sử tìm kiếm cũ tiện tra cứu — làm trong 30 giây!",
                "voice": "Tin nóng công nghệ! Google vừa cho phép tắt riêng việc dùng lịch sử tìm kiếm để huấn luyện AI mà không làm mất lịch sử cũ của bạn. Kiểm tra ngay trong ba mươi giây nhé!",
            },
            {
                "badge": "BƯỚC 1",
                "headline": "Mở myactivity.google.com",
                "subtext": "Truy cập trực tiếp trên điện thoại hoặc máy tính đã đăng nhập tài khoản Google.",
                "voice": "Bước một, mở trình duyệt và truy cập địa chỉ myactivity chấm google chấm com trên điện thoại hoặc máy tính của bạn.",
            },
            {
                "badge": "BƯỚC 2",
                "headline": "Vào mục Web & App Activity",
                "subtext": "Mở phần Hoạt động trên web và ứng dụng trong mục Dữ liệu và quyền riêng tư.",
                "voice": "Bước hai, chọn mục Hoạt động trên web và ứng dụng nằm trong phần Dữ liệu và quyền riêng tư.",
            },
            {
                "badge": "BƯỚC 3",
                "headline": "Gạt tắt chia sẻ dữ liệu huấn luyện AI",
                "subtext": "Kết hợp bật bảo mật 2 lớp bằng ứng dụng Authenticator để tài khoản an toàn hơn.",
                "voice": "Bước ba, tìm mục chia sẻ dữ liệu cải thiện AI và gạt tắt đi, đồng thời nhớ bật xác minh hai bước để bảo vệ tài khoản an toàn hơn. Lưu video và theo dõi Trạm Mẹo Tech để nhận thêm mẹo hay mỗi ngày nhé!",
            },
        ],
    },
    {
        "filename": "video_04_cong_cu_ai.mp4",
        "cover": "cover-ai-tools.jpg",
        "cta": "Lưu combo 4 công cụ & xem chi tiết tại Bio Trạm Mẹo Tech!",
        "scenes": [
            {
                "badge": "CÔNG CỤ AI MIỄN PHÍ",
                "headline": "Đừng tốn tiền mua chục gói AI rời rạc!",
                "subtext": "Chỉ cần kết hợp đúng 4 công cụ có bản miễn phí này là làm việc nhanh gấp đôi.",
                "voice": "Đừng tốn cả triệu mỗi tháng mua hàng chục ứng dụng AI rời rạc! Chỉ cần kết hợp đúng bộ bốn công cụ có bản miễn phí này là đủ xử lý tám mươi phần trăm việc văn phòng và làm nội dung mỗi ngày.",
            },
            {
                "badge": "CÔNG CỤ 1 & 2",
                "headline": "Trợ lý AI nghiên cứu + Kho Notion",
                "subtext": "Tóm tắt tài liệu, lên dàn ý nhanh rồi lưu lịch nội dung gọn gàng vào Notion.",
                "voice": "Đầu tiên, dùng trợ lý AI tổng hợp để tóm tắt tài liệu và lên dàn ý bài viết, sau đó lưu toàn bộ ý tưởng và lịch đăng bài tập trung vào Notion hoàn toàn miễn phí.",
            },
            {
                "badge": "CÔNG CỤ 3 & 4",
                "headline": "Thiết kế Canva + Tự động hóa",
                "subtext": "Dựng ảnh bìa đồng bộ trong 5 phút và để AI lo phần nháp, bạn giữ góc nhìn thật!",
                "voice": "Tiếp theo, dùng Canva để dựng ảnh bìa đồng bộ chỉ trong năm phút. Nhớ nguyên tắc vàng: để AI làm tám mươi phần trăm phần nháp, còn bạn thêm hai mươi phần trăm trải nghiệm thực tế để giữ chân người xem lâu dài nhé!",
            },
        ],
    },
    {
        "filename": "video_05_san_sale_cuoi_nam.mp4",
        "cover": "cover-desk-setup.jpg",
        "cta": "Xem Kho Deal Shopee Mall chuẩn giá ở Bình luận / Bio!",
        "scenes": [
            {
                "badge": "MẸO SĂN SALE 12.12",
                "headline": "Đồ công nghệ giảm 50% có rẻ thật không?",
                "subtext": "Kiểm tra ngay 3 nguyên tắc này trước khi bấm thanh toán dịp sale cuối năm!",
                "voice": "Mùa sale cuối năm giảm năm mươi phần trăm tràn ngập khắp sàn, nhưng làm sao biết món nào rẻ thật hay bị nâng giá gốc lên rồi mới giảm? Nhớ ngay ba nguyên tắc này trước khi chốt đơn nhé!",
            },
            {
                "badge": "NGUYÊN TẮC 1 & 2",
                "headline": "Chọn Shopee Mall & Áp chồng 3 tầng mã",
                "subtext": "Linh kiện SSD, RAM, Hub Type-C luôn ưu tiên Mall + chồng mã Shop, mã Sàn, Freeship.",
                "voice": "Một là với ổ cứng SSD, thanh RAM hay Hub chuyển đổi, luôn ưu tiên gian hàng chính hãng Mall để bảo hành chuẩn. Hai là luôn áp chồng đủ ba tầng voucher gồm mã của Shop, mã toàn sàn theo khung giờ và mã miễn phí vận chuyển.",
            },
            {
                "badge": "NGUYÊN TẮC 3",
                "headline": "Đọc đánh giá 2–3 sao có ảnh thật trước!",
                "subtext": "Xem kỹ nhược điểm thực tế trước khi mua. Kho Deal Mall chọn lọc có sẵn ở Bio!",
                "voice": "Ba là hãy lọc đọc bình luận hai đến ba sao kèm ảnh chụp thực tế để biết rõ nhược điểm sản phẩm trước khi mua. Mình đã lọc sẵn danh sách phụ kiện Mall chuẩn giá ngay dưới bình luận và trên Bio cho anh em tiện tham khảo nhé!",
            },
        ],
    },
]


def main() -> None:
    for spec in VIDEO_SPECS:
        out_p = OUT_DIR / spec["filename"]
        if out_p.exists() and out_p.stat().st_size > 100_000:
            print(f"[SKIP] Đã có sẵn: {out_p.name} ({out_p.stat().st_size / (1024*1024):.2f} MB)")
            continue
        build_video(spec)
    print(f"\nHOÀN TẤT! Đã sẵn sàng đủ {len(VIDEO_SPECS)} video dọc 9:16 tại: {OUT_DIR}")


if __name__ == "__main__":
    main()
