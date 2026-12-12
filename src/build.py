"""Build the AI SYSTELUME static site into dist/.

Usage:  python3 build.py
Edit the three settings below, then rebuild and re-upload dist/.
"""
import html, re, shutil
from pathlib import Path
import markdown

# ---- settings ---------------------------------------------------------
SITE_URL = "https://cheesetaco86.github.io"   # change to your own domain later
ADSENSE_CLIENT = ""      # e.g. "ca-pub-1234567890123456" once AdSense gives it to you
CONTACT_EMAIL = ""       # brand business email; leave empty to show IG / Threads only
# -----------------------------------------------------------------------

SITE_NAME = "AI SYSTELUME｜AI 系統研究所"
TAGLINE = "看完就能照做的 AI 實作教學"
STORE = "https://portaly.cc/systelume"
IG = "https://www.instagram.com/pup.explains/"
THREADS = "https://www.threads.net/@pup.explains"

ROOT = Path(__file__).parent
import os
DIST = Path(os.environ.get("DIST", "/tmp/systelume-dist"))


def adsense_tag():
    if not ADSENSE_CLIENT:
        return "<!-- AdSense: set ADSENSE_CLIENT in build.py, then rebuild -->"
    return (f'<meta name="google-adsense-account" content="{ADSENSE_CLIENT}">\n'
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
            f'?client={ADSENSE_CLIENT}" crossorigin="anonymous"></script>')


def page(title, body, desc, path, extra_head=""):
    canonical = SITE_URL.rstrip("/") + "/" + path
    full_title = title if title == SITE_NAME else f"{title}｜AI SYSTELUME"
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(full_title)}</title>
<meta name="claude:search" content="AI 實作教學網站，收錄提示詞、Excel 公式、Apps Script 與 Python 自動化、AI 著作權等文章。米白底黑線條的簡潔部落格版面，文章列表加單篇閱讀頁，準備申請 Google AdSense 的內容網站。">
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{html.escape(full_title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:type" content="website">
<link rel="stylesheet" href="style.css">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
{adsense_tag()}
{extra_head}
</head>
<body>
<header class="site">
  <a class="brand" href="index.html"><span class="mark">◐</span> AI SYSTELUME<small>AI 系統研究所</small></a>
  <nav><a href="index.html">文章</a><a href="about.html">關於</a><a href="{STORE}" rel="noopener">電子書</a></nav>
</header>
<main>
{body}
</main>
<footer class="site">
  <nav><a href="about.html">關於我們</a><a href="contact.html">聯絡我們</a><a href="privacy.html">隱私權政策</a></nav>
  <p>© 2026 AI SYSTELUME｜AI 系統研究所</p>
</footer>
</body>
</html>
"""


def load_articles():
    arts = []
    for f in sorted((ROOT / "content").glob("*.md")):
        head, _, body = f.read_text(encoding="utf-8").partition("\n---\n")
        meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        meta["html"] = markdown.markdown(body, extensions=["tables", "fenced_code"])
        # task-list checkboxes
        meta["html"] = meta["html"].replace("<li>[ ] ", '<li class="check">')
        arts.append(meta)
    return sorted(arts, key=lambda a: a["date"], reverse=True)


def build():
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    for name in ("style.css", "favicon.svg"):
        shutil.copy(ROOT / "static" / name, DIST / name)

    arts = load_articles()
    script_pack = ("https://portaly.cc/systelume/product/VVo7wQqd1U8kdWBlD6o8",
                   "不想自己寫程式？5 支現成的 Python 資料整理腳本，附中文操作手冊與 AI 提示詞。",
                   "看 AI 整理資料小腳本包（NT$199）")
    ebook = ("https://portaly.cc/systelume/product/EKWkYgvfsrKk2NYgClaF",
             "想從零做出自己的第一個數位商品？整本照實作順序寫，附範例檔與檢查表。",
             "看《一個人用 AI 做出第一個數位商品》（NT$199）")
    script_slugs = {"python-batch-rename", "excel-formula-with-ai", "gmail-attachments-to-drive", "contract-review-table", "google-sheets-query"}

    # articles
    for a in arts:
        url, pitch, label = script_pack if a["slug"] in script_slugs else ebook
        cta = (f'<aside class="cta"><p>{pitch}</p>'
               f'<a class="btn" href="{url}" rel="noopener">{label}</a></aside>')
        body = (f'<article><p class="meta">{a["category"]} · {a["date"]}</p>'
                f'<h1>{html.escape(a["title"])}</h1>{a["html"]}'
                f'<p class="byline">作者：AI SYSTELUME 編輯部</p></article>{cta}')
        ld = ('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Article",'
              f'"headline":{json_str(a["title"])},"datePublished":"{a["date"]}",'
              '"author":{"@type":"Organization","name":"AI SYSTELUME"}}</script>')
        (DIST / f'{a["slug"]}.html').write_text(
            page(a["title"], body, a["description"], f'{a["slug"]}.html', ld), encoding="utf-8")

    # index
    cards = "".join(
        f'<a class="card" href="{a["slug"]}.html"><span class="meta">{a["category"]} · {a["date"]}</span>'
        f'<h2>{html.escape(a["title"])}</h2><p>{html.escape(a["description"])}</p></a>' for a in arts)
    hero = (f'<section class="hero"><h1>{TAGLINE}</h1>'
            '<p>不講空泛的 AI 新聞，只寫實際跑過、附範本與步驟的教學：提示詞、Excel、自動化、一人品牌經營。</p></section>')
    (DIST / "index.html").write_text(
        page(SITE_NAME, hero + f'<section class="list">{cards}</section>',
             "AI SYSTELUME 提供看完就能照做的 AI 實作教學：提示詞、Excel 公式、Google Apps Script 自動化、Python 小工具與一人品牌經營。",
             ""), encoding="utf-8")

    # static pages
    for name in ("about", "contact", "privacy", "404"):
        src = (ROOT / "pages" / f"{name}.md").read_text(encoding="utf-8")
        title, _, body = src.partition("\n---\n")
        contact = (f"- Email：[{CONTACT_EMAIL}](mailto:{CONTACT_EMAIL})" if CONTACT_EMAIL else "")
        body = body.replace("{{EMAIL}}", contact).replace("{{IG}}", IG).replace("{{THREADS}}", THREADS).replace("{{STORE}}", STORE)
        body_html = markdown.markdown(body, extensions=["tables"])
        (DIST / f"{name}.html").write_text(
            page(title.strip(), f"<article><h1>{title.strip()}</h1>{body_html}</article>",
                 f"{title.strip()} - AI SYSTELUME", f"{name}.html"), encoding="utf-8")

    # robots, sitemap, ads.txt
    base = SITE_URL.rstrip("/")
    urls = [""] + [f'{a["slug"]}.html' for a in arts] + ["about.html", "contact.html", "privacy.html"]
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{base}/{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n", encoding="utf-8")
    if ADSENSE_CLIENT:
        pub = ADSENSE_CLIENT.replace("ca-", "")
        (DIST / "ads.txt").write_text(f"google.com, {pub}, DIRECT, f08c47fec0942fa0\n", encoding="utf-8")
    (DIST / ".nojekyll").write_text("")
    print(f"built {len(arts)} articles into {DIST}")


def json_str(s):
    import json
    return json.dumps(s, ensure_ascii=False)


if __name__ == "__main__":
    build()
