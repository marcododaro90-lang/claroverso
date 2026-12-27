"""Render Claroverso's static editorial pages and the brand page preview."""
from datetime import date
from html import escape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
# The gateway at /index.html must remain untouched. Editorial preview and shared template live on the brand page.
HOME = ROOT / "brand" / "index.html"
SITE = "https://www.claroverso.com"
posts = json.loads((ROOT / "blog/editorial.json").read_text())
posts.sort(key=lambda post: post["date"], reverse=True)
homepage = HOME.read_text()
homepage = re.sub(r'href="/assets/blog\.css(?:\?[^"]*)?"', 'href="/assets/blog.css?v=4"', homepage)
if '<link rel="stylesheet" href="/assets/blog.css?v=4">' not in homepage:
    homepage = homepage.replace("</head>", '<link rel="stylesheet" href="/assets/blog.css?v=4">\n</head>')
if '<a class="cv-link" href="/blog/">Blog</a>' not in homepage:
    homepage = homepage.replace('<a class="cv-link" href="/creator/">Sei un creator?</a>', '<a class="cv-link" href="/creator/">Sei un creator?</a>\n<a class="cv-link" href="/blog/">Blog</a>')
if '<a href="/blog/" style="padding: 8px 0; font-size: 15px">Blog</a>' not in homepage:
    homepage = homepage.replace('<a href="/creator/" style="padding: 8px 0; font-size: 15px">Sei un creator?</a>', '<a href="/creator/" style="padding: 8px 0; font-size: 15px">Sei un creator?</a><a href="/blog/" style="padding: 8px 0; font-size: 15px">Blog</a>')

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

preview = '<!-- BLOG PREVIEW START -->\n<section class="cv-blog-section" id="blog"><div class="cv-blog-heading"><div><h2 class="cv-disp">Insight</h2><p>Approfondimenti e strategie per brand e creator.</p></div><a class="cv-btn" href="/blog/" style="background:#e6ff3f;color:#0e0e0c">Tutti gli articoli →</a></div><div class="cv-blog-carousel-controls" aria-label="Navigazione articoli"><button type="button" data-blog-scroll="-1" aria-label="Articolo precedente" aria-controls="home-blog-track" disabled>←</button><button type="button" data-blog-scroll="1" aria-label="Articolo successivo" aria-controls="home-blog-track">→</button></div><div class="cv-blog-grid cv-blog-carousel" id="home-blog-track">' + "\n".join(card(p) for p in posts[:3]) + '</div><script src="/assets/blog-carousel.js?v=3" defer></script></section>\n<!-- BLOG PREVIEW END -->'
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
    return markup.replace('src="./assets/', 'src="/assets/').replace('href="#top"', 'href="/"').replace('href="#cosa-facciamo"', 'href="/brand/#cosa-facciamo"').replace('href="#come-funziona"', 'href="/brand/#come-funziona"').replace('href="#contatti"', 'href="/brand/#contatti"')

def page(title, desc, path, content, image=None, article=None):
    metadata = f'<title>{e(title)} | Claroverso</title>\n<meta name="description" content="{e(desc)}">\n<link rel="canonical" href="{SITE}{path}">\n<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:type" content="{"article" if article else "website"}">'
    metadata += '<meta property="og:locale" content="it_IT"><meta property="og:site_name" content="Claroverso"><meta name="twitter:card" content="summary_large_image">'
    if image:
        metadata += f'<meta property="og:image" content="{SITE}{image}">'
    crumbs = [{"@type":"ListItem","position":1,"name":"Home","item":SITE+"/"},{"@type":"ListItem","position":2,"name":"Blog","item":SITE+"/blog/"}]
    if article:
        crumbs.append({"@type":"ListItem","position":3,"name":title,"item":SITE+path})
    if not path.startswith("/blog/"):
        crumbs[1].update({"name": title, "item": SITE+path})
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

archive = '<main class="cv-blog-section"><div class="cv-blog-breadcrumb"><a href="/">Home</a> / Blog</div><div class="cv-blog-heading"><div><h1 class="cv-disp">Blog.</h1><p>Strategie, guide operative e approfondimenti sul mondo dell’influencer marketing e del creator marketing.</p></div></div><div class="cv-blog-grid">'+"\n".join(card(p, i==0) for i,p in enumerate(posts))+'</div></main>'
(ROOT / "blog/index.html").write_text(page("Blog di influencer marketing","Guide e approfondimenti su influencer marketing, UGC, creator economy e social commerce.","/blog/",archive,posts[0]["image"] if posts else None))
# Audience controls the order of the two conversion paths. New posts declare
# "audience": "creator", "brand", or "both"; legacy posts use this fallback.
CREATOR_FIRST = ["youtube-abbonamenti-canale-vantaggi","edits-instagram-consegna-reel-brand","commissioni-affiliate-tiktok-shop","trial-reels-instagram-creator","diritti-utilizzo-contenuti-creator","test-titoli-miniature-youtube","tag-prodotti-youtube-shopping","musica-tiktok-video-sponsorizzati","pubblicita-influencer-trasparenza-iap-agcom"]
BRAND_FIRST = ["tiktok-moduli-istantanei-lead-creator","tiktok-display-card-annunci-creator","tiktok-shop-stock-campagne-creator","serie-tiktok-brand-creator","instagram-creator-marketplace-shortlist","product-gmv-max-leggere-report","conversion-lift-campagne-creator","campioni-tiktok-shop-creator","ugc-creative-testing-tiktok-ads","come-scegliere-influencer-brand","micro-influencer-nano-macro","kpi-influencer-marketing","budget-campagna-influencer-marketing","misurare-qualita-audience-influencer","tiktok-search-ads-termini-ricerca","tiktok-shop-affiliate-marketing"]

def article_cta(post):
    audience = post.get("audience")
    if audience not in ("creator", "brand", "both"):
        audience = "creator" if post["slug"] in CREATOR_FIRST else "brand" if post["slug"] in BRAND_FIRST else "both"
    brand = '<a class="cv-btn" href="/brand/#contatti">Parliamo della tua campagna</a>'
    creator = '<a class="cv-btn" href="/creator/">Scopri Creator Business Partner</a>'
    if audience == "creator":
        title = "Vuoi far crescere il tuo business da creator?"
        copy = "Sviluppiamo nuove opportunità di monetizzazione e miglioriamo quelle che hai già attivato."
        actions = creator + brand
    elif audience == "brand":
        title = "Vuoi sviluppare la tua strategia di creator marketing?"
        copy = "Collaboriamo con i brand per creare campagne efficaci. Se invece sei un creator, scopri come possiamo supportare la crescita del tuo progetto."
        actions = brand + creator
    else:
        title = "Dai più valore al tuo progetto."
        copy = "Che tu sia un brand o un creator, scopri come Claroverso può aiutarti a raggiungere i tuoi obiettivi."
        actions = creator + brand
    return '<aside class="cv-article-cta cv-acquisition" aria-label="Lavora con Claroverso"><div class="cv-acquisition-copy"><h2>' + e(title) + '</h2><p>' + e(copy) + '</p></div><div class="cv-acquisition-actions">' + actions + '</div></aside>'

for post in posts:
    sections = "".join(f"<h2>{e(title)}</h2><p>{e(body)}</p>" for title,body in post["sections"])
    sources = ""
    if post.get("sources"):
        sources = "<h2>Fonti e risorse</h2><ul>"+"".join(f'<li><a href="{e(link)}">{e(label)}</a></li>' for label,link in post["sources"])+"</ul>"
    content = f"""<main class="cv-article"><div class="cv-blog-breadcrumb"><a href="/">Home</a> / <a href="/blog/">Blog</a></div><span class="cv-blog-category">{e(post['category'])}</span> · <time datetime="{e(post['date'])}" style="color:#b4b4ac;font-size:13px">{date_it(post['date'])}</time><h1 class="cv-disp">{e(post['title'])}</h1><p class="cv-article-lead">{e(post['description'])}</p><figure class="cv-article-hero"><img src="{e(post['image'])}" alt="" width="640" height="400"><figcaption>Foto da <a href="{e(post['photo_source'])}">Unsplash</a></figcaption></figure><article class="cv-article-body"><p>{e(post['intro'])}</p>{sections}<p class="cv-article-insight">{e(post['takeaway'])}</p>{sources}</article>{article_cta(post)}<p style="margin-top:30px"><a href="/blog/" style="color:#e6ff3f">← Tutti gli articoli</a></p></main>"""
    folder = ROOT / "blog" / post["slug"]
    folder.mkdir(exist_ok=True)
    (folder / "index.html").write_text(page(post["title"],post["description"],url(post),content,post["image"],post))
# Standalone policies share the navigation, footer and cookie notice.
policies = json.loads("[[\"privacy-policy\",\"Privacy Policy\",\"Informativa sul trattamento dei dati personali su Claroverso.\",\"<p>Questa informativa riguarda la navigazione su claroverso.com, le richieste di contatto e le candidature inviate a Claroverso.</p>\\n<h2>Titolare del trattamento</h2><p>Il titolare del trattamento è <strong>Marco Dodaro</strong>.</p><p>Per domande sul trattamento dei dati e per esercitare i tuoi diritti puoi scrivere a <a href=\\\"mailto:info@claroverso.com\\\">info@claroverso.com</a>.</p>\\n<h2>Navigazione</h2><p>GitHub Pages ospita il sito e può registrare dati tecnici, come l’indirizzo IP, per erogare il servizio e proteggerlo da abusi. Il sito carica i caratteri tramite Google Fonts. Le richieste ai servizi esterni possono comportare la comunicazione dell’indirizzo IP. Per dettagli su conservazione e trasferimenti internazionali dei fornitori consulta le informative di <a href=\\\"https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement\\\">GitHub</a> e <a href=\\\"https://policies.google.com/privacy?hl=it\\\">Google</a>.</p>\\n<h2>Contatti e candidature</h2><p>Quando invii un’email possiamo ricevere il tuo indirizzo, il nome e le informazioni che scegli di condividere. Il modulo creator prepara una bozza nel tuo programma di posta. La candidatura arriva a Claroverso quando invii l’email. I valori inseriti nel calcolatore restano nel browser.</p>\\n<p>Usiamo i dati per rispondere, valutare la candidatura e gestire eventuali richieste precontrattuali. Per queste ultime la base giuridica è l’art. 6, par. 1, lett. b del GDPR. Per le richieste generiche si applica il legittimo interesse a gestire la corrispondenza, ai sensi della lett. f. Fornire i dati è facoltativo. Senza un recapito utile potremmo non riuscire a rispondere.</p>\\n<h2>Destinatari e conservazione</h2><p>Le comunicazioni possono essere trattate dalle persone incaricate della risposta e dal fornitore della posta elettronica. Conserviamo le richieste per il tempo necessario a gestirle, salvo esigenze documentate di tutela dei diritti o obblighi di legge.</p>\\n<h2>I tuoi diritti</h2><p>Puoi chiedere accesso, rettifica, cancellazione e limitazione del trattamento. Quando applicabili, puoi esercitare la portabilità o opporti al trattamento. Puoi presentare un reclamo al <a href=\\\"https://www.garanteprivacy.it/\\\">Garante per la protezione dei dati personali</a>.</p>\\n<p>Per le informazioni sullo spazio di archiviazione del browser consulta la <a href=\\\"/cookie-policy/\\\">Cookie Policy</a>.</p>\"],[\"cookie-policy\",\"Cookie Policy\",\"Informativa sugli strumenti di memorizzazione utilizzati da Claroverso.\",\"<h2>Strumenti tecnici</h2>\\n<p>Il sito Claroverso è una pagina informativa. Attualmente non utilizza cookie di profilazione, pubblicità o analisi del traffico. La preferenza relativa all'avviso cookie viene salvata nel browser tramite localStorage (chiave <code>claroverso-cookie-notice-v1</code>) per 180 giorni, per evitare che l'avviso ricompaia a ogni visita.</p>\\n<h2>Servizi esterni</h2>\\n<p>Il sito è ospitato su GitHub Pages. GitHub registra gli indirizzi IP dei visitatori per finalità di sicurezza. I caratteri tipografici vengono caricati tramite Google Fonts, che riceve le richieste necessarie alla loro visualizzazione. Per informazioni sul trattamento dei dati consulta le informative di <a href=\\\"https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement\\\">GitHub</a> e <a href=\\\"https://policies.google.com/privacy?hl=it\\\">Google</a>.</p>\\n<h2>Gestione delle preferenze</h2>\\n<p>Puoi cancellare la preferenza tramite le impostazioni del browser oppure riaprire l'avviso usando il pulsante Preferenze cookie nel footer. La navigazione rimane disponibile anche se non confermi l'avviso.</p>\\n<h2>Contatti</h2>\\n<p>Per informazioni relative a questa informativa scrivi a <a href=\\\"mailto:info@claroverso.com\\\">info@claroverso.com</a>.</p>\\n<p>Ultimo aggiornamento 1 dicembre 2026.</p>\\n<p>Per i dati personali trattati quando navighi o ci contatti consulta la <a href=\\\"/privacy-policy/\\\">Privacy Policy</a>.</p>\"]]")
for slug, title, description, body in policies:
    folder = ROOT / slug
    folder.mkdir(exist_ok=True)
    content = f'<main class="cv-article"><div class="cv-blog-breadcrumb"><a href="/">Home</a> / {e(title)}</div><h1 class="cv-disp">{e(title)}</h1><div class="cv-article-body">{body}</div></main>'
    (folder / "index.html").write_text(page(title, description, f"/{slug}/", content), encoding="utf-8")

services = ROOT / "servizi"
(services / "index.html").write_text(page(
    "Servizi di influencer marketing e UGC",
    "Scopri i servizi di Claroverso per brand e creator: strategia, campagne influencer, produzione UGC, paid media, TikTok Shop e talent management.",
    "/servizi/", (ROOT / "scripts/services.html.inc").read_text(encoding="utf-8"), "/assets/blog/ugc-creative-testing.webp"
), encoding="utf-8")

data = ROOT / "data"
data.mkdir(exist_ok=True)
(data / "index.html").write_text(page(
    "Data e misurazione delle campagne influencer",
    "Come Claroverso usa i dati per selezionare i creator, testare i contenuti e misurare le campagne di influencer marketing.",
    "/data/", (ROOT / "scripts/data.html.inc").read_text(encoding="utf-8"), "/assets/blog/ugc-creative-testing.webp"
), encoding="utf-8")

urls = [("/", None), ("/brand/", None), ("/creator/", None), ("/data/", None), ("/servizi/", None), ("/privacy-policy/", None), ("/cookie-policy/", None), ("/blog/", max((p.get("updated", p["date"]) for p in posts), default=None))] + [(url(p), p.get("updated", p["date"])) for p in posts]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"\n".join(f"<url><loc>{SITE}{path}</loc>" + (f"<lastmod>{updated}</lastmod>" if updated else "") + "</url>" for path, updated in urls)+"\n</urlset>\n")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(f"Generated {len(posts)} articles, archive and homepage preview.")
