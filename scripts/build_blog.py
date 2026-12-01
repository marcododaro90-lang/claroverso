"""Render Claroverso's static editorial pages and the homepage preview."""
from datetime import date
from html import escape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / "index.html"
SITE = "https://www.claroverso.com"
posts = json.loads((ROOT / "blog/editorial.json").read_text())
posts.sort(key=lambda post: post["date"], reverse=True)
homepage = HOME.read_text()
homepage = re.sub(r'href="/assets/blog\.css(?:\?[^"]*)?"', 'href="/assets/blog.css?v=3"', homepage)
if '<link rel="stylesheet" href="/assets/blog.css?v=3">' not in homepage:
    homepage = homepage.replace("</head>", '<link rel="stylesheet" href="/assets/blog.css?v=3">\n</head>')
if '<a class="cv-link" href="/blog/">Blog</a>' not in homepage:
    homepage = homepage.replace('<a class="cv-link" href="#contatti">Sei un creator?</a>', '<a class="cv-link" href="#contatti">Sei un creator?</a>\n<a class="cv-link" href="/blog/">Blog</a>')
if '<a href="/blog/" style="padding: 8px 0; font-size: 15px">Blog</a>' not in homepage:
    homepage = homepage.replace('<a href="#contatti" style="padding: 8px 0; font-size: 15px">Sei un creator?</a>', '<a href="#contatti" style="padding: 8px 0; font-size: 15px">Sei un creator?</a><a href="/blog/" style="padding: 8px 0; font-size: 15px">Blog</a>')

def e(value):
    return escape(str(value), quote=True)

def url(post):
    return f"/blog/{post['slug']}/"

def date_it(value):
    d = date.fromisoformat(value)
    months = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
    return f"{d.day} {months[d.month - 1]} {d.year}"

def card(post, feature=False):
    extra = " cv-blog-feature" if feature else ""
    return f'<a class="cv-blog-card{extra}" href="{url(post)}"><img src="{e(post["image"])}" alt="" width="640" height="400" loading="lazy"><div class="cv-blog-card-copy"><span class="cv-blog-category">{e(post["category"])}</span><h3>{e(post["title"])}</h3><p>{e(post["description"])}</p><span class="cv-blog-more">Leggi l’articolo →</span></div></a>'

preview = '<!-- BLOG PREVIEW START -->\n<section class="cv-blog-section" id="blog"><div class="cv-blog-heading"><div><h2 class="cv-disp">Dal blog.</h2><p>Approfondimenti e strategie per brand e creator.</p></div><a class="cv-btn" href="/blog/" style="background:#e6ff3f;color:#0e0e0c">Tutti gli articoli →</a></div><div class="cv-blog-carousel-controls" aria-label="Navigazione articoli"><button type="button" data-blog-scroll="-1" aria-label="Articolo precedente" aria-controls="home-blog-track" disabled>←</button><button type="button" data-blog-scroll="1" aria-label="Articolo successivo" aria-controls="home-blog-track">→</button></div><div class="cv-blog-grid cv-blog-carousel" id="home-blog-track">' + "\n".join(card(p) for p in posts[:3]) + '</div><script src="/assets/blog-carousel.js?v=3" defer></script></section>\n<!-- BLOG PREVIEW END -->'
if "<!-- BLOG PREVIEW START -->" in homepage:
    homepage = re.sub(r"<!-- BLOG PREVIEW START -->.*?<!-- BLOG PREVIEW END -->", lambda m: preview, homepage, flags=re.S)
else:
    homepage = homepage.replace('<section id="contatti"', preview + '\n\n<section id="contatti"', 1)
HOME.write_text(homepage)

head = homepage.split("<head>", 1)[1].split("</head>", 1)[0]
head = re.sub(r"<!-- HOME SEO START -->.*?<!-- HOME SEO END -->", "", head, flags=re.S)
head = re.sub(r"<title>.*?</title>", "", head)
header = re.search(r"<header\b.*?</header>", homepage, re.S).group()
footer = re.search(r"<footer\b.*?</footer>", homepage, re.S).group()
banner = homepage[homepage.index('<aside class="cv-cookie-banner"'):homepage.index('</body>')]

def global_links(markup):
    return markup.replace('src="./assets/', 'src="/assets/').replace('href="#top"', 'href="/"').replace('href="#cosa-facciamo"', 'href="/#cosa-facciamo"').replace('href="#come-funziona"', 'href="/#come-funziona"').replace('href="#contatti"', 'href="/#contatti"')

def page(title, desc, path, content, image=None, article=None):
    metadata = f'<title>{e(title)} | Claroverso</title>\n<meta name="description" content="{e(desc)}">\n<link rel="canonical" href="{SITE}{path}">\n<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:type" content="{"article" if article else "website"}">'
    metadata += '<meta property="og:locale" content="it_IT"><meta property="og:site_name" content="Claroverso"><meta name="twitter:card" content="summary_large_image">'
    if image:
        metadata += f'<meta property="og:image" content="{SITE}{image}">'
    crumbs = [{"@type":"ListItem","position":1,"name":"Home","item":SITE+"/"},{"@type":"ListItem","position":2,"name":"Blog","item":SITE+"/blog/"}]
    if article:
        crumbs.append({"@type":"ListItem","position":3,"name":title,"item":SITE+path})
    schemas = [{"@type":"BreadcrumbList","itemListElement":crumbs}]
    if article:
        schema = {"@context":"https://schema.org","@type":"BlogPosting","headline":title,"description":desc,"datePublished":article["date"],"dateModified":article.get("updated",article["date"]),"image":SITE+image,"author":{"@type":"Organization","name":"Claroverso"},"publisher":{"@type":"Organization","name":"Claroverso"},"mainEntityOfPage":SITE+path}
        schema.pop("@context")
        schema.update({"url": SITE+path, "inLanguage": "it-IT", "articleSection": article["category"]})
        for role in ("author", "publisher"):
            schema[role].update({"@id": SITE+"/#organization", "url": SITE+"/"})
        schemas.append(schema)
    metadata += '<script type="application/ld+json">' + json.dumps({"@context":"https://schema.org","@graph":schemas}, ensure_ascii=False).replace("</", "<\\/") + '</script>'
    return '<!doctype html>\n<html lang="it"><head>'+head+metadata+'</head><body><div style="width:100%;overflow:hidden;background:#0e0e0c;color:#f4f2ee;--acc:#e6ff3f">'+global_links(header)+content+global_links(footer)+'</div>'+banner+'</body></html>\n'

archive = '<main class="cv-blog-section"><div class="cv-blog-breadcrumb"><a href="/">Home</a> / Blog</div><div class="cv-blog-heading"><div><h1 class="cv-disp">Blog.</h1><p>Strategie, guide operative e approfondimenti sul mondo dell’influencer marketing.</p></div></div><div class="cv-blog-grid">'+"\n".join(card(p, i==0) for i,p in enumerate(posts))+'</div></main>'
(ROOT / "blog/index.html").write_text(page("Blog di influencer marketing","Guide e approfondimenti su influencer marketing, UGC, creator economy e social commerce.","/blog/",archive,posts[0]["image"] if posts else None))
for post in posts:
    sections = "".join(f"<h2>{e(title)}</h2><p>{e(body)}</p>" for title,body in post["sections"])
    sources = ""
    if post.get("sources"):
        sources = "<h2>Fonti e risorse</h2><ul>"+"".join(f'<li><a href="{e(link)}">{e(label)}</a></li>' for label,link in post["sources"])+"</ul>"
    content = f"""<main class="cv-article"><div class="cv-blog-breadcrumb"><a href="/">Home</a> / <a href="/blog/">Blog</a></div><span class="cv-blog-category">{e(post['category'])}</span> · <time datetime="{e(post['date'])}" style="color:#b4b4ac;font-size:13px">{date_it(post['date'])}</time><h1 class="cv-disp">{e(post['title'])}</h1><p class="cv-article-lead">{e(post['description'])}</p><figure class="cv-article-hero"><img src="{e(post['image'])}" alt="" width="640" height="400"><figcaption>Foto da <a href="{e(post['photo_source'])}">Unsplash</a></figcaption></figure><article class="cv-article-body"><p>{e(post['intro'])}</p>{sections}<p class="cv-article-insight">{e(post['takeaway'])}</p>{sources}</article><div class="cv-article-cta"><p>Vuoi sviluppare una strategia con i creator?</p><a class="cv-btn" href="mailto:info@claroverso.com" style="background:#e6ff3f;color:#0e0e0c">Parliamone →</a></div><p style="margin-top:30px"><a href="/blog/" style="color:#e6ff3f">← Tutti gli articoli</a></p></main>"""
    folder = ROOT / "blog" / post["slug"]
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(page(post["title"],post["description"],url(post),content,post["image"],post))
urls = [("/", None), ("/blog/", max((p.get("updated", p["date"]) for p in posts), default=None))] + [(url(p), p.get("updated", p["date"])) for p in posts]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join(f"<url><loc>{SITE}{path}</loc>" + (f"<lastmod>{updated}</lastmod>" if updated else "") + "</url>" for path, updated in urls)+"\n</urlset>\n")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(f"Generated {len(posts)} articles, archive and homepage preview.")
