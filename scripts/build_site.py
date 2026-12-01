#!/usr/bin/env python3
"""Biên dịch bài viết Markdown + kho link Affiliate thành Web Blog tĩnh (sẵn sàng cho GitHub Pages)."""

from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"
POSTS_DIR = ROOT / "content" / "posts"
IMAGES_DIR = ROOT / "assets" / "images"
DOCS_DIR = ROOT / "docs"

STYLE_CSS = """\
:root {
  --bg: #0b1020;
  --surface: #121a30;
  --surface-2: #182341;
  --border: #25345d;
  --text: #e8eefc;
  --muted: #9eb0d6;
  --accent: #38bdf8;
  --accent-2: #818cf8;
  --success: #34d399;
  --radius: 16px;
}

* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  background: radial-gradient(circle at top right, #162447 0%, var(--bg) 48%);
  color: var(--text);
  line-height: 1.7;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }

.container { max-width: 1040px; margin: 0 auto; padding: 0 20px; }

.topbar {
  position: sticky; top: 0; z-index: 20;
  backdrop-filter: blur(12px);
  background: rgba(11, 16, 32, 0.82);
  border-bottom: 1px solid var(--border);
}
.topbar-inner {
  display: flex; align-items: center; justify-content: space-between;
  padding: 14px 0; gap: 16px; flex-wrap: wrap;
}
.brand {
  font-size: 1.15rem; font-weight: 800; color: #fff;
  display: flex; align-items: center; gap: 10px;
}
.brand-dot {
  width: 12px; height: 12px; border-radius: 999px;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  box-shadow: 0 0 14px var(--accent);
}
.nav { display: flex; gap: 18px; font-weight: 600; font-size: 0.95rem; }
.nav a { color: var(--muted); }
.nav a:hover, .nav a.active { color: #fff; text-decoration: none; }

.hero {
  padding: 52px 0 32px;
}
.hero-box {
  background: linear-gradient(135deg, rgba(56, 189, 248, 0.12), rgba(129, 140, 248, 0.10));
  border: 1px solid var(--border);
  border-radius: 22px;
  padding: 36px 32px;
}
.hero h1 {
  margin: 0 0 12px;
  font-size: clamp(1.8rem, 3.6vw, 2.6rem);
  line-height: 1.2;
}
.hero p { margin: 0 0 22px; color: var(--muted); max-width: 680px; font-size: 1.05rem; }
.btn {
  display: inline-block;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  color: #071021;
  font-weight: 700;
  padding: 11px 20px;
  border-radius: 12px;
  transition: transform 0.15s ease, opacity 0.15s ease;
}
.btn:hover { transform: translateY(-1px); opacity: 0.95; text-decoration: none; }
.btn-outline {
  background: transparent;
  color: var(--text);
  border: 1px solid var(--border);
  margin-left: 10px;
}

.section-title {
  margin: 38px 0 18px;
  font-size: 1.45rem;
  display: flex; align-items: center; justify-content: space-between;
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(295px, 1fr));
  gap: 22px;
}
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
  display: flex; flex-direction: column;
  transition: transform 0.18s ease, border-color 0.18s ease;
}
.card:hover { transform: translateY(-3px); border-color: var(--accent); }
.card-img {
  width: 100%; aspect-ratio: 16 / 9; object-fit: cover;
  background: var(--surface-2); display: block;
}
.card-body { padding: 18px 20px 22px; flex: 1; display: flex; flex-direction: column; }
.badge {
  display: inline-block; align-self: flex-start;
  font-size: 0.76rem; font-weight: 700; letter-spacing: 0.03em;
  padding: 4px 10px; border-radius: 999px;
  background: rgba(56, 189, 248, 0.15); color: var(--accent);
  margin-bottom: 10px;
}
.card h3 { margin: 0 0 8px; font-size: 1.15rem; line-height: 1.35; }
.card h3 a { color: #fff; }
.card p { margin: 0 0 14px; color: var(--muted); font-size: 0.94rem; flex: 1; }
.meta { font-size: 0.82rem; color: #7f92bb; }

.article-wrap {
  max-width: 780px; margin: 36px auto 64px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 22px;
  padding: 34px 32px;
}
.article-cover {
  width: 100%; border-radius: 14px; margin: 18px 0 24px;
  aspect-ratio: 16 / 9; object-fit: cover;
}
.article-wrap h1 { margin: 8px 0 10px; font-size: clamp(1.6rem, 3.2vw, 2.2rem); line-height: 1.25; }
.article-content h2 { margin-top: 28px; color: #fff; border-left: 4px solid var(--accent); padding-left: 12px; }
.article-content h3 { margin-top: 20px; color: #dbeafe; }
.article-content code {
  background: var(--surface-2); padding: 2px 6px; border-radius: 6px;
  font-family: Consolas, monospace; font-size: 0.92em; color: #7dd3fc;
}
.article-content blockquote {
  margin: 18px 0; padding: 14px 18px;
  border-left: 4px solid var(--success);
  background: rgba(52, 211, 153, 0.08);
  border-radius: 0 12px 12px 0; color: #d1fae5;
}

.deal-box {
  margin-top: 34px; padding: 22px;
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: 16px;
}
.deal-box h3 { margin: 0 0 14px; }
.deal-item {
  display: flex; align-items: center; justify-content: space-between;
  gap: 14px; padding: 14px 0;
  border-top: 1px solid rgba(255,255,255,0.08);
  flex-wrap: wrap;
}
.deal-item:first-of-type { border-top: none; }
.deal-title { font-weight: 700; color: #fff; }
.deal-sub { font-size: 0.86rem; color: var(--muted); }

.disclosure {
  margin-top: 26px; padding: 14px 16px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px dashed var(--border);
  font-size: 0.84rem; color: var(--muted);
}

footer {
  margin-top: 64px; padding: 28px 0 42px;
  border-top: 1px solid var(--border);
  color: var(--muted); font-size: 0.9rem; text-align: center;
}

@media (max-width: 640px) {
  .hero-box, .article-wrap { padding: 22px 18px; }
}
"""


def parse_post(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    meta: dict = {}
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            front, body = parts[1].strip(), parts[2].strip()
            for line in front.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
    slug = meta.get("slug") or path.stem
    affiliate_ids = [
        x.strip() for x in meta.get("affiliate_ids", "").split(",") if x.strip()
    ]
    return {
        "slug": slug,
        "title": meta.get("title", slug),
        "date": meta.get("date", ""),
        "category": meta.get("category", "Công nghệ"),
        "summary": meta.get("summary", ""),
        "image": meta.get("image", ""),
        "affiliate_ids": affiliate_ids,
        "fb_hook": meta.get("fb_hook", ""),
        "ig_hashtags": meta.get("ig_hashtags", "#congnghe #meomaytinh #ai"),
        "video_hook": meta.get("video_hook", ""),
        "body_md": body,
    }


def inline_md(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(
        r"\[([^\]]+)\]\((https?://[^)]+)\)",
        r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>',
        escaped,
    )
    return escaped


def md_to_html(md_text: str) -> str:
    lines = md_text.splitlines()
    out: list[str] = []
    in_ul = False
    in_ol = False

    def close_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            close_lists()
            continue
        if line.startswith("### "):
            close_lists()
            out.append(f"<h3>{inline_md(line[4:])}</h3>")
        elif line.startswith("## "):
            close_lists()
            out.append(f"<h2>{inline_md(line[3:])}</h2>")
        elif line.startswith("> "):
            close_lists()
            out.append(f"<blockquote>{inline_md(line[2:])}</blockquote>")
        elif line.startswith("- ") or line.startswith("* "):
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_md(line[2:])}</li>")
        elif re.match(r"^\d+\.\s+", line):
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            item_text = re.sub(r"^\d+\.\s+", "", line)
            out.append(f"<li>{inline_md(item_text)}</li>")
        else:
            close_lists()
            out.append(f"<p>{inline_md(line)}</p>")

    close_lists()
    return "\n".join(out)


def page_shell(site: dict, title: str, content_html: str, rel_root: str = ".", active: str = "home") -> str:
    site_name = html.escape(site["site_name"])
    desc = html.escape(site["description"])
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} — {site_name}</title>
  <meta name="description" content="{desc}">
  <link rel="stylesheet" href="{rel_root}/assets/style.css">
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <a class="brand" href="{rel_root}/index.html">
        <span class="brand-dot"></span>
        <span>{site_name}</span>
      </a>
      <nav class="nav">
        <a href="{rel_root}/index.html" class="{'active' if active == 'home' else ''}">Bài viết</a>
        <a href="{rel_root}/deals/index.html" class="{'active' if active == 'deals' else ''}">Kho Deal & Công cụ</a>
      </nav>
    </div>
  </header>
  <main class="container">
    {content_html}
  </main>
  <footer>
    <div class="container">
      <div><strong>{site_name}</strong> — {html.escape(site['tagline'])}</div>
      <div style="margin-top:8px;font-size:0.82rem;">{html.escape(site['disclosure'])}</div>
    </div>
  </footer>
</body>
</html>
"""


def build_site() -> None:
    site = json.loads((CONFIG_DIR / "site.json").read_text(encoding="utf-8-sig"))
    aff_data = json.loads((CONFIG_DIR / "affiliate_links.json").read_text(encoding="utf-8-sig"))
    aff_links: dict = aff_data.get("links", {})

    if DOCS_DIR.exists():
        shutil.rmtree(DOCS_DIR)
    (DOCS_DIR / "assets" / "images").mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / ".nojekyll").write_text("", encoding="utf-8")
    (DOCS_DIR / "assets" / "style.css").write_text(STYLE_CSS, encoding="utf-8")

    if IMAGES_DIR.exists():
        for img in IMAGES_DIR.iterdir():
            if img.is_file():
                shutil.copy2(img, DOCS_DIR / "assets" / "images" / img.name)

    posts = [parse_post(p) for p in sorted(POSTS_DIR.glob("*.md"))]
    posts.sort(key=lambda x: x["date"], reverse=True)

    # 1. Build redirect pages /go/<id>/index.html
    for aff_id, item in aff_links.items():
        go_dir = DOCS_DIR / "go" / aff_id
        go_dir.mkdir(parents=True, exist_ok=True)
        target_url = html.escape(item["url"], quote=True)
        item_name = html.escape(item["name"])
        redirect_html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="robots" content="noindex,nofollow">
  <meta http-equiv="refresh" content="0;url={target_url}">
  <title>Đang chuyển hướng — {item_name}</title>
  <style>
    body {{ font-family: system-ui, sans-serif; background:#0b1020; color:#e8eefc; display:flex; align-items:center; justify-content:center; min-height:100vh; margin:0; text-align:center; padding:24px; }}
    .box {{ max-width:460px; background:#121a30; border:1px solid #25345d; border-radius:16px; padding:28px; }}
    a.btn {{ display:inline-block; margin-top:16px; background:#38bdf8; color:#071021; padding:10px 18px; border-radius:10px; font-weight:700; text-decoration:none; }}
  </style>
  <script>window.location.replace({json.dumps(item['url'])});</script>
</head>
<body>
  <div class="box">
    <h2>Đang mở trang ưu đãi...</h2>
    <p>{item_name}</p>
    <a class="btn" href="{target_url}" rel="nofollow sponsored">Bấm vào đây nếu không tự chuyển</a>
  </div>
</body>
</html>
"""
        (go_dir / "index.html").write_text(redirect_html, encoding="utf-8")

    # 2. Build individual post pages
    for post in posts:
        post_dir = DOCS_DIR / "posts" / post["slug"]
        post_dir.mkdir(parents=True, exist_ok=True)

        cover_html = ""
        if post["image"]:
            cover_html = f'<img class="article-cover" src="../../assets/images/{html.escape(post["image"])}" alt="{html.escape(post["title"])}">'

        deal_items_html = []
        for aid in post["affiliate_ids"]:
            if aid in aff_links:
                item = aff_links[aid]
                deal_items_html.append(
                    f"""<div class="deal-item">
                      <div>
                        <div class="deal-title">{html.escape(item['name'])}</div>
                        <div class="deal-sub">{html.escape(item['platform'])} • Tham khảo: {html.escape(item['price_hint'])}</div>
                      </div>
                      <a class="btn" href="../../go/{html.escape(aid)}/" target="_blank" rel="nofollow sponsored">Xem ưu đãi</a>
                    </div>"""
                )

        deals_section = ""
        if deal_items_html:
            deals_section = f"""<section class="deal-box">
              <h3>Sản phẩm & công cụ nhắc trong bài</h3>
              {''.join(deal_items_html)}
            </section>"""

        article_html = f"""
        <article class="article-wrap">
          <div class="badge">{html.escape(post['category'])}</div>
          <h1>{html.escape(post['title'])}</h1>
          <div class="meta">Ngày đăng: {html.escape(post['date'])} • {html.escape(site['author'])}</div>
          {cover_html}
          <div class="article-content">
            {md_to_html(post['body_md'])}
          </div>
          {deals_section}
          <div class="disclosure">{html.escape(site['disclosure'])}</div>
          <p style="margin-top:22px;"><a href="../../index.html">&larr; Quay lại danh sách bài viết</a></p>
        </article>
        """
        (post_dir / "index.html").write_text(
            page_shell(site, post["title"], article_html, rel_root="../..", active="home"),
            encoding="utf-8",
        )

    # 3. Build deals showcase page (Bio Link page for TikTok/IG/FB)
    deals_cards = []
    for aid, item in aff_links.items():
        deals_cards.append(
            f"""<div class="card">
              <div class="card-body">
                <span class="badge">{html.escape(item.get('badge', 'Gợi ý'))}</span>
                <h3>{html.escape(item['name'])}</h3>
                <p>{html.escape(item['platform'])}<br>Mức giá tham khảo: <strong>{html.escape(item['price_hint'])}</strong></p>
                <a class="btn" style="text-align:center;" href="../go/{html.escape(aid)}/" target="_blank" rel="nofollow sponsored">Xem chi tiết &amp; giá mới nhất</a>
              </div>
            </div>"""
        )
    deals_page_html = f"""
    <section class="hero">
      <div class="hero-box">
        <h1>Kho Deal Phụ Kiện &amp; Công Cụ Chọn Lọc</h1>
        <p>Tổng hợp nhanh toàn bộ phụ kiện máy tính, đồ setup bàn làm việc và phần mềm AI hay nhất được nhắc trong các bài viết &amp; video của kênh.</p>
      </div>
    </section>
    <section class="grid">
      {''.join(deals_cards)}
    </section>
    """
    (DOCS_DIR / "deals").mkdir(parents=True, exist_ok=True)
    (DOCS_DIR / "deals" / "index.html").write_text(
        page_shell(site, "Kho Deal & Công Cụ", deals_page_html, rel_root="..", active="deals"),
        encoding="utf-8",
    )

    # 4. Build homepage
    post_cards = []
    for post in posts:
        img_tag = (
            f'<img class="card-img" src="assets/images/{html.escape(post["image"])}" alt="{html.escape(post["title"])}">'
            if post["image"]
            else '<div class="card-img"></div>'
        )
        post_cards.append(
            f"""<article class="card">
              <a href="posts/{html.escape(post['slug'])}/">{img_tag}</a>
              <div class="card-body">
                <span class="badge">{html.escape(post['category'])}</span>
                <h3><a href="posts/{html.escape(post['slug'])}/">{html.escape(post['title'])}</a></h3>
                <p>{html.escape(post['summary'])}</p>
                <div class="meta">{html.escape(post['date'])}</div>
              </div>
            </article>"""
        )

    home_html = f"""
    <section class="hero">
      <div class="hero-box">
        <h1>{html.escape(site['site_name'])}</h1>
        <p>{html.escape(site['tagline'])}</p>
        <a class="btn" href="deals/index.html">Xem Kho Deal &amp; Công Cụ</a>
        <a class="btn btn-outline" href="#bai-viet">Đọc bài mới nhất</a>
      </div>
    </section>

    <h2 class="section-title" id="bai-viet">Bài viết mới nhất</h2>
    <section class="grid">
      {''.join(post_cards)}
    </section>
    """
    (DOCS_DIR / "index.html").write_text(
        page_shell(site, "Trang chủ", home_html, rel_root=".", active="home"),
        encoding="utf-8",
    )

    print(f"[OK] Đã build website vào docs/ ({len(posts)} bài viết, {len(aff_links)} link Affiliate).")


if __name__ == "__main__":
    build_site()
