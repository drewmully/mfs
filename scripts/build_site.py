#!/usr/bin/env python3
"""Build the MFS static site.

Pages live in src/pages/*.html. Each file starts with a JSON front-matter
comment: <!--{"path": "/fulfillment/", "title": "...", "description": "...", "nav": "fulfillment"}-->
The script wraps each page in the shared layout and writes it to the repo root
(e.g. /fulfillment/index.html). It also re-wraps existing blog posts and the
blog index in the same layout, and rewrites sitemap.xml.

Run: python3 scripts/build_site.py
"""
import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SITE = "https://www.mullyfulfillment.com"
BLOG = ROOT / "blog"

NAV = [
    ("fulfillment", "/fulfillment/", "Fulfillment"),
    ("managed", "/managed-commerce/", "Managed Commerce"),
    ("results", "/results/", "Results"),
    ("about", "/about/", "About"),
    ("blog", "/blog/", "Insights"),
]


def logo_svg() -> str:
    svg = (ROOT / "assets/images/mfs-logo.svg").read_text()
    svg = re.sub(r"<\?xml[^>]*>\s*", "", svg)
    svg = svg.replace('fill="#0b0b0b"', 'fill="currentColor"').replace('fill="#1E63FF"', 'class="logo-accent"')
    svg = svg.replace("<svg ", '<svg role="img" aria-label="Mully Fulfillment" ', 1)
    return svg


LOGO = logo_svg()


def header(active: str) -> str:
    links = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if key == active else ""}>{label}</a>' for key, href, label in NAV
    )
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/" aria-label="Mully Fulfillment home">{LOGO}</a>
    <button class="menu-toggle" aria-label="Menu" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span></button>
    <nav class="nav" id="site-nav" aria-label="Main">
      {links}
      <a class="btn" href="/contact/" data-cta="nav_book">Book a call</a>
    </nav>
  </div>
</header>"""


FOOTER = f"""<footer class="site-footer on-dark">
  <div class="wrap">
    <div class="footer-top">
      <div>
        <a class="brand" href="/" aria-label="Mully Fulfillment home">{LOGO}</a>
        <p class="footer-tagline display">You build the brand. We run the <em>operation.</em></p>
      </div>
      <div>
        <h3>Services</h3>
        <ul>
          <li><a href="/fulfillment/">Fulfillment</a></li>
          <li><a href="/managed-commerce/">Managed Commerce</a></li>
          <li><a href="/contact/?interest=fulfillment">Request a quote</a></li>
          <li><a href="/contact/?interest=managed-commerce">Book a discovery call</a></li>
        </ul>
      </div>
      <div>
        <h3>Company</h3>
        <ul>
          <li><a href="/about/">About</a></li>
          <li><a href="/results/">Results</a></li>
          <li><a href="/blog/">Insights</a></li>
          <li><a href="/about/#team">Team</a></li>
        </ul>
      </div>
      <div>
        <h3>Location</h3>
        <address>Mully Fulfillment, LLC<br>Bloomfield Township, Michigan<br>Metro Detroit, USA</address>
      </div>
    </div>
    <div class="footer-bottom">
      <span>&copy; {date.today().year} Mully Fulfillment, LLC. All rights reserved.</span>
      <span>Fulfillment and managed ecommerce operations for growing brands.</span>
    </div>
  </div>
</footer>"""

FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="preconnect" href="https://api.fontshare.com" crossorigin>'
    '<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">'
    '<link href="https://api.fontshare.com/v2/css?f[]=switzer@400,500,600,700&display=swap" rel="stylesheet">'
)

ORG_LD = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "Mully Fulfillment",
    "alternateName": "MFS",
    "url": SITE + "/",
    "logo": SITE + "/assets/images/mfs-logo.svg",
    "address": {"@type": "PostalAddress", "addressLocality": "Bloomfield Township", "addressRegion": "MI", "addressCountry": "US"},
    "description": "Third-party fulfillment and managed ecommerce operations for founder-led brands.",
}


def layout(meta: dict, body: str, extra_head: str = "") -> str:
    path = meta["path"]
    title = meta["title"]
    desc = meta["description"]
    canonical = SITE + path
    og_img = SITE + meta.get("image", "/assets/img/hero_packer.webp")
    ld = json.dumps(meta.get("ld", ORG_LD))
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="{meta.get('og_type', 'website')}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#142a1e">
<link rel="icon" type="image/svg+xml" href="/assets/images/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/images/favicon-32.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/images/apple-touch-icon.png">
{FONTS}
<link rel="stylesheet" href="/assets/css/site.css?v=3">
<style>.brand svg .logo-accent{{fill:var(--mint-ink)}}.on-dark .brand svg .logo-accent{{fill:var(--mint)}}</style>
{extra_head}
<script type="application/ld+json">{ld}</script>
</head>
<body>
{header(meta.get('nav', ''))}
<main id="main">
{body}
</main>
{FOOTER}
<script src="/assets/js/site.js?v=3" defer></script>
</body>
</html>
"""


def parse_page(text: str):
    m = re.match(r"\s*<!--(\{.*?\})-->\s*", text, re.S)
    meta = json.loads(m.group(1))
    return meta, text[m.end():]


def out_path(path: str) -> Path:
    if path.endswith("/"):
        return ROOT / path.lstrip("/") / "index.html"
    return ROOT / path.lstrip("/")


# ---------------- Blog ----------------

def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def read_post(dir_: Path):
    s = (dir_ / "index.html").read_text()
    title = re.search(r"<title>(.*?)</title>", s, re.S)
    title = html.unescape(title.group(1)).strip() if title else dir_.name
    title = re.sub(r"\s*[|\u2014-]+\s*(MFS|Mully Fulfillment).*$", "", title)
    desc = re.search(r'<meta name="description" content="([^"]*)"', s)
    desc = html.unescape(desc.group(1)) if desc else ""
    pub = re.search(r'"datePublished":\s*"([^"]+)"', s) or re.search(r'article:published_time" content="([^"]+)"', s)
    pub = pub.group(1)[:10] if pub else ""
    if not pub:
        dm = re.search(r'blog-article__meta">\s*<span>([^<]+)</span>', s)
        if dm:
            from datetime import datetime
            try:
                pub = datetime.strptime(dm.group(1).strip(), "%B %d, %Y").date().isoformat()
            except ValueError:
                pub = ""
    body = re.search(r'<div class="blog-article__body[^"]*">([\s\S]*?)</div>\s*(?:<div class="blog-cta|<div class="blog-article__cta|<footer|</div>\s*</article>)', s)
    if not body:
        body = re.search(r"<article[^>]*>([\s\S]*?)</article>", s)
    content = body.group(1) if body else ""
    # drop the old header block if it was captured
    content = re.sub(r'<header class="blog-article__header">[\s\S]*?</header>', "", content)
    content = re.sub(r"<h1[\s\S]*?</h1>", "", content)
    return {"slug": dir_.name, "title": title, "description": desc, "date": pub, "content": content.strip()}


def fmt_date(d: str) -> str:
    try:
        y, m, dd = map(int, d.split("-"))
        return date(y, m, dd).strftime("%B %-d, %Y")
    except Exception:
        return d


def build_blog():
    posts = []
    cache = ROOT / "src/blog-cache.json"
    cached = json.loads(cache.read_text()) if cache.exists() else {}
    for d in sorted(BLOG.iterdir()):
        if not d.is_dir() or d.name == "posts" or not (d / "index.html").exists():
            continue
        if d.name in cached:
            p = cached[d.name]
            src = (d / "index.html").read_text()
            if 'class="prose"' not in src:  # new post from the generator, re-read it
                p = read_post(d)
        else:
            p = read_post(d)
        cached[d.name] = p
        posts.append(p)
    cache.write_text(json.dumps(cached, indent=1))
    posts.sort(key=lambda p: p["date"], reverse=True)

    for p in posts:
        meta = {
            "path": f"/blog/{p['slug']}",
            "title": f"{p['title']} | Mully Fulfillment",
            "description": p["description"] or p["title"],
            "nav": "blog",
            "og_type": "article",
            "ld": {
                "@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"],
                "datePublished": p["date"], "author": {"@type": "Organization", "name": "Mully Fulfillment"},
                "publisher": {"@type": "Organization", "name": "Mully Fulfillment"},
                "mainEntityOfPage": f"{SITE}/blog/{p['slug']}",
            },
        }
        body = f"""<section class="section"><div class="wrap"><article class="article">
  <a class="link" href="/blog/">All insights</a>
  <h1>{html.escape(p['title'])}</h1>
  <p class="article__meta">{fmt_date(p['date'])} &middot; Mully Fulfillment</p>
  <div class="prose">{p['content']}</div>
  <div class="article-cta"><p>Need a fulfillment partner that answers like a teammate?</p><a class="btn" href="/contact/?interest=fulfillment" data-cta="blog_quote">Get a quote <span class="arrow">&rarr;</span></a></div>
</article></div></section>"""
        (BLOG / p["slug"] / "index.html").write_text(layout(meta, body))

    cards = "".join(
        f'<a class="post-card" href="/blog/{p["slug"]}"><span class="date">{fmt_date(p["date"])}</span>'
        f'<h2>{html.escape(p["title"])}</h2><p>{html.escape(p["description"][:170])}</p></a>'
        for p in posts
    )
    body = f"""<section class="page-hero"><div class="hero__lines" aria-hidden="true"></div><div class="wrap">
  <div><span class="eyebrow">Insights</span><h1>Notes from the <em>warehouse floor.</em></h1>
  <p class="lede">Practical writing on fulfillment, inventory and running a DTC operation, from a team that runs one.</p></div>
</div></section>
<section class="section--tight"><div class="wrap"><div class="posts">{cards}</div></div></section>"""
    meta = {"path": "/blog/", "title": "Insights | Mully Fulfillment", "description": "Practical guides on 3PL fulfillment, inventory, shipping and DTC operations from the Mully Fulfillment team.", "nav": "blog"}
    (BLOG / "index.html").write_text(layout(meta, body))
    return posts


def write_blog_template():
    """Template used by scripts/generate-blog.py for new daily posts."""
    meta = {"path": "/blog/{{SLUG}}", "title": "{{TITLE}} | Mully Fulfillment", "description": "{{META_DESCRIPTION}}", "nav": "blog", "og_type": "article"}
    body = """<section class="section"><div class="wrap"><article class="article">
  <a class="link" href="/blog/">All insights</a>
  <h1>{{TITLE}}</h1>
  <p class="article__meta">{{DATE_DISPLAY}} &middot; Mully Fulfillment</p>
  <div class="prose">{{BODY_HTML}}</div>
  <div class="article-cta"><p>Need a fulfillment partner that answers like a teammate?</p><a class="btn" href="/contact/?interest=fulfillment">Get a quote <span class="arrow">&rarr;</span></a></div>
</article></div></section>"""
    (BLOG / "_template.html").write_text(layout(meta, body))


def build():
    pages = []
    for f in sorted((SRC / "pages").glob("*.html")):
        meta, body = parse_page(f.read_text())
        dest = out_path(meta["path"])
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(layout(meta, body))
        if not meta.get("noindex"):
            pages.append(meta["path"])
    posts = build_blog()
    write_blog_template()
    today = date.today().isoformat()
    urls = [f"  <url><loc>{SITE}{p}</loc><lastmod>{today}</lastmod></url>" for p in pages]
    urls.append(f"  <url><loc>{SITE}/blog/</loc><lastmod>{today}</lastmod></url>")
    urls += [f"  <url><loc>{SITE}/blog/{p['slug']}</loc><lastmod>{p['date'] or today}</lastmod></url>" for p in posts]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
    )
    print(f"Built {len(pages)} pages and {len(posts)} posts")


if __name__ == "__main__":
    build()
