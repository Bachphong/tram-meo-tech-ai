#!/usr/bin/env python3
"""Quét tin công nghệ & AI mới nhất từ các nguồn RSS công khai."""

from __future__ import annotations

import datetime as dt
import json
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX_DIR = ROOT / "inbox"

FEEDS = [
    ("Tinh tế", "https://tinhte.vn/rss"),
    ("Hacker News", "https://hnrss.org/frontpage?count=12"),
    ("The Verge", "https://www.theverge.com/rss/index.xml"),
]

HEADERS = {
    "User-Agent": "AI-Affiliate-Studio/1.0 (+https://localhost)"
}


def strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def parse_feed(source_name: str, xml_bytes: bytes) -> list[dict]:
    items: list[dict] = []
    root = ET.fromstring(xml_bytes)
    root_tag = strip_ns(root.tag).lower()

    if root_tag == "rss":
        for item in root.findall(".//item")[:10]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub_date = (item.findtext("pubDate") or "").strip()
            if title and link:
                items.append({
                    "source": source_name,
                    "title": title,
                    "link": link,
                    "published": pub_date,
                })
    else:
        for entry in root.iter():
            if strip_ns(entry.tag).lower() != "entry":
                continue
            title = ""
            link = ""
            pub_date = ""
            for child in entry:
                cname = strip_ns(child.tag).lower()
                if cname == "title" and child.text:
                    title = child.text.strip()
                elif cname == "link":
                    href = child.attrib.get("href", "").strip()
                    if href and not link:
                        link = href
                elif cname in ("updated", "published") and child.text and not pub_date:
                    pub_date = child.text.strip()
            if title and link:
                items.append({
                    "source": source_name,
                    "title": title,
                    "link": link,
                    "published": pub_date,
                })
            if len(items) >= 10:
                break
    return items


def fetch_all() -> dict:
    INBOX_DIR.mkdir(parents=True, exist_ok=True)
    collected: list[dict] = []
    errors: list[dict] = []

    for source_name, url in FEEDS:
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = resp.read()
            parsed = parse_feed(source_name, data)
            collected.extend(parsed)
            print(f"[OK] {source_name}: lấy được {len(parsed)} tin")
        except (urllib.error.URLError, ET.ParseError, TimeoutError, OSError) as exc:
            errors.append({"source": source_name, "url": url, "error": str(exc)})
            print(f"[WARN] {source_name}: không lấy được ({exc})")

    seen_links: set[str] = set()
    unique_items: list[dict] = []
    for item in collected:
        if item["link"] not in seen_links:
            seen_links.add(item["link"])
            unique_items.append(item)

    payload = {
        "fetched_at": dt.datetime.now().isoformat(timespec="seconds"),
        "count": len(unique_items),
        "items": unique_items,
        "errors": errors,
    }

    (INBOX_DIR / "trends.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    md_lines = [
        f"# Xu Hướng Công Nghệ & AI ({payload['fetched_at']})",
        "",
        f"Tổng cộng: **{len(unique_items)}** chủ đề mới thu thập được.",
        "",
    ]
    for idx, item in enumerate(unique_items, 1):
        md_lines.append(f"{idx}. **[{item['source']}]** [{item['title']}]({item['link']})")
    if errors:
        md_lines.extend(["", "## Nguồn lỗi tạm thời", ""])
        for err in errors:
            md_lines.append(f"- {err['source']}: `{err['error']}`")

    (INBOX_DIR / "trends_latest.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    result = fetch_all()
    print(f"Đã lưu {result['count']} xu hướng vào inbox/trends.json và inbox/trends_latest.md")
