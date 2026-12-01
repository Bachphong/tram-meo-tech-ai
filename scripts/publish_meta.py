#!/usr/bin/env python3
"""Đăng bài chính chủ lên Facebook Page & Instagram Business qua Meta Graph API.
Mặc định chạy chế độ kiểm thử (--dry-run). Chỉ đăng thật khi truyền --live.
"""

from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT / "config" / "social_api.json"
SOCIAL_OUT = ROOT / "output" / "social"
GRAPH_API = "https://graph.facebook.com/v21.0"


def post_form(url: str, data: dict) -> dict:
    encoded = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(url, data=encoded, method="POST")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def split_fb_post_and_comment(raw_text: str) -> tuple[str, str]:
    marker = "[BÌNH LUẬN GHIM"
    if marker in raw_text:
        main_part, rest = raw_text.split(marker, 1)
        main_part = main_part.rstrip("-\n \t")
        comment_lines = rest.splitlines()[1:]
        return main_part.strip(), "\n".join(comment_lines).strip()
    return raw_text.strip(), ""


def main() -> None:
    parser = argparse.ArgumentParser(description="Đăng bài lên Facebook Page / Instagram qua Meta Graph API")
    parser.add_argument("--post", required=True, help="Slug bài viết trong output/social/<slug>")
    parser.add_argument("--live", action="store_true", help="Thực sự đăng bài lên mạng xã hội (bỏ qua dry-run)")
    args = parser.parse_args()

    pack_dir = SOCIAL_OUT / args.post
    if not pack_dir.exists():
        raise SystemExit(f"Không tìm thấy gói bài: {pack_dir}. Hãy chạy `python scripts/run_all.py` trước.")

    fb_raw = (pack_dir / "facebook.txt").read_text(encoding="utf-8")
    fb_message, fb_comment = split_fb_post_and_comment(fb_raw)
    ig_caption = (pack_dir / "instagram.txt").read_text(encoding="utf-8")

    if not args.live:
        print("=== CHẾ ĐỘ CHẠY THỬ (DRY-RUN) — CHƯA ĐĂNG LÊN MẠNG ===")
        print("\n[Facebook Post Preview]\n" + fb_message[:400] + ("..." if len(fb_message) > 400 else ""))
        print("\n[Facebook Pinned Comment Preview]\n" + fb_comment)
        print("\n[Instagram Caption Preview]\n" + ig_caption[:300] + ("..." if len(ig_caption) > 300 else ""))
        print("\nĐể đăng thật: tạo config/social_api.json rồi chạy lại với cờ `--live`.")
        return

    if not CONFIG_FILE.exists():
        raise SystemExit(
            f"Thiếu tệp {CONFIG_FILE}. Hãy sao chép config/social_api.example.json thành config/social_api.json và điền token."
        )

    cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))

    fb_cfg = cfg.get("facebook", {})
    if fb_cfg.get("enabled"):
        page_id = fb_cfg["page_id"]
        token = fb_cfg["page_access_token"]
        res = post_form(
            f"{GRAPH_API}/{page_id}/feed",
            {"message": fb_message, "access_token": token},
        )
        post_id = res.get("id")
        print(f"[OK] Đã đăng Facebook Page! Post ID: {post_id}")
        if post_id and fb_comment:
            cmt = post_form(
                f"{GRAPH_API}/{post_id}/comments",
                {"message": fb_comment, "access_token": token},
            )
            print(f"[OK] Đã thêm bình luận gắn link Affiliate! Comment ID: {cmt.get('id')}")
    else:
        print("[SKIP] Facebook đang tắt trong config/social_api.json.")

    ig_cfg = cfg.get("instagram", {})
    if ig_cfg.get("enabled"):
        print("[INFO] Instagram yêu cầu URL ảnh công khai (GitHub Pages). Đảm bảo đã đẩy web lên GitHub Pages và điền public_image_base_url.")


if __name__ == "__main__":
    main()
