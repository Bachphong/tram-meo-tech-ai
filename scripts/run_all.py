#!/usr/bin/env python3
"""Chạy toàn bộ quy trình 1 lệnh: săn xu hướng -> build web Affiliate -> xuất gói bài MXH."""

from __future__ import annotations

import build_site
import fetch_trends
import generate_social_pack


def main() -> None:
    print("1/3 Đang quét xu hướng công nghệ & AI mới nhất...")
    fetch_trends.fetch_all()
    print("\n2/3 Đang build Website Blog & Kho Deal Affiliate vào docs/...")
    build_site.build_site()
    print("\n3/3 Đang đóng gói bài đăng Facebook / Instagram / Reels vào output/social/...")
    generate_social_pack.generate_all()
    print("\nHOÀN TẤT! Mở thử web tại máy bằng lệnh: python -m http.server 8080 --directory docs")


if __name__ == "__main__":
    main()
