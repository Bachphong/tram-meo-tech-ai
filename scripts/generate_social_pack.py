#!/usr/bin/env python3
"""Xuất sẵn gói nội dung đăng Facebook, Instagram và kịch bản video ngắn Reels/TikTok từ từng bài viết."""

from __future__ import annotations

import json
import re
from pathlib import Path

from build_site import parse_post

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"
POSTS_DIR = ROOT / "content" / "posts"
OUT_DIR = ROOT / "output" / "social"


def extract_bullets(md_text: str, limit: int = 5) -> list[str]:
    bullets: list[str] = []
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("## "):
            bullets.append(s[3:].strip())
        elif s.startswith("- ") or re.match(r"^\d+\.\s+", s):
            cleaned = re.sub(r"^(-\s+|\d+\.\s+)", "", s)
            cleaned = re.sub(r"\*\*([^*]+)\*\*", r"\1", cleaned)
            if len(cleaned) <= 130:
                bullets.append(cleaned)
        if len(bullets) >= limit:
            break
    return bullets


def generate_all() -> None:
    site = json.loads((CONFIG_DIR / "site.json").read_text(encoding="utf-8-sig"))
    aff_links = json.loads((CONFIG_DIR / "affiliate_links.json").read_text(encoding="utf-8-sig")).get("links", {})
    base_url = site.get("base_url", "").rstrip("/")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    posts = [parse_post(p) for p in sorted(POSTS_DIR.glob("*.md"))]

    for post in posts:
        slug = post["slug"]
        pack_dir = OUT_DIR / slug
        pack_dir.mkdir(parents=True, exist_ok=True)

        bullets = extract_bullets(post["body_md"], limit=5)
        bullet_lines = "\n".join(f"✅ {b}" for b in bullets)

        post_url = f"{base_url}/posts/{slug}/" if base_url else f"[Link bài Blog: posts/{slug}/]"
        comment_links = []
        for aid in post["affiliate_ids"]:
            if aid in aff_links:
                item = aff_links[aid]
                link_str = f"{base_url}/go/{aid}/" if base_url else item["url"]
                comment_links.append(f"👉 {item['name']} ({item['price_hint']}): {link_str}")

        fb_hook = post["fb_hook"] or post["title"]
        fb_text = f"""{fb_hook}

{post['summary']}

Điểm chính rút gọn cho anh em:
{bullet_lines}

Anh em hay gặp tình trạng này không? Bình luận bên dưới để mình gửi chi tiết hoặc gợi ý cấu hình phù hợp nhé!

{post['ig_hashtags']}

---
[BÌNH LUẬN GHIM — DÁN DƯỚI COMMENT ĐỂ KHÔNG BỊ BÓP TƯƠNG TÁC]
📖 Xem bài hướng dẫn đầy đủ: {post_url}
{chr(10).join(comment_links) if comment_links else '👉 Xem kho công cụ chọn lọc tại link Bio.'}
"""
        (pack_dir / "facebook.txt").write_text(fb_text, encoding="utf-8")

        ig_text = f"""{fb_hook}

{post['summary']}

Tóm tắt nhanh:
{bullet_lines}

💾 Lưu lại bài này để dùng lúc cần!
🔗 Xem danh sách công cụ & phụ kiện chuẩn giá tại Link trên Bio.

{post['ig_hashtags']}
"""
        (pack_dir / "instagram.txt").write_text(ig_text, encoding="utf-8")

        video_hook = post["video_hook"] or fb_hook
        reels_script = f"""KỊCH BẢN VIDEO NGẮN (REELS / TIKTOK — 45 GIÂY)
Chủ đề: {post['title']}
Ảnh bìa gợi ý: assets/images/{post['image']}

[00:00 - 00:04 | HOOK — CHỮ TO GIỮA MÀN HÌNH]
Lời thoại: "{video_hook}"
Hình ảnh: Quay cận cảnh màn hình máy tính / góc bàn làm việc thật.

[00:05 - 00:35 | NỘI DUNG CHÍNH — 3 Ý GỌN]
{chr(10).join(f'- Ý {i}: {b}' for i, b in enumerate(bullets[:3], 1))}
Gợi ý dựng: Mỗi ý hiện chữ nổi 3-5 chữ + quay màn hình thao tác thực tế.

[00:36 - 00:45 | KÊU GỌI HÀNH ĐỘNG (CTA)]
Lời thoại: "Anh em muốn mình gửi danh sách chi tiết và link đồ chuẩn giá thì bấm lưu video hoặc xem ngay trong phần Bio / bình luận ghim nhé!"
"""
        (pack_dir / "reels_tiktok_script.txt").write_text(reels_script, encoding="utf-8")

    print(f"[OK] Đã xuất {len(posts)} gói bài mạng xã hội vào output/social/.")


if __name__ == "__main__":
    generate_all()
