#!/usr/bin/env python3
"""Build passyourlouisianacontractorexam.com (design: Exam Shelf) into the repo root.

Input:  data/products-raw.json (Shopify collection 415587533), tools/lacopy.py, content/posts/*.md, data/quiz.json
Output: static HTML with JSON-LD, sitemap.xml, robots.txt, llms.txt, agents.md, 404.html, CNAME, .nojekyll
Run:    python3 build.py && python3 tools/check_pages.py
"""
import html, json, os, re, shutil, sys
from collections import defaultdict, OrderedDict
ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import schemakit
from lacopy import *
import blogkit

CFG = json.load(open("site-config.json"))
SITE = CFG["siteUrl"].rstrip("/")
BRAND = CFG["brand"]
PHONE, PHONE_TEL, EMAIL = CFG["phone"], CFG["phoneTel"], CFG["email"]
e = lambda s: html.escape(str(s), quote=True)
OUT = "."
WRITTEN = []
SITEMAP = []
STATES = ["Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado", "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii",
          "Idaho", "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota",
          "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire", "New Jersey", "New Mexico", "New York",
          "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina",
          "South Dakota", "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington", "West Virginia", "Wisconsin", "Wyoming"]
STOP = {"the", "and", "for", "of", "on", "with", "to", "a", "an", "in", "by", "from", "based", "includes", "louisiana", "la"}


def money(x):
    x = float(x)
    return f"${x:,.0f}" if x == int(x) else f"${x:,.2f}"


def slugify(s, maxlen=72):
    s = s.lower().replace("&", " ").replace("’", "").replace("'", "")
    out = ""
    for w in [w for w in re.split(r"[^a-z0-9]+", s) if w and w not in STOP]:
        if len(out) + len(w) + 1 > maxlen:
            break
        out = f"{out}-{w}" if out else w
    return out


def wc(t):
    return len(re.findall(r"[A-Za-z0-9$%][\w$%,.'’-]*", re.sub(r"<[^>]+>", " ", t)))


def fit(title, tail=" | Pass Your Louisiana Contractor Exam", lo=30, hi=60):
    """Title tag of 30 to 60 characters, important words first; the brand name is added whenever it fits."""
    for t in (title + " | " + BRAND, title + tail, title):
        if lo <= len(t) <= hi:
            return t
    t = title
    if len(t) > hi:
        t = t[:hi].rsplit(" ", 1)[0].rstrip(",:;-&")
    if len(t) < lo:
        t = (t + " | Louisiana Contractor Exam Prep")[:hi]
    return t


def desc_fit(d, lo=70, hi=158):
    d = re.sub(r"\s+", " ", d).strip()
    if len(d) > hi:
        d = d[:hi].rsplit(" ", 1)[0].rstrip(",;:-") + "."
    while len(d) < lo:
        d += " Free USPS Media Mail on books."
    return d


def clean_sentences(text, limit_words=110):
    """Product copy from Shopify: whole sentences, none naming another state, no phone, email or URL."""
    t = re.sub(r"\s+", " ", text or "").strip()
    t = re.sub(r"(\.\.\.|…)\s*$", "", t)
    parts = re.split(r"(?<=[.!?])\s+", t)
    if parts and not re.search(r"[.!?]$", parts[-1]):
        parts = parts[:-1]
    keep, n = [], 0
    for s in parts:
        if any(st in s for st in STATES) or re.search(r"\d{3}[\s.-]\d{3}[\s.-]\d{4}|@|https?://|www\.", s):
            continue
        if re.search(r"\b(this|these|it|they)\b", s.split(" ")[0], re.I) and not keep:
            continue
        w = wc(s)
        if n + w > limit_words:
            break
        keep.append(s)
        n += w
    return " ".join(keep)


# ------------------------------------------------------------------ products
raw = json.load(open("data/products-raw.json"))
products, by_class, used = [], defaultdict(list), set()
for p in raw:
    if p["status"] != "ACTIVE":
        continue
    v = p["variants"]["nodes"][0]
    price = float(v["price"])
    if price <= 0:
        continue
    c = classify(p["title"])
    tkey, tlabel, torder, twhat, tdeliv = ptype(p["title"])
    one = p["title"].lower().startswith("the 1 package")
    base = slugify(p["title"].replace("The 1 Package: All-Inclusive", "1 Package")) if one else slugify(re.split(r":\s", p["title"])[0])
    slug, n = base, 2
    while slug in used:
        slug, n = f"{base}-{n}", n + 1
    used.add(slug)
    img = ((p.get("featuredMedia") or {}).get("preview") or {}).get("image") or {}
    yr = code_year(p["title"])
    nice = re.split(r":\s", p["title"])[0].strip()
    nice = re.sub(r"\s+", " ", nice)
    if one:
        nice = "The 1 Package: " + re.sub(r"^The 1 Package: All-Inclusive (Louisiana )?", "", p["title"]).replace(" Contractor Exam, Licensing & Business Setup Solution", "").replace(" Licensing & Business Setup", "").strip() + ", exam, license and business setup"
    item = dict(title=p["title"].strip(), nice=nice, cls=c, slug=slug, tkey=tkey, tlabel=tlabel, torder=torder, twhat=twhat,
                ship=tdeliv == "ship", price=price, compare=float(v.get("compareAtPrice") or 0), variant=str(v["legacyResourceId"]), sku=v.get("sku") or str(v["legacyResourceId"]),
                img=img.get("url"), alt=(img.get("altText") or nice).strip().replace("Lousiana", "Louisiana"), raw_desc=p.get("description") or "",
                handle=p["handle"], year=yr, ptype_raw=p.get("productType") or "")
    item["url"] = f"/products/{slug}/"
    item["cart"] = f"https://1examprep.com/cart/{item['variant']}:1"
    item["old"] = bool(re.search(r"electric", p["title"], re.I) and yr and yr < 2023)
    products.append(item)
    by_class[c].append(item)
for c in by_class:
    by_class[c].sort(key=lambda x: (x["old"], x["price"], -(x["year"] or 0)))
BYV = {p["variant"]: p for p in products}
CLASS_LIST = [c for g in GROUP_ORDER for c in C if C[c]["group"] == g and by_class.get(c)]
print(f"{len(products)} products in {len(CLASS_LIST)} license pages")


def cls_url(c):
    return f"/collections/{c}/"


def gcol(c):
    return GROUPS[C[c]["group"]]


def price_range(items):
    ps = [x["price"] for x in items]
    return min(ps), max(ps)


# ------------------------------------------------------------------ blog
POSTS = blogkit.load_posts("content/posts")

# ------------------------------------------------------------------ chrome
FONTS = "https://fonts.googleapis.com/css2?family=Familjen+Grotesk:wght@500;600;700&family=Geist:wght@400;500;600&display=swap"
NAV = [("/licenses/", "Licenses"), ("/how-to-get-licensed/", "How to get licensed"), ("/free-practice-test/", "Free practice test"),
       ("/blog/", "Blog"), ("/faq/", "FAQ"), ("/contact/", "Contact")]


def head(title, desc, path, ld, extra="", ogtype="website", published=None, modified=None):
    canon = SITE + path
    blocks = "\n".join(f'<script type="application/ld+json">{json.dumps(b, ensure_ascii=False)}</script>' for b in ld)
    og = SITE + "/assets/og.png"
    pub = published or CFG["launched"]
    mod = modified or UPDATED
    ver = f'<meta name="google-site-verification" content="{e(CFG["googleSiteVerification"])}">\n' if CFG.get("googleSiteVerification") else ""
    return f"""<!doctype html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta name="robots" content="index, follow, max-image-preview:large">
{ver}<meta property="og:type" content="{ogtype}">
<meta property="og:site_name" content="{e(BRAND)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og}">
<meta property="article:published_time" content="{pub}">
<meta property="article:modified_time" content="{mod}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{og}">
<meta name="theme-color" content="#f4f1ea">
<link rel="icon" href="/assets/favicon.ico" sizes="any">
<link rel="icon" href="/assets/favicon-48.png" type="image/png" sizes="48x48">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="alternate" type="text/plain" title="Site guide for AI assistants" href="/llms.txt">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="/assets/site.css">
{extra}<script src="/assets/site.js" defer></script>
{blocks}
</head>
"""


def body_open(cls=""):
    return f'<body class="{cls}" data-site-key="{e(CFG.get("siteKey", ""))}" data-dash="{e(CFG.get("dashboardUrl", ""))}">\n<a class="vh" href="#content">Skip to content</a>\n'


def wordmark(tag="a"):
    return '<a class="wordmark" href="/"><i aria-hidden="true"></i><span>Pass Your Louisiana<small>Contractor Exam</small></span></a>'


def shelf_ui():
    return f"""<button class="pill" id="shelfBtn" type="button" aria-expanded="false" aria-controls="shelfDD">My Shelf <span class="n" id="shelfN">0</span></button>
<div class="shelfdd" id="shelfDD"><ul id="shelfItems"></ul><div class="smsg" id="shelfMsg">Your shelf is empty. Add a package and check out here.</div><a class="btn" id="checkout" href="https://1examprep.com/cart">Go to cart</a></div>"""


def header(active=""):
    links = "".join(f'<a href="{u}"{" aria-current=\"page\"" if u == active else ""}>{t}</a>' for u, t in NAV)
    return f"""<header class="top">
<div class="wrap top-in">
{wordmark()}
<nav class="nav" aria-label="Main">{links}</nav>
<div class="tright"><a class="phone" href="tel:{PHONE_TEL}">{PHONE}</a>{shelf_ui()}<button class="pill menu" type="button" aria-expanded="false">Menu</button></div>
</div>
</header>
"""


def footer():
    groups = "".join(f'<li><a href="/licenses/#{g}">{e(GROUPS[g][0])}</a></li>' for g in GROUP_ORDER[:7])
    popular = "".join(f'<li><a href="{cls_url(c)}">{e(C[c]["short"])}</a></li>' for c in
                      ["building-construction", "residential-construction", "electrical-statewide", "hvac-refrigeration", "business-and-law", "new-orleans-master-electrician"])
    return f"""<footer class="foot">
<div class="wrap">
<div class="fcols">
<div><h2>{e(BRAND)}</h2><p>{e(CFG["tagline"])}</p><p>Call <a href="tel:{PHONE_TEL}">{PHONE}</a><br>Email <a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
<div><h2>Popular licenses</h2><ul>{popular}</ul></div>
<div><h2>License groups</h2><ul>{groups}</ul></div>
<div><h2>Guides</h2><ul><li><a href="/how-to-get-licensed/">How to get licensed</a></li><li><a href="/free-practice-test/">Free practice test</a></li><li><a href="/blog/">Blog</a></li><li><a href="/faq/">FAQ</a></li><li><a href="/about/">About</a></li><li><a href="/contact/">Contact</a></li><li><a href="/llms.txt">Guide for AI assistants</a></li></ul></div>
</div>
<div class="fbot"><span>{e(BRAND)} is a 1 Exam Prep website. Orders ship from <a href="https://1examprep.com">1examprep.com</a>. Not affiliated with the LSLBC, PSI, ICC or NASCLA. <a href="/about/">About us</a></span><span>Last updated {UPDATED_TEXT}</span></div>
</div>
</footer>
<div class="toast" id="toast" role="status"></div>
</body>
</html>
"""


def crumbs(items):
    lis = "".join(f'<li><a href="{u}">{e(t)}</a></li>' if u else f'<li aria-current="page">{e(t)}</li>' for t, u in items)
    return f'<nav class="crumbs wrap" aria-label="Breadcrumb"><ol>{lis}</ol></nav>'


def crumbs_ld(items, path):
    out = []
    for i, (t, u) in enumerate(items, 1):
        out.append({"@type": "ListItem", "position": i, "name": t, "item": SITE + (u or path)})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": out}


def h2(text, hid=None):
    hid = hid or slugify(text.replace("?", ""), 60)
    return f'<h2 id="{hid}">{e(text)}</h2>'


def takeaways(points):
    return '<aside class="takeaways"><h2 id="key-takeaways">Key takeaways</h2><ul>' + "".join(f"<li>{x}</li>" for x in points) + "</ul></aside>"


def faq_html(items, title="Frequently asked questions", hid="faq"):
    qs = "".join(f'<details class="qa"><summary>{e(q)}</summary><p>{a}</p></details>' for q, a in items)
    return f'<section>{h2(title, hid)}{qs}</section>'


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in items]}


def sources_html(src):
    links = ", ".join(f'<a href="{u}">{e(t)}</a>' for t, u in src)
    return f'<section class="sources">{h2("Sources", "sources")}<p>Facts on this page come from {links}. We check them against the boards and update the page when a rule changes. <time datetime="{UPDATED}">Last updated {UPDATED_TEXT}</time>.</p></section>'


ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": BRAND, "url": SITE + "/", "logo": SITE + "/assets/icon-512.png",
       "telephone": PHONE_TEL, "email": EMAIL, "parentOrganization": {"@type": "Organization", "name": "1 Exam Prep", "url": "https://1examprep.com"},
       "areaServed": {"@type": "State", "name": "Louisiana"},
       "knowsAbout": ["Louisiana State Licensing Board for Contractors", "Louisiana Business and Law exam", "PSI contractor exams", "NASCLA exams", "New Orleans ICC exams"]}
if [v for v in CFG.get("social", {}).values() if v]:
    ORG["sameAs"] = [v for v in CFG["social"].values() if v]
if CFG.get("hours"):
    # e.g. [{"days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "08:00", "closes": "17:00"}]
    spec = [{"@type": "OpeningHoursSpecification", "dayOfWeek": h["days"], "opens": h["opens"], "closes": h["closes"]} for h in CFG["hours"]]
    ORG["contactPoint"] = {"@type": "ContactPoint", "contactType": "customer service", "telephone": PHONE_TEL, "email": EMAIL,
                           "areaServed": "US-LA", "availableLanguage": "English", "hoursAvailable": spec}
PUBLISHER = {"@type": "Organization", "@id": SITE + "/#org", "name": BRAND, "url": SITE + "/"}


def webpage_ld(name, path, desc, typ="WebPage", about=None):
    d = {"@context": "https://schema.org", "@type": typ, "@id": SITE + path + "#page", "name": name, "url": SITE + path, "description": desc,
         "inLanguage": "en-US", "isPartOf": {"@id": SITE + "/#site"}, "publisher": PUBLISHER, "datePublished": CFG["launched"], "dateModified": UPDATED}
    if about:
        d["about"] = about
    return d


def route_card(step=None):
    steps = [("/how-to-get-licensed/", "Read the Louisiana license guide"), ("/licenses/", "Pick your classification"),
             (None, "Choose a package and add it to your shelf"), ("https://1examprep.com/cart", "Check out at 1examprep.com")]
    lis = "".join(f'<li>{"<a href=" + chr(34) + u + chr(34) + ">" + t + "</a>" if u else t}</li>' for u, t in steps)
    return f'<div class="route"><h3 class="ct">Your route to a license</h3><ol>{lis}</ol></div>'


def help_card():
    return f'<div class="card help"><h3 class="ct">Need a hand choosing?</h3><p>Call <a href="tel:{PHONE_TEL}">{PHONE}</a> or email <a href="mailto:{EMAIL}">{EMAIL}</a>. We match the package to your bulletin.</p><p><a href="/contact/">Send us a message</a></p></div>'


def relativize(path, content):
    """Root links become relative (../), so the site works on the real domain and on the github.io/<repo>/ test address."""
    depth = len([x for x in path.strip("/").split("/") if x])
    prefix = "../" * depth or "./"
    content = re.sub(r'(\s(?:href|src))="/(?!/)', lambda m: f'{m.group(1)}="{prefix}', content)
    return content.replace("<body ", f'<body data-root="{prefix}" ', 1)


def heading_ids(content):
    """Every H2 and H3 gets a unique id (footer and sidebar titles included), so AI and deep links can target any section."""
    used = set(re.findall(r'\bid="([^"]+)"', content))

    def add(m):
        base = slugify(re.sub(r"<[^>]+>", "", m.group(3)), 50) or "section"
        hid, n = base, 2
        while hid in used:
            hid, n = f"{base}-{n}", n + 1
        used.add(hid)
        return f'<h{m.group(1)} id="{hid}"{m.group(2)}>{m.group(3)}</h{m.group(1)}>'
    return re.sub(r'<h([23])((?:\s(?!id=)[^>]*)?)>(.*?)</h\1>', add, content, flags=re.S)


CLASS_LINK = re.compile(r'href="/(' + "|".join(map(re.escape, C)) + r')/(#[^"]*)?"')


def collection_links(content):
    """Hand-written links such as /building-construction/ (blog posts, guide copy) point at /collections/<license>/."""
    return CLASS_LINK.sub(lambda m: f'href="/collections/{m.group(1)}/{m.group(2) or ""}"', content)


def main_wrap(content):
    """One <main> per page that holds the H1: the page head (or home hero) plus the content column and its sidebar.
    The content column itself becomes div.maincol, which keeps the skip link target #content."""
    content = content.replace('<main id="content" class="', '<div id="content" class="maincol ').replace('<main id="content"', '<div id="content" class="maincol"').replace("</main>", "</div>")
    start = content.index("</header>\n") + len("</header>\n") if "</header>\n" in content else content.index("Skip to content</a>\n") + len("Skip to content</a>\n")
    end = content.index('<footer class="foot">')
    return content[:start] + "<main>\n" + content[start:end] + "</main>\n" + content[end:]


def write(path, content, sitemap=True, priority="0.6"):
    fp = os.path.join(OUT, path.strip("/"), "index.html") if not path.endswith(".html") else os.path.join(OUT, path.strip("/"))
    os.makedirs(os.path.dirname(fp) or ".", exist_ok=True)
    if '<div class="phead">' in content and 'class="fan' not in content.split('<div class="layout">')[0]:
        feat = [BYV[v] for v in CFG["featured"] if v in BYV and BYV[v]["img"]]
        k = sum(map(ord, path)) % max(1, len(feat))
        pick = (feat[k:] + feat[:k])[:3]
        content = re.sub(r'(<div class="phead"><div>.*?</div></div>)(</div>)?(<div class="layout">)', lambda m: m.group(1) + fan(pick) + (m.group(2) or "") + m.group(3), content, count=1, flags=re.S)
    open(fp, "w").write(relativize(path, heading_ids(collection_links(main_wrap(content)))))
    WRITTEN.append(os.path.relpath(fp, OUT))
    if sitemap:
        SITEMAP.append((path, priority))


def cover(c, big=False):
    lab, bg, fg, acc = gcol(c)
    return f'<div class="cover" style="background:{bg};color:{fg};--acc:{acc}" aria-hidden="true"><span>Louisiana</span><b>{e(C[c]["short"])}</b><span>{e(C[c]["code"])}</span></div>'


TYPE_PREF = {"books": 0, "tabbed": 1, "guide": 2, "course": 3, "questions": 4, "cards": 5}


def class_imgs(c, n=3):
    """Real product photos for a license: book and guide packages first, current editions only."""
    items = [x for x in by_class.get(c, []) if x["img"] and not x["old"]] or [x for x in by_class.get(c, []) if x["img"]]
    items = sorted(items, key=lambda x: (TYPE_PREF.get(x["tkey"], 9), x["price"]))
    out, seen = [], set()
    for x in items:
        if x["img"] not in seen:
            out.append(x)
            seen.add(x["img"])
    return out[:n]


def thumb(c, size=44):
    im = class_imgs(c, 1)
    if not im:
        return f'<i class="lth lth-c" style="background:{gcol(c)[1]}" aria-hidden="true"></i>'
    x = im[0]
    return f'<img class="lth" src="{e(x["img"])}&width={size * 2}" alt="{e(C[c]["name"])} study package" width="{size}" height="{size}" loading="lazy">'


def fan(items, cls="fan"):
    imgs = "".join(f'<img src="{e(x["img"])}&width=420" alt="{e(x["alt"])}" width="180" height="180" loading="lazy">' for x in items if x.get("img"))
    return f'<div class="{cls}">{imgs}</div>' if imgs else ""


GENERAL_POSTS = ["how-to-get-a-louisiana-contractor-license", "louisiana-business-and-law-exam-guide", "how-to-read-your-psi-candidate-bulletin"]


def posts_for(c, n=3):
    """Blog guides that cover a license, then the general guides, so every license and package page links into the cluster."""
    own = [p for p in POSTS if c in p.get("classes", [])]
    rest = [p for slug in GENERAL_POSTS for p in POSTS if p["slug"] == slug and p not in own]
    return (own + rest)[:n]


def price_html(p, cls="pr"):
    """Real price, with the store's compare-at price struck through when Shopify has one above it."""
    was = f'<s class="was">{money(p["compare"])}</s> ' if p.get("compare", 0) > p["price"] else ""
    return f'<span class="{cls}">{was}<b>{money(p["price"])}</b></span>'


HERO_TYPES = ["questions", "course", "books", "tabbed", "guide", "cards", "live", "rental", "ultimate", "one", "service", "other"]


def hero_tiles(items):
    """Up to four price tiles for a license hero: the cheapest current package in each of the main formats."""
    best = {}
    for x in items:
        if x["old"]:
            continue
        if x["tkey"] not in best or x["price"] < best[x["tkey"]]["price"]:
            best[x["tkey"]] = x
    tiles = [best[t] for t in HERO_TYPES if t in best][:4]
    out = ""
    for x in tiles:
        was = f'<s>{money(x["compare"])}</s>' if x.get("compare", 0) > x["price"] else ""
        out += (f'<a class="tile" href="{x["url"]}"><span class="tp">{was}<b>{money(x["price"])}</b></span>'
                f'<span class="tl">{e(x["tlabel"])}</span></a>')
    return f'<div class="tiles">{out}</div>'


def hero_art(c):
    ims = class_imgs(c, 3)
    if not ims:
        return cover(c)
    main_i = ims[0]
    back = "".join(f'<img class="lh-b{i}" src="{e(x["img"])}&width=420" alt="{e(x["alt"])}" width="210" height="210" loading="lazy">' for i, x in enumerate(ims[1:3], 1))
    return f'<figure class="lh-photo">{back}<img class="lh-main" src="{e(main_i["img"])}&width=900" alt="{e(main_i["alt"])}" width="440" height="440"><figcaption>{e(main_i["tlabel"])} · {money(main_i["price"])}</figcaption></figure>'


def post_imgs(post, n=3):
    out = []
    for c in post.get("classes", []):
        for x in class_imgs(c, n):
            if x not in out:
                out.append(x)
    return out[:n]


def post_li(p, hid):
    im = post_imgs(p, 1)
    img = f'<img class="pth" src="{e(im[0]["img"])}&width=240" alt="{e(im[0]["alt"])}" width="120" height="120" loading="lazy">' if im else ""
    return f'<li><a href="/blog/{p["slug"]}/">{img}<span><h3 id="{hid}">{e(p["title"])}</h3><p>{e(p["description"])}</p></span></a></li>'


def pcard(p):
    bg = gcol(p["cls"])[1]
    img = f'<img src="{e(p["img"])}&width=480" alt="{e(p["alt"])}" loading="lazy" width="240" height="240">' if p["img"] else ""
    add = f'<button class="btn sm ghost" type="button" data-add data-v="{p["variant"]}" data-t="{e(p["nice"])}" data-p="{p["price"]:.2f}" data-c="{bg}" data-u="{p["url"]}">Add to shelf</button>'
    old = ' <span class="ty">older code edition</span>' if p["old"] else ""
    return (f'<li class="pcard" data-type="{p["tkey"]}"><div class="im">{img}</div><span class="ty">{e(p["tlabel"])}</span>'
            f'<a class="t" href="{p["url"]}">{e(p["nice"])}</a>{old}<div class="row">{price_html(p)}'
            f'<a class="btn sm" href="{p["cart"]}">Buy now</a></div>{add}</li>')


def itemlist_ld(items, path, name):
    return {"@context": "https://schema.org", "@type": "ItemList", "name": name, "url": SITE + path, "numberOfItems": len(items),
            "itemListElement": [{"@type": "ListItem", "position": i, "url": SITE + x["url"], "name": x["nice"]} for i, x in enumerate(items, 1)]}


# ------------------------------------------------------------------ copy helpers per group
def license_sentence(c):
    g = C[c]["group"]
    if g in ("major", "sub", "specialty"):
        return ("A commercial license is needed for commercial projects of $50,000 or more, for electrical, mechanical or plumbing work over $10,000, "
                "and for hazardous materials work of any size. Subcontractors and specialty trades on commercial projects of $50,000 or more need one too.")
    if g == "residential":
        return ("A residential license is needed for homes and duplexes of up to three floors when the job is over $50,000, and for home improvement "
                "on an existing home over $50,000. Home improvement from $7,500 to $50,000 needs a registration instead.")
    if g == "start":
        return "Every LSLBC license type needs a qualifying party who has completed Business and Law: commercial, residential, home improvement and mold remediation."
    if g == "nascla":
        return ("Louisiana accepts a passing NASCLA score for three classifications: Building Construction, Residential Construction and Electrical. "
                "You still complete the Louisiana Business and Law course and test.")
    if g == "electrician":
        return ("Louisiana licenses the electrical contracting business through the LSLBC, but journeyman and master electricians are licensed by parishes and cities. "
                "New Orleans issues its own Class A master and Class D journeyman licenses after ICC exams.")
    if g == "nola":
        return "The City of New Orleans licenses stationary engineers who run boilers, refrigeration, air conditioning and engines in buildings. ICC gives the exams for the city."
    if g == "plumbing":
        return ("The Louisiana State Plumbing Board licenses plumbers and natural gas fitters statewide. A plumbing contractor working on commercial jobs over $10,000 also holds "
                "the LSLBC Plumbing classification, which uses the plumbing license as its credential.")
    if g == "codes":
        return "ICC national standard exams are used by many Louisiana parishes and cities for local licenses and code official certifications."
    return "Licensing services handle the paperwork around a Louisiana license, from forming the LLC to filing the LSLBC application, so the qualifying party can focus on the exams."


def steps_for(c):
    g, short = C[c]["group"], C[c]["short"]
    if g in ("major", "sub", "specialty", "residential"):
        return [("Apply to the LSLBC", f"Apply online, add the {short} classification and name a qualifying party."),
                ("Show the financials", "File the financial statement; residential applicants also send liability and workers' compensation certificates."),
                ("Finish Business and Law", "Take the 50-question course test in the LSLBC portal after the approval email arrives."),
                ("Pass the trade exam at PSI", f"Book the {short} exam with PSI, which has scheduled LSLBC trade exams since August 5, 2025."),
                ("Get the license", "The board emails you when the license is issued; print the certificate from the portal.")]
    if g == "start":
        return [("Apply to the LSLBC", "Name a qualifying party on the license application."),
                ("Watch for the approval email", "The Examination Approval Notice tells the qualifier the course is open."),
                ("Study the NASCLA Louisiana guide", "The questions follow the business, law and project management topics."),
                ("Take the test in the portal", "50 questions, about 30 to 45 minutes, 70 to pass."),
                ("Finish any trade exam", "Classifications with a trade exam still need it at PSI.")]
    if g == "nascla":
        return [("Pass the NASCLA exam", "Take the NASCLA exam at PSI or use a passing score you already have."),
                ("Apply to the LSLBC", "Answer yes to the NASCLA question and send the transcript from the NASCLA database."),
                ("Finish Business and Law", "Complete the Louisiana course test in the LSLBC portal."),
                ("Get the license", "The board issues the license once every requirement is met.")]
    if g == "electrician":
        return [("Check your parish or city", "Each parish or city sets its own experience rules and exam; New Orleans uses ICC exams."),
                ("Log your experience", "New Orleans, for example, asks for years of supervised work before the journeyman exam."),
                ("Pass the exam", "Study the code edition your jurisdiction uses and score 70 or better."),
                ("Add the state contractor license", "To contract electrical work over $10,000, hold the LSLBC Electrical classification too.")]
    if g == "nola":
        return [("Confirm the class", "First, second or third class, and boilers, refrigeration, air conditioning or engines."),
                ("Register for the ICC exam", "ICC publishes the New Orleans contractor and trades bulletin with the references."),
                ("Pass and apply", "Send the passing result to New Orleans Safety and Permits with the application.")]
    if g == "plumbing":
        return [("Meet the State Plumbing Board rules", "Experience and exam rules come from the board's regulations."),
                ("Pass the board exams", "Master plumbers and master gas fitters take written and practical exams."),
                ("Study business and law", "The Louisiana master plumber edition of the NASCLA guide covers the business side."),
                ("Add the LSLBC Plumbing classification", "Needed for commercial plumbing contracts over $10,000.")]
    if g == "codes":
        return [("Find the exam code", "Your jurisdiction or bulletin names the ICC exam."),
                ("Get the listed references", "ICC exams are open book on the code books the bulletin lists."),
                ("Practice and schedule", "Book with ICC once you score well on practice tests.")]
    return [("Pick your classification", "Choose the license and classes you need."),
            ("Let us file", "We prepare the LSLBC application or the business formation."),
            ("Study for the exams", "Pair the service with a package for your trade exam.")]


def exam_section(c):
    facts = C[c]["facts"]
    short = C[c]["short"]
    g = C[c]["group"]
    if facts:
        rows = "".join(f"<tr><td>{e(k)}</td><td class=\"num\">{e(v)}</td></tr>" for k, v in facts)
        src = {"building-construction": "the LSLBC Building Construction bulletin (revised October 7, 2022)",
               "residential-construction": "the LSLBC Residential Construction bulletin (revised August 10, 2022)",
               "electrical-statewide": "the LSLBC Electrical Work (Statewide) bulletin (revised November 6, 2023)",
               "business-and-law": "the LSLBC page on what happens after you apply"}.get(c, "the board and testing provider")
        intro = (f"The {short} facts below come from {src}. PSI now publishes the current bulletin, so confirm the count, time and allowed books before test day.")
        return f'<section>{h2(f"What is on the {short} exam?")}<p>{intro}</p><div class="tbl"><table><thead><tr><th>Item</th><th>Detail</th></tr></thead><tbody>{rows}</tbody></table></div></section>'
    if g in ("major", "sub", "specialty", "residential"):
        t = (f"The {short} trade exam is a multiple-choice test scheduled through PSI. The board lists the study references for every trade exam in the "
             f"candidate information bulletin, which you open from the PSI scheduling page once you pick the exam. Most LSLBC trade exams need a 70 to pass. "
             f"Buy the references the bulletin names, then tab them so you can find tables and rules quickly if the exam allows books.")
    elif g in ("nola", "codes", "plumbing", "electrician", "nascla"):
        t = (f"The {short} exam uses the references in its candidate bulletin. ICC and PSI exams are timed, multiple choice and usually need 70 to pass. "
             f"Check the bulletin for the code edition, because older and newer editions are both sold and the wrong one costs points.")
    else:
        t = ("No exam comes with these services. They pair with the exam packages for your classification so the license is ready the day you pass. "
             "The application service prepares and files the LSLBC application with you; the formation setup files a Louisiana corporation or LLC with the Secretary of State, "
             "which business entities need before they license; and the 1 Package bundles both with the study material for one classification.")
    return f'<section>{h2(f"What is on the {short} exam?")}<p>{t}</p></section>'


def class_faq(c, items):
    short, name, g = C[c]["short"], C[c]["name"], C[c]["group"]
    lo, hi = price_range(items)
    cheapest = min(items, key=lambda x: x["price"])
    q = []
    if g in ("major", "sub", "specialty", "residential"):
        q.append((f"Who gives the Louisiana {short} exam?", f"PSI Services schedules and gives it. All LSLBC trade exams moved to PSI on August 5, 2025."))
        q.append((f"Do I also need Business and Law for {short}?", f"Yes. Each qualifying party completes the Louisiana Business and Law course and 50-question test once, in the LSLBC portal, with a 70 to pass. See the <a href=\"/business-and-law/\">Business and Law page</a>."))
        q.append((f"What is the {short} classification code?", f"The LSLBC lists {name} as classification {C[c]['code']} on its exams and classifications list."))
    if g == "residential":
        q.append(("When do I need a residential license?", "For homes and duplexes over $50,000, labor and materials included, and for home improvement over $50,000. Residential and home improvement applicants send $100,000 general liability and workers' compensation certificates."))
    elif g in ("major", "sub", "specialty"):
        q.append(("When do I need a commercial license?", "For commercial projects of $50,000 or more, electrical, mechanical or plumbing work over $10,000, and hazardous materials work from $1."))
    if g == "start":
        q += [("How many questions are on Louisiana Business and Law?", "50 questions. It takes about 30 to 45 minutes and you need a 70 to pass."),
              ("Where do I take it?", "Online in the LSLBC Contractor Licensing Portal after the board emails your Examination Approval Notice."),
              ("Do I take it again for each classification?", "No. Qualifiers who already completed Business and Law do not get a new approval notice for it."),
              ("Which book covers it?", "The Louisiana edition of the NASCLA Contractor's Guide to Business, Law and Project Management covers the business, law and project management topics.")]
    if g == "nascla":
        q += [("Does Louisiana accept NASCLA?", "Yes, for Building Construction, Residential Construction and Electrical. You send the transcript from the NASCLA Examination Database with the application."),
              ("Do I still need Business and Law?", "Yes. NASCLA replaces the trade exam only; the Louisiana Business and Law course test is still required.")]
    if g == "electrician":
        q += [("Does Louisiana have a statewide electrician license?", "No. Journeyman and master electricians are licensed by parishes and cities. The state license is the LSLBC Electrical classification for contractors."),
              ("Which code edition should I study?", "The one your parish or city has adopted. We sell 2026, 2023 and older NEC editions; older ones are marked on each package page.")]
        if "new-orleans" in c:
            q.append(("Who gives the New Orleans electrician exams?", "ICC gives the exams and the City of New Orleans Department of Safety and Permits issues the license."))
    if g == "nola":
        q += [("Who gives the New Orleans stationary engineer exams?", "ICC, using the New Orleans contractor and trades bulletin. The city issues the license."),
              ("Which class should I take?", "The class matches the size of the plant you will run. Check with New Orleans Safety and Permits before you register.")]
    if g == "plumbing":
        q += [("Who licenses plumbers in Louisiana?", "The Louisiana State Plumbing Board. It is the only agency that licenses plumbers and gas fitters in the state."),
              ("Is there a business and law book for master plumbers?", "Yes. The Louisiana master plumber and master natural gas fitter edition of the NASCLA guide covers it.")]
    if g == "codes":
        q += [("Are ICC exams open book?", "Most ICC contractor and trades exams allow the code books listed in the bulletin. Check yours before you tab books."),
              ("Which Louisiana licenses use ICC exams?", "New Orleans uses ICC for electricians, mechanical and stationary engineers, and many parishes use ICC for code officials.")]
    if g == "setup":
        q += [("What does the application service do?", "We prepare and file the LSLBC application with you, so the qualifying party only signs and tests."),
              ("Can you form my LLC too?", "Yes. The formation setup files a Louisiana corporation or LLC with the Secretary of State.")]
    q.append((f"What is the cheapest way to study for {short}?", f"The lowest-priced package is {e(cheapest['nice'])} at {money(cheapest['price'])}. Packages run from {money(lo)} to {money(hi)}."))
    q.append(("How do books ship?", "Free by USPS Media Mail inside the US, usually 2 to 8 business days. Online courses and question banks arrive by email."))
    q.append(("Can I return a package?", "All sales are final under the 1 Exam Prep refund policy, so check your bulletin before you order."))
    q.append(("Can I buy several packages at once?", "Yes. Add each one to your shelf and check out once; the shelf builds a single 1examprep.com cart."))
    return q[:10] if len(q) >= 6 else q + [("Who do I call with questions?", f"Call {PHONE} or email {EMAIL}.")] * 0


# ------------------------------------------------------------------ license pages
def class_page(c):
    items = by_class[c]
    cur = [x for x in items if not x["old"]] or items
    d = C[c]
    short, name, g = d["short"], d["name"], d["group"]
    lo, hi = price_range(items)
    path = cls_url(c)
    is_lslbc = g in ("major", "sub", "specialty", "residential")
    kind = {"start": "test", "nascla": "exam route", "electrician": "license exams", "nola": "license exams", "plumbing": "exams",
            "codes": "exams", "setup": "services"}.get(g, "classification")
    h1t = f"{name} Exam Prep" if g != "setup" else f"Louisiana {name}"
    if is_lslbc or g in ("start",):
        h1t = f"Louisiana {name} Exam Prep"
    test_s = {"start": "complete it online in the LSLBC portal: 50 questions with a 70 to pass",
              "nascla": "pass the NASCLA exam at PSI and the Louisiana Business and Law test",
              "electrician": "pass the exam their parish or city requires", "nola": "pass the ICC exam the city requires",
              "plumbing": "pass the State Plumbing Board exams", "codes": "pass the ICC exam their jurisdiction names",
              "setup": "use these services alongside their exam study"}.get(g, f"pass a PSI trade exam and the Business and Law test")
    lead = (f"Louisiana {name} covers {d['scope']}. Candidates {test_s}. We carry {len(items)} study "
            f"{'package' if len(items) == 1 else 'packages'} for it, from {money(lo)} to {money(hi)}, and books ship free by USPS Media Mail.")
    if wc(lead) > 60:
        lead = (f"{name} covers {d['scope'].split(';')[0].split('. ')[0]}. Candidates {test_s}. We carry {len(items)} "
                f"{'package' if len(items) == 1 else 'packages'} from {money(lo)} to {money(hi)}, with free Media Mail on books.")
    if wc(lead) > 60:
        lead = f"{name} covers {d['scope'].split(';')[0].split('. ')[0].split(',')[0]}. Candidates {test_s}. We carry {len(items)} packages from {money(lo)} to {money(hi)}."
    if wc(lead) < 40:
        lead += " Each package page links straight to checkout."
    types = OrderedDict()
    for x in items:
        types.setdefault(x["tkey"], []).append(x)
    tk = [f"{e(name)} is {'classification ' + e(d['code']) if is_lslbc else e(d['code'])} for {e(d['lic'].lower())} work.",
          f"Testing: {e(d['test'])}.",
          f"{len(items)} packages from {money(lo)} to {money(hi)}, in {len(types)} formats.",
          "Books ship free by USPS Media Mail; courses arrive by email."]
    if is_lslbc:
        tk.insert(2, "PSI has scheduled every LSLBC trade exam since August 5, 2025.")
    for k, v in d["facts"][:2]:
        tk.append(f"{e(k)}: {e(v)}.")
    st = steps_for(c)
    steps = '<ol class="steps">' + "".join(f"<li><span><b>{e(a)}</b>{e(b)}</span></li>" for a, b in st) + "</ol>"
    # format comparison
    trows = "".join(f'<tr><td>{e(v[0]["tlabel"])}</td><td>{e(v[0]["twhat"])}</td><td class="num">{money(min(x["price"] for x in v))}</td><td>{len(v)}</td></tr>'
                    for k, v in types.items())
    cmp = (f'<section>{h2(f"Which {short} package should I buy?")}<p>Pick by how you study. Book packages hold the references the bulletin names; '
           f'tabbed sets save time when books are allowed; online courses add lessons and timed practice; rentals cost less up front.</p>'
           f'<div class="tbl"><table><thead><tr><th>Format</th><th>What you get</th><th>From</th><th>Options</th></tr></thead><tbody>{trows}</tbody></table></div></section>')
    # product listing, split so no section runs past 400 words
    chips = ""
    if len(types) > 1:
        chips = '<div class="chips"><button class="chip on" type="button" data-filter="all">All<span>' + str(len(items)) + "</span></button>" + "".join(
            f'<button class="chip" type="button" data-filter="{k}">{e(v[0]["tlabel"])}<span>{len(v)}</span></button>' for k, v in types.items()) + "</div>"
    if len(items) <= 10:
        listing = f'<section>{h2(f"All {short} packages", "packages")}<p>Every {e(short)} package with its format, price and a Buy now link that opens checkout. Add several to your shelf to buy them in one order.</p>{chips}<ul class="grid">{"".join(pcard(x) for x in items)}</ul></section>'
    else:
        chunks, cur_chunk = [], []
        for k, v in types.items():
            if cur_chunk and sum(len(x) for x in cur_chunk) + len(v) > 9:
                chunks.append(cur_chunk)
                cur_chunk = []
            cur_chunk.append(v)
        if cur_chunk:
            chunks.append(cur_chunk)
        listing = ""
        for i, ch in enumerate(chunks):
            labels = " and ".join(sorted({v[0]["tlabel"].lower() for v in ch}))
            title = f"{short} packages: {labels}"
            listing += f'<section>{h2(title[:90], "packages" if i == 0 else f"packages-{i + 1}")}{chips if i == 0 else ""}<ul class="grid">{"".join(pcard(x) for v in ch for x in v)}</ul></section>'
    rel = [x for x in CLASS_LIST if C[x]["group"] == g and x != c][:8]
    if g != "start":
        rel = ["business-and-law"] + rel
    related = f'<section>{h2(f"Which licenses are related to {short}?")}<p>Classifications in the same group, and the guides that explain the whole process:</p><ul class="related">' + "".join(
        f'<li><a href="{cls_url(x)}">{thumb(x, 28)}{e(C[x]["short"])}</a></li>' for x in rel[:8]) + '<li><a href="/how-to-get-licensed/">How to get licensed</a></li><li><a href="/licenses/">All licenses</a></li></ul></section>'
    srcs = [("the LSLBC exams and classifications list", LSLBC_CLASSES), ("LSLBC license types", LSLBC_TYPES), ("the LSLBC PSI testing notice", LSLBC_PSI)]
    if g == "electrician":
        srcs = [("New Orleans Class A license", NOLA_A), ("New Orleans Class D license", NOLA_D), ("LSLBC license types", LSLBC_TYPES)]
    elif g == "nola":
        srcs = [("the ICC New Orleans contractor and trades bulletin", ICC_NOLA), ("LSLBC license types", LSLBC_TYPES)]
    elif g == "plumbing":
        srcs = [("La. R.S. 37:1361 (State Plumbing Board)", SPBLA), ("the LSLBC exams and classifications list", LSLBC_CLASSES)]
    elif g == "start":
        srcs = [("the LSLBC page on what happens after you apply", LSLBC_AFTER), ("LSLBC license types", LSLBC_TYPES)]
    elif g == "nascla":
        srcs = [("LSLBC licensing application questions", "https://www.lslbc.louisiana.gov/licensing-application-questions/"), ("NASCLA", NASCLA), ("LSLBC license types", LSLBC_TYPES)]
    faq = class_faq(c, items)
    cov = f'<section>{h2(f"What does the {short} classification cover?" if is_lslbc else f"What is the {short} license?")}<p>{e(name)} covers {e(d["scope"])}. {license_sentence(c)}</p></section>'
    how = f'<section>{h2(f"How do you get licensed for {short}?")}<p>The usual order for {e(short)}, with each step linked from the <a href="/how-to-get-licensed/">license guide</a>:</p>{steps}</section>'
    gp = posts_for(c, 3)
    guides = (f'<section>{h2(f"Which guides cover the {short} exam?")}<p>Longer guides from the blog that explain the {e(short)} exam, the license steps and how to study. '
              f'Each one links back here and to the packages it recommends.</p><ul class="posts">' + "".join(post_li(x, "g-" + x["slug"][:40]) for x in gp) + "</ul></section>") if gp else ""
    main = (f'<main id="content"><section>{takeaways(tk)}</section>{cov}{how}{exam_section(c)}{cmp}{listing}{guides}'
            f'{faq_html(faq, f"What do people ask about {short}?")}{related}{sources_html(srcs)}</main>')
    facts_rows = [("Code", d["code"]), ("License", d["lic"]), ("Tested by", d["test"]), ("Packages", str(len(items))), ("Price range", f"{money(lo)} to {money(hi)}")]
    side = ('<aside class="side"><div class="card"><h3 class="ct">At a glance</h3><dl class="facts">' + "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in facts_rows) +
            f'</dl><a class="btn" style="width:100%;justify-content:center;margin-top:14px" href="#packages">See the packages</a></div>{route_card()}{help_card()}</aside>')
    title = fit(f"Louisiana {short} Exam Prep" if g not in ("nola", "codes", "setup", "electrician") else f"{short} Exam Prep")
    if g == "setup":
        title = fit("Louisiana Contractor License and LLC Setup")
    desc = desc_fit(f"{name}: {len(items)} study packages from {money(lo)}. Exam facts, the license steps and free Media Mail on books for the Louisiana {short} exam.")
    bc = [("Home", "/"), ("Licenses", "/licenses/"), (short, None)]
    about = {"@type": "Thing", "name": f"Louisiana {name} license"}
    ld = [dict(webpage_ld(h1t, path, desc, "CollectionPage", about), mainEntity={"@id": SITE + path + "#list"}),
          dict(itemlist_ld(items, path, f"{name} study packages"), **{"@id": SITE + path + "#list"}), faq_ld(faq), crumbs_ld(bc, path)]
    page = (head(title, desc, path, ld) + body_open() + header("/licenses/") + crumbs(bc) +
            f'<section class="lhero"><div class="wrap lhero-in"><div class="lh-copy"><div class="kicker">{e(GROUPS[g][0])} · {e(d["code"])}</div><h1>{e(h1t)}</h1>'
            f'<p class="lead">{lead}</p>{hero_tiles(items)}'
            f'<div class="lh-cta"><a class="btn cta2" href="#packages">View all {len(items)} packages</a><span class="meta-line">Books ship free · <time datetime="{UPDATED}">Updated {UPDATED_TEXT}</time></span></div></div>'
            f'<div class="lh-art">{hero_art(c)}</div></div></section>'
            f'<div class="wrap"><div class="layout">{main}{side}</div></div>' + footer())
    write(path, page, priority="0.8")


# ------------------------------------------------------------------ product pages
def product_page(p):
    c = p["cls"]
    d = C[c]
    short = d["short"]
    allc = by_class[c]
    k = allc.index(p)
    sib = [allc[(k + i) % len(allc)] for i in range(1, len(allc))]  # next packages in the license, wrapping, so every package is linked from its neighbours
    path = p["url"]
    ship_txt = ("ships free by USPS Media Mail, usually in 2 to 8 business days" if p["ship"] else "arrives by email, usually the same or next business day")
    if p["ship"] and re.search(r"rental|ultimate|1 package", p["title"], re.I):
        ship_txt = "ships free by USPS Media Mail; allow up to 15 business days for rental, Ultimate and 1 Package orders"
    lead = (f"{p['nice']} is {p['twhat']} for the Louisiana {short} exam. It costs {money(p['price'])} and {ship_txt}. "
            f"Buy it now, or add it to your shelf with other packages and check out once.")
    if wc(lead) > 60:
        lead = f"This {p['tlabel'].lower()} is {p['twhat']} for the Louisiana {short} exam. It costs {money(p['price'])} and {ship_txt}. Buy it now or add it to your shelf."
    if wc(lead) < 40:
        lead += f" It is one of {len(by_class[c])} packages we carry for {short}."
    desc_txt = clean_sentences(p["raw_desc"], 120)
    what = (f'<section>{h2(f"What do you get with this {p["tlabel"].lower()}?")}<p>{e(desc_txt) if desc_txt else ""}</p>'
            f'<p>In short: {e(p["twhat"])}. The format is {e(p["tlabel"].lower())}, and the order {"includes printed material" if p["ship"] else "is delivered online, with nothing to ship"}.</p></section>')
    old = ""
    if p["old"]:
        newer = [x for x in by_class[c] if not x["old"]]
        old = f'<p class="note">This package follows an older code edition ({p["year"]}). Most Louisiana jurisdictions test on a newer edition; see the <a href="{cls_url(c)}">current {e(short)} packages</a> unless your bulletin names this one.</p>'
    which = (f'<section>{h2("Which Louisiana exam is it for?")}<p>{e(p["tlabel"])} packages like this one are listed under {e(d["name"])}'
             f'{" (LSLBC classification " + e(d["code"]) + ")" if d["group"] in ("major", "sub", "specialty", "residential") else ""}. '
             f'Exam facts, the license steps and every other package for the classification are on the <a href="{cls_url(c)}">{e(short)} license page</a>, '
             f'and the whole process is in the <a href="/how-to-get-licensed/">Louisiana license guide</a>.</p>{old}</section>')
    gl = ", ".join(f'<a href="/blog/{x["slug"]}/">{e(x["title"])}</a>' for x in posts_for(c, 2))
    steps_o = ('<ol class="steps"><li><span><b>Check your bulletin</b>Match the references and code edition to your PSI or ICC bulletin.</span></li>'
               '<li><span><b>Buy now or add to your shelf</b>Buy now opens checkout with this item; the shelf collects several packages for one order.</span></li>'
               '<li><span><b>Check out at 1examprep.com</b>Pay once; books ship and online access arrives by email.</span></li></ol>')
    deliver = (f'<section>{h2("How do ordering and delivery work?")}{steps_o}<p>For study tips, read {gl}. Press Buy now to go straight to checkout at 1examprep.com with this item in the cart. '
               f'The order {ship_txt}. All sales are final under the 1 Exam Prep refund policy, so match the package to your bulletin first. '
               f'Questions before you order? Call {PHONE}.</p></section>')
    rows = "".join(f'<tr><td><a href="{x["url"]}">{e(x["tlabel"])}</a></td><td>{e(x["nice"][:80])}</td><td class="num">{money(x["price"])}</td></tr>' for x in sib[:7])
    comp = (f'<section>{h2(f"How does it compare with other {short} packages?")}<p>Other {e(short)} options, cheapest format first. Prices are the current 1examprep.com prices.</p>'
            f'<div class="tbl"><table><thead><tr><th>Format</th><th>Package</th><th>Price</th></tr></thead><tbody><tr><td>{e(p["tlabel"])}</td><td>{e(p["nice"][:80])} (this page)</td><td class="num">{money(p["price"])}</td></tr>{rows}</tbody></table></div></section>') if sib else ""
    faq = [(f"How much is the {p['tlabel'].lower()}?", f"{money(p['price'])} at 1examprep.com."),
           ("How is it delivered?", "Books ship free by USPS Media Mail inside the US. " + ("This one ships." if p["ship"] else "This one is online, so access arrives by email.")),
           ("Which exam does it cover?", f"The Louisiana {e(d['name'])} exam. See the <a href=\"{cls_url(c)}\">{e(short)} page</a> for the exam facts."),
           ("Can I return it?", "All sales are final under the 1 Exam Prep refund policy."),
           ("Can I order it with other packages?", "Yes. Add it to your shelf, add the rest, and check out once."),
           ("Do I also need Business and Law?", "Every LSLBC qualifying party completes Business and Law once. Local electrician, plumbing and New Orleans licenses follow their own rules." if d["group"] != "start" else "This package is for Business and Law itself: 50 questions online with a 70 to pass.")]
    tk = [f"Price: {money(p['price'])}.", f"Format: {e(p['tlabel'])}.", f"For the Louisiana {e(short)} exam.", ("Ships free by USPS Media Mail." if p["ship"] else "Delivered by email; nothing ships.")]
    main = (f'<main id="content"><section><p class="lead">{e(lead)}</p>{takeaways(tk)}</section>{what}{which}{deliver}{comp}'
            f'{faq_html(faq, "What do buyers ask about this package?")}{sources_html([("the 1 Exam Prep refund policy", schemakit.RETURN_POLICY_URL), ("the LSLBC exams and classifications list", LSLBC_CLASSES)])}</main>')
    bg = gcol(c)[1]
    img = f'<img src="{e(p["img"])}&width=640" alt="{e(p["alt"])}" width="280" height="280" style="width:100%;height:auto;border-radius:14px;background:#ece7dc">' if p["img"] else ""
    side = (f'<aside class="side"><div class="card buy">{img}<div class="price">{price_html(p, "pp")}</div><dl class="facts"><div><dt>Format</dt><dd>{e(p["tlabel"])}</dd></div>'
            f'<div><dt>Delivery</dt><dd>{"Free Media Mail" if p["ship"] else "Email"}</dd></div><div><dt>License</dt><dd><a href="{cls_url(c)}">{e(short)}</a></dd></div></dl>'
            f'<a class="btn" href="{p["cart"]}">Buy now · {money(p["price"])}</a>'
            f'<button class="btn ghost" type="button" data-add data-v="{p["variant"]}" data-t="{e(p["nice"])}" data-p="{p["price"]:.2f}" data-c="{bg}" data-u="{path}">Add to shelf</button></div>{route_card()}{help_card()}</aside>')
    title = fit(f"{p['nice']}", " | Louisiana")
    desc = desc_fit(f"{p['nice']}: {money(p['price'])}. {p['tlabel']} for the Louisiana {short} exam. {'Free USPS Media Mail.' if p['ship'] else 'Online access by email.'}")
    bc = [("Home", "/"), ("Licenses", "/licenses/"), (short, cls_url(c)), (p["tlabel"], None)]
    url = SITE + path
    prod = schemakit.product_ld(p["nice"], url, [p["img"]] if p["img"] else [SITE + "/assets/og.png"], p["raw_desc"], p["sku"], f"{d['name']} exam prep",
                                [{"price": p["price"], "title": "Default Title"}], p["ptype_raw"] or p["tlabel"], fallback=lead)
    prod["@context"] = "https://schema.org"
    prod["offers"][0]["url"] = url
    prod["potentialAction"] = {"@type": "BuyAction", "target": p["cart"], "name": "Buy now at 1examprep.com"}
    ld = [prod, webpage_ld(p["nice"], path, desc, "ItemPage", {"@id": url + "#product"}), faq_ld(faq), crumbs_ld(bc, path)]
    if p["tkey"] in ("course", "live", "questions"):
        ld.insert(1, {"@context": "https://schema.org", "@type": "Course", "@id": url + "#course", "name": p["nice"], "url": url,
                      "description": desc, "inLanguage": "en-US", "educationalLevel": "Professional licensing",
                      "about": f"Louisiana {d['name']} exam", "teaches": f"Preparation for the Louisiana {d['name']} exam",
                      "provider": {"@type": "Organization", "name": "1 Exam Prep", "url": "https://1examprep.com"},
                      "offers": [{"@type": "Offer", "category": "Paid", "price": f"{p['price']:.2f}", "priceCurrency": "USD", "url": url, "availability": "https://schema.org/InStock"}],
                      "hasCourseInstance": [{"@type": "CourseInstance", "courseMode": "Blended" if p["tkey"] == "live" else "Online",
                                             "location": {"@type": "VirtualLocation", "url": url}}]})
    page = (head(title, desc, path, ld, ogtype="product") + body_open() + header("/licenses/") + crumbs(bc) +
            f'<div class="wrap"><div class="phead"><div><div class="kicker">{e(p["tlabel"])} · {e(short)}</div><h1>{e(p["nice"])}</h1>'
            f'<div class="meta-line">{money(p["price"])} · <time datetime="{UPDATED}">Updated {UPDATED_TEXT}</time></div></div>{fan([p], "fan one") or cover(c)}</div>'
            f'<div class="layout">{main}{side}</div></div>' + footer())
    write(path, page, priority="0.6")


# ------------------------------------------------------------------ hub pages
def licenses_page():
    path = "/licenses/"
    secs = ""
    for g in GROUP_ORDER:
        cs = [c for c in CLASS_LIST if C[c]["group"] == g]
        if not cs:
            continue
        lab, bg = GROUPS[g][0], GROUPS[g][1]
        one = lambda c: (f'<a class="onepk" href="{by_class[c][0]["url"]}">The {e(C[c]["short"])} package: {e(by_class[c][0]["tlabel"].lower())}, {money(by_class[c][0]["price"])}</a>' if len(by_class[c]) == 1 else "")
        lis = "".join(f'<li><a href="{cls_url(c)}">{thumb(c)}<b>{e(C[c]["name"])}</b> <span>{e(C[c]["code"])} · from {money(price_range(by_class[c])[0])}</span></a>{one(c)}</li>' for c in cs)
        intro = license_sentence(cs[0])
        secs += f'<section class="lgroup" id="{g}">{h2(lab, g + "-list")}<p>{intro}</p><ul>{lis}</ul></section>'
    n = len(CLASS_LIST)
    lead = (f"This index lists all {n} Louisiana licenses and classifications we carry exam prep for, grouped the way the LSLBC and local boards group them. "
            f"Each page has the exam facts, the license steps and every package, {len(products)} in all, with prices and Buy now links.")
    tk = [f"{n} license pages and {len(products)} packages.", "LSLBC classifications are tested by PSI; New Orleans licenses by ICC.",
          "Every qualifying party also completes Business and Law.", "Type a trade in the finder to filter the list."]
    faq = [("How many LSLBC classifications are there?", "The LSLBC list has 8 commercial major classifications, dozens of subclassifications and specialty classifications, two residential classifications, home improvement and mold remediation."),
           ("Which classification do most general contractors hold?", "Building Construction (classification 1) for commercial work, plus Residential Construction for homes."),
           ("Does a classification need its own exam?", "Most do. Some need a credential instead, such as Plumbing, asbestos and lead abatement, and Landscaping, and Labor Only needs no trade exam."),
           ("Where do I check the list myself?", f'On the <a href="{LSLBC_CLASSES}">LSLBC exams and classifications page</a>.'),
           ("Are electricians licensed by the state?", "The state licenses electrical contractors. Journeyman and master electricians are licensed by parishes and cities."),
           ("Can I hold several classifications?", "Yes. Add each to the application; each one with a trade exam needs its own exam.")]
    main = (f'<main id="content"><section><p class="lead">{lead}</p><label for="lfind" class="vh">Filter licenses</label>'
            f'<div class="finder"><input id="lfind" type="search" placeholder="Filter: roofing, HVAC, levees, electrician"></div>{takeaways(tk)}</section>'
            f'<section>{h2("How do I find my classification?")}<p>Start with the license type: commercial for jobs of $50,000 or more, residential for homes over $50,000. Then find the trade in the groups below, or type it in the filter. If your approval email or PSI bulletin names a classification code such as 1.11 or S.4, the code is shown beside each license. Electricians, plumbers and New Orleans trades are licensed outside the LSLBC and have their own groups.</p></section>'
            f'<div class="lgroups">{secs}</div>{faq_html(faq, "What do people ask about the license list?")}{sources_html([("the LSLBC exams and classifications list", LSLBC_CLASSES), ("LSLBC license types", LSLBC_TYPES)])}</main>')
    desc = desc_fit(f"All {n} Louisiana contractor licenses and classifications with exam prep: commercial, residential, electricians, New Orleans ICC and NASCLA.")
    bc = [("Home", "/"), ("Licenses", None)]
    il = {"@context": "https://schema.org", "@type": "ItemList", "@id": SITE + path + "#list", "name": "Louisiana contractor licenses", "numberOfItems": n,
          "itemListElement": [{"@type": "ListItem", "position": i, "url": SITE + cls_url(c), "name": C[c]["name"]} for i, c in enumerate(CLASS_LIST, 1)]}
    ld = [webpage_ld("Louisiana contractor licenses", path, desc, "CollectionPage"), il, faq_ld(faq), crumbs_ld(bc, path)]
    page = (head(fit("All Louisiana Contractor Licenses and Exams"), desc, path, ld) + body_open() + header(path) + crumbs(bc) +
            f'<div class="wrap"><div class="phead"><div><div class="kicker">License index</div><h1>Every Louisiana contractor license we cover</h1>'
            f'<div class="meta-line">{n} licenses · {len(products)} packages · <time datetime="{UPDATED}">Updated {UPDATED_TEXT}</time></div></div></div>'
            f'<div class="layout">{main}<aside class="side">{route_card()}{help_card()}</aside></div></div>' + footer())
    write(path, page, priority="0.9")


def featured_books():
    out = []
    cats = {"start": "Business & Law", "plumbing": "Business & Law", "electrician": "Electrical", "major": "Building", "sub": "Mechanical & Site",
            "specialty": "Building", "residential": "Building", "nascla": "Building", "nola": "Mechanical & Site", "codes": "Building", "setup": "Building"}
    pal = ["#1f3a5f,#152a46,#e9c46a,#f4f1ea,#e9c46a", "#2f6f6a,#23534f,#f4f1ea,#f4f1ea,#e9c46a", "#f2b134,#c98d1e,#141414,#141414,#141414",
           "#232326,#151517,#f2b134,#f2b134,#f2b134", "#b5462e,#8f3522,#f4f1ea,#f4f1ea,#f2b134", "#cfe3ea,#a9c6d1,#1f3a5f,#10324a,#1f3a5f",
           "#3b2f63,#2b2249,#f2b134,#f4f1ea,#f2b134", "#5f7334,#4c5c29,#f4f1ea,#f4f1ea,#e9c46a", "#ecebe6,#cfccc4,#b5462e,#141414,#b5462e",
           "#e98a5c,#c96f45,#141414,#141414,#141414", "#2a2a2e,#1b1b1e,#e9c46a,#e9c46a,#e9c46a", "#e8d9c4,#cbb89c,#1f3a5f,#141414,#1f3a5f"]
    exams = {"50933854470201": "Business and Law", "50934887743545": "Master Plumber, Gas Fitter", "45899863719993": "Journeyman Electrician",
             "45899903959097": "Master Electrician", "45937875681337": "Building Construction", "45938043420729": "HVAC and Refrigeration",
             "46283576344633": "Electrical Statewide", "46033170300985": "Earthwork, Drainage, Levees", "45872981540921": "Business and Law",
             "45872987013177": "Residential Construction", "46297897304121": "New Orleans ICC G16-N", "46283539480633": "Lathing, Plastering, Stucco"}
    catmap = {"45937875681337": "Building", "45938043420729": "Mechanical & Site", "46283576344633": "Electrical", "46033170300985": "Mechanical & Site",
              "45872987013177": "Building", "46297897304121": "Electrical", "46283539480633": "Building"}
    for i, v in enumerate(CFG["featured"]):
        p = BYV.get(v)
        if not p:
            continue
        cat = catmap.get(v) or cats[C[p["cls"]]["group"]]
        note = clean_sentences(p["raw_desc"], 26) or f"{p['twhat'].capitalize()} for the Louisiana {C[p['cls']]['short']} exam."
        out.append(f'<li data-v="{v}" data-price="{p["price"]:.2f}" data-cat="{e(cat)}" data-fmt="{e(p["tlabel"])}" data-exam="{e(exams.get(v, C[p["cls"]]["short"]))}" '
                   f'data-ship="{"Free USPS" if p["ship"] else "Email"}" data-img="{e((p["img"] or "") + ("&width=240" if p["img"] else ""))}" data-c="{pal[i % 12]}"><a href="{p["url"]}">{e(p["nice"])}</a> <span>{e(note)}</span> ({money(p["price"])})</li>')
    return "".join(out)


def home_page():
    path = "/"
    n = len(CLASS_LIST)
    licdata = json.dumps([[C[c]["name"], cls_url(c), gcol(c)[1], f"from {money(price_range(by_class[c])[0])}"] for c in CLASS_LIST])
    lead = ("A Louisiana contractor license comes from one board, the Louisiana State Licensing Board for Contractors (LSLBC) in Baton Rouge. "
            "Most qualifying parties pass the online Business and Law test (50 questions, 70 to pass) and a trade exam at PSI. Every book on the shelf above links to checkout.")
    tk = ["Commercial work of $50,000 or more needs a commercial license; electrical, mechanical and plumbing jobs need one over $10,000.",
          "Residential work over $50,000 needs a residential license; home improvement from $7,500 needs a registration.",
          "Business and Law is taken in the LSLBC portal: 50 questions, about 30 to 45 minutes, 70 to pass.",
          "PSI has scheduled every LSLBC trade exam since August 5, 2025.",
          "A NASCLA score counts for Building Construction, Residential Construction and Electrical.",
          f"We carry {len(products)} packages for {n} Louisiana licenses, and books ship free by USPS Media Mail."]
    steps = '<ol class="steps">' + "".join(f"<li><span><b>{a}</b>{b}</span></li>" for a, b in [
        ("Size your work", "The contract price, labor and materials included, decides the license type."),
        ("Apply and name a qualifying party", "The qualifier answers for Business and Law and for each classification."),
        ("Pass Business and Law", "Online in the contractor portal after the approval email: 50 questions, 70 to pass."),
        ("Pass the trade exam", "Book it with PSI once your company is approved to test.")]) + "</ol>"
    types_tbl = ('<div class="tbl"><table><thead><tr><th>License type</th><th>Needed for</th><th>Testing and paperwork</th></tr></thead><tbody>'
                 '<tr><td><b>Commercial</b></td><td>Commercial projects of $50,000 or more; electrical, mechanical or plumbing over $10,000; hazardous materials from $1</td><td>Business and Law plus a trade exam or credential</td></tr>'
                 '<tr><td><b>Residential</b></td><td>Homes and duplexes over $50,000; home improvement over $50,000</td><td>Business and Law plus a trade exam; $100,000 liability and workers\' compensation</td></tr>'
                 '<tr><td><b>Home Improvement</b></td><td>Work on existing homes from $7,500 to $50,000</td><td>Registration; liability and workers\' compensation</td></tr>'
                 '<tr><td><b>Mold Remediation</b></td><td>Projects of $7,500 or more</td><td>24 hours of approved training; $50,000 liability</td></tr></tbody></table></div>')
    groups = ""
    for g in GROUP_ORDER:
        cs = [c for c in CLASS_LIST if C[c]["group"] == g]
        if not cs:
            continue
        groups += f'<div class="lgroup"><h3 id="{g}-home"><i style="background:{GROUPS[g][1]}" aria-hidden="true"></i>{e(GROUPS[g][0])}</h3><ul>' + "".join(
            f'<li><a href="{cls_url(c)}">{thumb(c, 36)}<b>{e(C[c]["short"])}</b> <span>from {money(price_range(by_class[c])[0])}</span></a></li>' for c in cs[:7]) + (
            f'<li><a href="/licenses/#{g}">{len(cs) - 7} more <span>see all</span></a></li>' if len(cs) > 7 else "") + "</ul></div>"
    fmt = defaultdict(list)
    for p in products:
        fmt[(p["torder"], p["tlabel"], p["twhat"])].append(p["price"])
    fmt_rows = "".join(f'<tr><td>{e(l)}</td><td>{e(w)}</td><td class="num">{money(min(v))}</td><td>{len(v)}</td></tr>' for (o, l, w), v in sorted(fmt.items()) if len(v) > 2)
    exam_tbl = ('<div class="tbl"><table><thead><tr><th>Exam</th><th>Questions</th><th>Books</th><th>Pass</th></tr></thead><tbody>'
                '<tr><td><a href="/business-and-law/">Business and Law</a></td><td class="num">50</td><td>Online course test</td><td class="num">70</td></tr>'
                '<tr><td><a href="/building-construction/">Building Construction</a></td><td class="num">115</td><td>Open book</td><td class="num">70</td></tr>'
                '<tr><td><a href="/residential-construction/">Residential Construction</a></td><td class="num">80</td><td>Closed book, 4 hours</td><td class="num">70</td></tr>'
                '<tr><td><a href="/electrical-statewide/">Electrical Work (Statewide)</a></td><td class="num">80</td><td>Open book, 4 hours</td><td class="num">70</td></tr></tbody></table></div>')
    posts = "".join(post_li(p, "post-" + p["slug"][:40]) for p in POSTS[:5])
    faq = [("Who licenses contractors in Louisiana?", "The Louisiana State Licensing Board for Contractors (LSLBC) in Baton Rouge licenses commercial, residential, home improvement and mold remediation contractors statewide."),
           ("How many questions are on the Louisiana Business and Law exam?", "50 questions. It takes about 30 to 45 minutes in the LSLBC portal and you need a 70 to pass."),
           ("Who gives the Louisiana trade exams?", "PSI Services. All LSLBC trade exams moved to PSI on August 5, 2025."),
           ("Does Louisiana accept the NASCLA exam?", "Yes, for Building Construction, Residential Construction and Electrical."),
           ("When do I need a commercial license?", "For commercial projects of $50,000 or more, electrical, mechanical or plumbing work over $10,000, and hazardous materials work from $1."),
           ("Does Louisiana license journeyman electricians?", "Not statewide. Parishes and cities license journeyman and master electricians; New Orleans uses ICC exams."),
           ("How do books ship?", "Free by USPS Media Mail inside the US, usually 2 to 8 business days. Online courses arrive by email."),
           ("Can I buy several packages in one order?", "Yes. Add them to your shelf from any page and check out once at 1examprep.com.")]
    hero = f"""<section class="hero" id="hero" aria-label="Louisiana exam prep shelf">
<div class="htop">
<div class="counter"><b>{len(products)}</b> packages · <b>{n}</b> Louisiana licenses</div>
<div class="hbrand">{wordmark()}
<div class="search" role="search"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#6b675f" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>
<label for="q" class="vh">Search Louisiana exam books and licenses</label><input id="q" type="search" placeholder="Search books and licenses" autocomplete="off"><kbd>/</kbd><div class="results" id="results"></div></div></div>
<div class="hright">{shelf_ui()}</div>
</div>
<div class="copy">
<h1><span class="ln"><span>One Shelf for</span></span><span class="ln"><span>Every <button class="mini" id="mini" type="button" aria-label="Shuffle the shelf"><i id="miniI"></i></button> Louisiana License.</span></span></h1>
<div class="sub">Study guides, code books and online courses for the LSLBC Business and Law test and every PSI trade exam in Louisiana.</div>
<button class="btn" id="cta" type="button"><span id="ctaL">View the shelf</span> <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button>
<div class="chips" id="hchips"></div>
</div>
<div id="stage"></div>
<h2 class="vh" id="featured-books">Featured Louisiana exam books</h2>
<ol class="vh" id="books">{featured_books()}</ol>
<div class="hints">Drag to throw · Drag the shelf to spin · Click a book to open</div>
<a class="scrollcue" href="#content">How Louisiana licensing works</a>
<div class="switch" role="group" aria-label="Layout"><button id="swOrbit" class="on" type="button">Orbit</button><button id="swGrid" type="button">Grid</button></div>
</section>
<div class="panel" id="panel" aria-live="polite"><img id="pImg" class="pimg" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=" alt="Package photo" width="96" height="96"><div class="k" id="pK"></div><div class="ttl" id="pT"></div><div class="by" id="pB"></div>
<div class="meta"><div><small>Format</small><b id="pF"></b></div><div><small>Price</small><b id="pP"></b></div><div><small>Delivery</small><b id="pS"></b></div></div>
<div class="note" id="pN"></div><div class="btns"><a class="btn" id="pBuy" href="https://1examprep.com/cart">Buy now</a><button class="btn ghost" id="pAdd" type="button" data-add data-v="" data-t="" data-p="0" data-c="" data-u="/">Add to shelf</button><button class="btn ghost" id="pRead" type="button">Look inside</button></div>
<a class="more" id="pMore" href="/licenses/">Full package details</a></div>
<button class="fctl fclose" id="fClose" type="button" aria-label="Close book"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>
<div class="fctl fnav"><button id="fPrev" type="button" aria-label="Previous book"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg></button><button id="fNext" type="button" aria-label="Next book"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg></button></div>
<div class="tip" id="tip"></div>
"""
    main = f"""<main id="content" class="wrap homebody" style="padding-top:56px;padding-bottom:80px">
<section><p class="lead">{lead}</p>{takeaways(tk)}</section>
<section>{h2("How do I get a Louisiana contractor license?")}<p>The LSLBC process runs in four steps, and the board emails you at each one. The full walkthrough, with the financial statement and insurance rules, is in the <a href="/how-to-get-licensed/">Louisiana license guide</a>.</p>{steps}</section>
<section>{h2("Which license type do I need?")}<p>The LSLBC issues four license types. The dollar figure is the full contract price, labor and materials included, from the board's license types page.</p>{types_tbl}</section>
<section>{h2("Which Louisiana classification are you testing for?")}<p>Each license page has the exam facts, the license steps and every package with Buy now links. The <a href="/licenses/">license index</a> lists all {n}.</p><div class="lgroups">{groups}</div></section>
<section>{h2("Which Louisiana packages are on the shelf?")}<p>The twelve books in the shelf above, with photos, prices and Buy now links. Every license page has the full list.</p><ul class="grid">{"".join(pcard(BYV[v]) for v in CFG["featured"][:8] if v in BYV)}</ul></section>
<section>{h2("What are the Louisiana exams like?")}<p>Figures from the LSLBC candidate bulletins and the board's application page. PSI now publishes the bulletins, so check yours before test day; the <a href="/free-practice-test/">free practice test</a> is a quick way to see where you stand.</p>{exam_tbl}</section>
<section>{h2("Which study format should I choose?")}<p>Every format is sold per classification, so you only buy the references your exam lists. Prices are the lowest in each format across the {len(products)} Louisiana packages.</p><div class="tbl"><table><thead><tr><th>Format</th><th>What you get</th><th>From</th><th>Packages</th></tr></thead><tbody>{fmt_rows}</tbody></table></div></section>
<section>{h2("What should I read first?")}<p>Start with these guides from the blog; all {len(POSTS)} are on the <a href="/blog/">blog page</a>.</p><ul class="posts">{posts}</ul></section>
{faq_html(faq, "Louisiana contractor exam FAQ")}
{sources_html([("LSLBC license types", LSLBC_TYPES), ("LSLBC what happens after I apply", LSLBC_AFTER), ("the LSLBC PSI testing notice", LSLBC_PSI), ("the LSLBC classification list", LSLBC_CLASSES)])}
</main>"""
    desc = "Louisiana contractor exam prep: books, courses and practice tests for LSLBC Business and Law and every PSI trade exam. Free Media Mail on books."
    site = {"@context": "https://schema.org", "@type": "WebSite", "@id": SITE + "/#site", "name": BRAND, "url": SITE + "/", "publisher": {"@id": SITE + "/#org"},
            "potentialAction": {"@type": "SearchAction", "target": SITE + "/licenses/?q={search_term_string}", "query-input": "required name=search_term_string"}}
    org = dict(ORG, **{"@context": "https://schema.org"})
    feat = {"@context": "https://schema.org", "@type": "ItemList", "name": "Featured Louisiana exam books",
            "itemListElement": [{"@type": "ListItem", "position": i, "url": SITE + BYV[v]["url"], "name": BYV[v]["nice"]} for i, v in enumerate(CFG["featured"], 1) if v in BYV]}
    ld = [org, site, webpage_ld("Louisiana contractor exam prep", "/", desc), feat, faq_ld(faq), crumbs_ld([("Home", "/")], "/")]
    extra = f'<script type="application/json" id="licdata">{licdata}</script>\n'
    page = head("Pass Your Louisiana Contractor Exam | LSLBC and PSI Prep", desc, path, ld, extra) + body_open("home") + hero + main + footer()
    write(path, page, priority="1.0")


def guide_page():
    path = "/how-to-get-licensed/"
    steps = [("Pick the license type and classifications", "Match the license to your work: commercial at $50,000 or more, residential over $50,000, home improvement from $7,500, mold remediation from $7,500. Then add the classifications for your trade from the LSLBC list."),
             ("Form or register the business", "Business entities register with the Louisiana Secretary of State before they license; the application asks for the articles of incorporation, organization or partnership."),
             ("Name a qualifying party", "The qualifying party represents the business for Business and Law and for each classification. Each qualifier completes an online verification before the board can review them."),
             ("File the financial statement", "Commercial, residential and mold remediation applicants file a financial statement. La. R.S. 37:2156.1 now sets the net worth for residential, commercial and specialty licenses at $50,000, or $25,000 for home improvement, mold and labor only; an irrevocable letter of credit can cover a shortfall."),
             ("Send insurance if your license needs it", "Residential and home improvement applicants need $100,000 general liability and workers' compensation; mold remediation needs $50,000 general liability. Your insurance agent emails the certificates; commercial applicants send none."),
             ("Complete Business and Law", "After the Examination Approval Notice, the qualifier completes the online course and 50-question test in the LSLBC portal: about 30 to 45 minutes, 70 to pass."),
             ("Pass the trade exam at PSI", "Trade exams are scheduled and paid through PSI, which took over from the board on August 5, 2025. NASCLA scores count for Building Construction, Residential Construction and Electrical."),
             ("Receive the license", "The board emails you when the license or registration is issued. Print the certificate from the portal; the original is mailed.")]
    sl = '<ol class="steps">' + "".join(f"<li><span><b>{a}</b>{b}</span></li>" for a, b in steps) + "</ol>"
    lead = ("To get a Louisiana contractor license, apply to the LSLBC, name a qualifying party, file a financial statement and any insurance, complete the "
            "50-question Business and Law test online, and pass the trade exam for each classification at PSI. Local electrician, plumbing and New Orleans licenses add their own steps.")
    tk = ["One board, the LSLBC, licenses commercial, residential, home improvement and mold remediation contractors.",
          "Business and Law: 50 questions online, about 30 to 45 minutes, 70 to pass.",
          "Trade exams moved to PSI on August 5, 2025.",
          "Net worth under R.S. 37:2156.1: $50,000 for commercial, residential and specialty licenses; $25,000 for home improvement and mold.",
          "Residential and home improvement need $100,000 liability and workers' compensation.",
          "Electricians are licensed locally; plumbers and gas fitters by the State Plumbing Board."]
    secs = [
        ("Which Louisiana license type do I need?", f"<p>The Louisiana State Licensing Board for Contractors (LSLBC) issues four license types, and the full contract price decides which one you need. Commercial covers projects of $50,000 or more, electrical, mechanical or plumbing jobs over $10,000, and hazardous materials work from $1. Residential covers homes and duplexes over $50,000. Home improvement covers work on existing homes from $7,500, and mold remediation covers projects from $7,500.</p><p>Inside the commercial license, classifications name the work you may do. Building Construction (1) is the one most general contractors hold. Trade work such as <a href=\"/hvac-refrigeration/\">HVAC</a>, <a href=\"/roofing-sheet-metal-siding/\">roofing</a> and <a href=\"/earthwork-drainage-levees/\">earthwork and levees</a> has its own subclassification and exam. The <a href=\"/licenses/\">license index</a> lists every classification we cover.</p>"),
        ("What are the steps to get licensed?", f"<p>The order below follows the LSLBC application. The board processes the application while you test, and it emails a deficiency notice if anything is missing, so watch your inbox.</p>{sl}"),
        ("Who is the qualifying party?", "<p>The qualifying party is the person the business names to meet the licensing law. That person answers for Business and Law, meets the requirement of every classification, and must stay on the license as long as it is active. A qualifier can also qualify a subsidiary of the licensee. Each qualifier completes the online verification email before the board reviews them, and delays follow if that step is skipped.</p><p>Many owners qualify their own company. Larger firms often name an estimator or project manager who has passed the exams. Our <a href=\"/blog/louisiana-qualifying-party-explained/\">qualifying party guide</a> covers the details.</p>"),
        ("How does the Louisiana Business and Law test work?", "<p>Business and Law is a course with a 50-question test that each qualifying party completes once, online in the LSLBC Contractor Licensing Portal. The board's page says it takes about 30 to 45 minutes and needs a score of 70 to pass. The approval email opens the course after the qualifier is approved.</p><p>The topics follow the Louisiana edition of the NASCLA Contractor's Guide to Business, Law and Project Management: licensing law, contracts, liens, insurance, taxes, employment and project management. The <a href=\"/business-and-law/\">Business and Law page</a> lists the guide, tabs and practice questions.</p>"),
        ("How do Louisiana trade exams work at PSI?", "<p>Since August 5, 2025, PSI Services schedules and gives every LSLBC trade exam; scheduling opened on July 16, 2025. Once your company is approved to test, PSI emails the qualifier, and the candidate information bulletin for each exam lists the references and content.</p><p>The older LSLBC bulletins give a sense of size: Building Construction was open book with 115 questions; Residential Construction was closed book with 80 questions in 4 hours; Electrical Work (Statewide) was open book with 80 questions in 4 hours. All three needed a 70. Check the current PSI bulletin before you buy books, because the reference list is what you are allowed to bring.</p>"),
        ("Can I use a NASCLA exam in Louisiana?", "<p>Yes, for three classifications: Building Construction, Residential Construction and Electrical. The application asks whether you want credit for a NASCLA exam, and a yes sends you to the NASCLA Examination Database to send your transcript to the board. NASCLA replaces only the trade exam; Business and Law is still required. See the <a href=\"/nascla-commercial-general-building/\">NASCLA General Building</a> and <a href=\"/nascla-electrical/\">NASCLA Electrical</a> pages.</p>"),
        ("What about electricians, plumbers and New Orleans licenses?", "<p>Louisiana has no statewide journeyman or master electrician license. Parishes and cities license electricians, and the LSLBC Electrical classification licenses the contracting business. New Orleans issues Class A master and Class D journeyman licenses after ICC exams, and licenses stationary engineers the same way.</p><p>Plumbers and natural gas fitters are licensed by the Louisiana State Plumbing Board, the only agency that may license them. A plumbing contractor on commercial work over $10,000 also holds the LSLBC Plumbing classification, which uses the plumbing license as its credential. Start with <a href=\"/new-orleans-master-electrician/\">New Orleans Master Electrician</a> or <a href=\"/master-plumber-gas-fitter/\">Master Plumber and Gas Fitter</a>.</p>"),
    ]
    body = "".join(f"<section>{h2(t)}{b}</section>" for t, b in secs)
    faq = [("How long does a Louisiana contractor license take?", "Timing depends on how fast you test. The board issues the license as soon as every requirement is met, and an application that is not complete within one year is written off."),
           ("Do commercial applicants need insurance?", "Not to apply. The board requires liability and workers' compensation certificates from residential, home improvement and mold remediation applicants."),
           ("How much net worth do I need?", "La. R.S. 37:2156.1 now sets $50,000 for residential, commercial and specialty licenses and $25,000 for home improvement, mold remediation and labor only. A letter of credit can make up the difference."),
           ("Is Business and Law open book?", "It is a course with a test taken online in the LSLBC portal. Use the NASCLA Louisiana guide as your reference while you study."),
           ("Where do I schedule a trade exam?", "With PSI, on its Louisiana contractor page, once your company is approved to test."),
           ("Can I skip Residential if I passed Building Construction?", "Yes. The Residential bulletin says a qualifier who passed Building Construction does not need to pass the Residential exam."),
           ("Do I need a separate license in New Orleans?", "The LSLBC license is statewide. Electricians, mechanical contractors and stationary engineers also need New Orleans trade licenses to work in the city."),
           ("What does the home improvement registration need?", "A registration for work from $7,500, with $100,000 general liability and workers' compensation. There is no trade exam.")]
    main = (f'<main id="content"><section><p class="lead">{lead}</p>{takeaways(tk)}</section>{body}{faq_html(faq, "What else do people ask about licensing?")}'
            f'{sources_html([("LSLBC license types", LSLBC_TYPES), ("LSLBC what happens after I apply", LSLBC_AFTER), ("the LSLBC initial license checklist", LSLBC_CHECKLIST), ("La. R.S. 37:2156.1", RS_2156), ("the LSLBC PSI testing notice", LSLBC_PSI), ("New Orleans Class A license", NOLA_A)])}</main>')
    desc = "How to get a Louisiana contractor license: license types, qualifying party, net worth and insurance, Business and Law, PSI trade exams and NASCLA."
    howto = {"@context": "https://schema.org", "@type": "HowTo", "name": "How to get a Louisiana contractor license", "description": desc,
             "step": [{"@type": "HowToStep", "position": i, "name": a, "text": b} for i, (a, b) in enumerate(steps, 1)]}
    bc = [("Home", "/"), ("How to get licensed", None)]
    ld = [webpage_ld("How to get a Louisiana contractor license", path, desc, about={"@type": "Thing", "name": "Louisiana contractor licensing"}), howto, faq_ld(faq), crumbs_ld(bc, path)]
    page = (head(fit("How to Get a Louisiana Contractor License", ""), desc, path, ld) + body_open() + header(path) + crumbs(bc) +
            f'<div class="wrap"><div class="phead"><div><div class="kicker">The license guide</div><h1>How to get a Louisiana contractor license</h1>'
            f'<div class="meta-line">8 steps · <time datetime="{UPDATED}">Updated {UPDATED_TEXT}</time></div></div></div>'
            f'<div class="layout">{main}<aside class="side">{route_card()}<div class="card"><h3 class="ct">Popular licenses</h3><ul class="related">' +
            "".join(f'<li><a href="{cls_url(c)}">{thumb(c, 28)}{e(C[c]["short"])}</a></li>' for c in ["building-construction", "residential-construction", "electrical-statewide", "hvac-refrigeration", "mechanical-work", "business-and-law"]) +
            f'</ul></div>{help_card()}</aside></div></div>' + footer())
    write(path, page, priority="0.9")


FAQ_ALL = OrderedDict([
    ("What are the Louisiana licensing basics?", [
        ("Who licenses contractors in Louisiana?", "The Louisiana State Licensing Board for Contractors (LSLBC), at 600 North Street in Baton Rouge, licenses commercial, residential, home improvement and mold remediation contractors."),
        ("What are the four LSLBC license types?", "Commercial, residential, home improvement and mold remediation."),
        ("When do I need a commercial license?", "For commercial projects of $50,000 or more, for electrical, mechanical or plumbing work over $10,000, and for asbestos, hazardous waste, lead and underground tank work from $1."),
        ("When do I need a residential license?", "For homes and duplexes of up to three floors over $50,000, and for home improvement on an existing home over $50,000."),
        ("What is home improvement registration?", "A registration for work on existing homes from $7,500. It needs $100,000 general liability and workers' compensation, and no trade exam."),
        ("Who needs a mold remediation license?", "Contractors on remediation projects of $7,500 or more. The qualifier needs 24 hours of approved training."),
        ("What is a qualifying party?", "The person the business names to meet Business and Law and the requirements of each classification. The business must keep a qualifier while it holds the license."),
        ("How much net worth do I need?", "La. R.S. 37:2156.1 sets $50,000 for residential, commercial and specialty licenses and $25,000 for home improvement, mold remediation and labor only. A letter of credit can cover a shortfall.")]),
    ("How do the Louisiana exams work?", [
        ("How many questions are on Business and Law?", "50 questions, about 30 to 45 minutes, and a 70 to pass."),
        ("Where do I take Business and Law?", "Online in the LSLBC Contractor Licensing Portal, after the Examination Approval Notice."),
        ("Who gives the trade exams?", "PSI Services, since August 5, 2025. Scheduling and payment go through PSI."),
        ("Are Louisiana trade exams open book?", "Some are. The older LSLBC bulletins listed Building Construction and Electrical Work as open book and Residential Construction as closed book. Your PSI bulletin says which references are allowed."),
        ("How many questions are on Building Construction?", "The LSLBC bulletin revised in 2022 listed 115 multiple-choice questions, open book, 70 to pass."),
        ("How many questions are on Residential Construction?", "The 2022 bulletin listed 80 questions, closed book, 4 hours, 70 to pass."),
        ("Does Louisiana accept NASCLA?", "Yes, for Building Construction, Residential Construction and Electrical. Business and Law is still required."),
        ("Can I skip Residential if I passed Building Construction?", "Yes. A qualifier who passed Building Construction does not need the Residential exam for that classification.")]),
    ("How are electricians, plumbers and New Orleans licensed?", [
        ("Does Louisiana have a statewide electrician license?", "No. Parishes and cities license journeyman and master electricians. The LSLBC Electrical classification licenses the contracting business."),
        ("Who licenses electricians in New Orleans?", "The Department of Safety and Permits issues Class A master and Class D journeyman licenses after ICC exams."),
        ("Who licenses plumbers?", "The Louisiana State Plumbing Board licenses plumbers and natural gas fitters statewide."),
        ("Do plumbers need an LSLBC license?", "Plumbing contractors on commercial work over $10,000 hold the LSLBC Plumbing classification, which uses the plumbing license as its credential."),
        ("What are New Orleans stationary engineer licenses?", "City licenses for people who run boilers, refrigeration, air conditioning and engines, in first, second and third classes, tested by ICC."),
        ("Which NEC edition should electricians study?", "The edition your parish or city adopted. We sell 2026, 2023 and older editions and mark the older ones.")]),
    ("How do ordering and delivery work?", [
        ("How do books ship?", "Free by USPS Media Mail inside the US, usually 2 to 8 business days. Allow up to 15 business days for rental, Ultimate and 1 Package orders."),
        ("How do online courses arrive?", "By email, usually the same or next business day."),
        ("Can I return a package?", "All sales are final under the 1 Exam Prep refund policy."),
        ("Can I buy several packages in one order?", "Yes. Add them to your shelf from any page and check out once."),
        ("Who ships the orders?", "1 Exam Prep, from 1examprep.com. This site is a 1 Exam Prep website."),
        (f"How do I reach you?", f"Call {PHONE} or email {EMAIL}, or use the contact page.")]),
])


def faq_page():
    path = "/faq/"
    allq = [q for g in FAQ_ALL.values() for q in g]
    lead = (f"This page answers the {len(allq)} questions Louisiana contractors ask us most, from license types and Business and Law to PSI trade exams, electricians, "
            "plumbers, New Orleans licenses and shipping. Each answer is short and sourced from the LSLBC, the State Plumbing Board or the City of New Orleans.")
    tk = [f"{len(allq)} answers in 4 groups.", "Business and Law: 50 questions, 70 to pass.", "Trade exams at PSI since August 5, 2025.", "Books ship free by USPS Media Mail."]
    secs = "".join(f'<section>{h2(t)}' + "".join(f'<details class="qa"><summary>{e(q)}</summary><p>{a}</p></details>' for q, a in items) + "</section>" for t, items in FAQ_ALL.items())
    extra = (f'<section>{h2("Where can I read more?")}<p>The <a href="/how-to-get-licensed/">Louisiana license guide</a> walks through every step, the <a href="/licenses/">license index</a> '
             f'has a page for each of the {len(CLASS_LIST)} licenses, and the <a href="/blog/">blog</a> has {len(POSTS)} longer guides. For anything else, the <a href="/contact/">contact page</a> reaches a person.</p></section>')
    main = f'<main id="content"><section><p class="lead">{lead}</p>{takeaways(tk)}</section>{secs}{extra}{sources_html([("LSLBC license types", LSLBC_TYPES), ("LSLBC what happens after I apply", LSLBC_AFTER), ("La. R.S. 37:2156.1", RS_2156), ("New Orleans Class A license", NOLA_A)])}</main>'
    desc = "Louisiana contractor license FAQ: license types, Business and Law, PSI trade exams, NASCLA, electricians, plumbers, New Orleans and shipping."
    bc = [("Home", "/"), ("FAQ", None)]
    ld = [webpage_ld("Louisiana contractor exam FAQ", path, desc), faq_ld(allq), crumbs_ld(bc, path)]
    page = (head(fit("Louisiana Contractor License FAQ"), desc, path, ld) + body_open() + header(path) + crumbs(bc) +
            f'<div class="wrap"><div class="phead"><div><div class="kicker">FAQ</div><h1>Louisiana contractor license questions, answered</h1>'
            f'<div class="meta-line">{len(allq)} answers · <time datetime="{UPDATED}">Updated {UPDATED_TEXT}</time></div></div></div>'
            f'<div class="layout">{main}<aside class="side">{route_card()}{help_card()}</aside></div></div>' + footer())
    write(path, page, priority="0.8")


def simple_page(path, kicker, h1t, title, desc, lead, tk, sections, faq, srcs, typ="WebPage", extra_ld=None, side_extra=""):
    body = "".join(f"<section>{h2(t)}{b}</section>" for t, b in sections)
    main = f'<main id="content"><section><p class="lead">{lead}</p>{takeaways(tk)}</section>{body}{faq_html(faq, "What else do people ask?")}{sources_html(srcs)}</main>'
    bc = [("Home", "/"), (h1t if len(h1t) < 40 else kicker, None)]
    ld = [webpage_ld(h1t, path, desc, typ), faq_ld(faq), crumbs_ld(bc, path)] + (extra_ld or [])
    page = (head(title, desc, path, ld) + body_open() + header(path) + crumbs(bc) +
            f'<div class="wrap"><div class="phead"><div><div class="kicker">{e(kicker)}</div><h1>{e(h1t)}</h1><div class="meta-line"><time datetime="{UPDATED}">Updated {UPDATED_TEXT}</time></div></div></div>'
            f'<div class="layout">{main}<aside class="side">{side_extra}{route_card()}{help_card()}</aside></div></div>' + footer())
    write(path, page, priority="0.5")


def contact_page():
    form = (f'<div class="form-embed" data-form-id="{e(CFG["contactFormId"])}" data-form-name="Louisiana contact" data-height="620">'
            f'<p>The contact form loads here. If it does not, call <a href="tel:{PHONE_TEL}">{PHONE}</a> or email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></div>')
    secs = [("How can I reach a person?", f"<p>Call {PHONE} on weekdays or email {EMAIL} at any time. Tell us the license, the classification and the exam date, and we will match a package to your bulletin. The form below goes to the same team.</p>{form}"),
            ("What should I include in my message?", "<p>Three things make the answer faster: the license type (commercial, residential, home improvement or a local license), the classification name or code from the LSLBC list, and whether you have your Examination Approval Notice or PSI bulletin yet. If you already ordered, add the order number from your 1examprep.com receipt.</p><ul><li>License and classification</li><li>Exam date, if booked</li><li>Order number, if you ordered</li></ul>"),
            ("What happens after I order?", "<p>Book orders ship free by USPS Media Mail inside the US and usually arrive in 2 to 8 business days; rental, Ultimate and 1 Package orders can take up to 15 business days because they are put together by hand. Online courses, question banks and live virtual training arrive by email, usually the same or next business day. The receipt from 1examprep.com has your order number, which is the fastest way for us to find the order if you call.</p>"),
            ("How do I pick between two packages?", "<p>Send us the classification and how you like to study, and we will compare them for you. As a rule of thumb, buy the book package when your exam allows references and you have time to tab them; buy the highlighted and tabbed set when the exam is soon; add the online course when you want lessons and timed practice tests; and choose a rental when you only need the books until test day. Every license page has a table of formats with the lowest price in each, so you can compare before you write.</p>"),
            ("Can I talk to someone before I buy?", "<p>Yes, and many people do. A five-minute call often saves the wrong order, because Louisiana has more than 40 trade classifications and several exams share similar names: Insulation and Insulation for Cold Storage, Swimming Pools and Residential Swimming Pools, Foundations and Pile Driving and plain Pile Driving. Have your Examination Approval Notice or PSI bulletin in front of you when you call and we will read the reference list with you.</p>"),
            ("What if my question is about the board, not a book?", "<p>We answer what we can from the published rules and link the source, but some questions only the board can answer: the status of your file, a deficiency notice, or whether a specific job needs a license. For those, use the LSLBC portal or the board's contact details on its website. For PSI scheduling, use the PSI Louisiana contractor page once you are approved to test.</p>"),
            ("Can you help with the application itself?", "<p>Yes. The <a href=\"/licensing-business-setup/\">licensing and business setup</a> page has the LSLBC application service, LLC or corporation filing, and the all-in-one 1 Package for each classification. We cannot answer for the board, so questions about your file status go to the LSLBC through its portal.</p>")]
    faq = [("How fast do you answer email?", "Usually within one business day."),
           ("Can you tell me which books my exam allows?", "Yes. Send the exam name and we will check it against the current bulletin."),
           ("Do you schedule my PSI exam?", "No. PSI schedules trade exams once the LSLBC approves you to test."),
           ("Can I change an order?", "Call as soon as possible; orders ship quickly and all sales are final once shipped."),
           ("Are you the licensing board?", "No. This is a 1 Exam Prep website and is not affiliated with the LSLBC, PSI, ICC or NASCLA."),
           ("Where are you located?", "1 Exam Prep serves Louisiana candidates by phone, email and mail from 1examprep.com.")]
    simple_page("/contact/", "Contact", "Contact Pass Your Louisiana Contractor Exam", fit("Contact Us"),
                "Contact Pass Your Louisiana Contractor Exam: call (877) 775-9400 or email sales@1examprep.com for help choosing the right Louisiana exam package.",
                f"Reach us by phone at {PHONE} or by email at {EMAIL} for help choosing a Louisiana exam package, checking an order, or setting up a license application. Tell us the classification and exam date, and we match the package to your bulletin before you buy.",
                ["Phone: " + PHONE + ".", "Email: " + EMAIL + ".", "Replies usually within 1 business day.", "Not affiliated with the LSLBC or PSI."],
                secs, faq, [("the LSLBC home page", LSLBC), ("the PSI Louisiana contractor page", PSI_LA)], "ContactPage")


def about_page():
    secs = [("Who runs this site?", "<p>Pass Your Louisiana Contractor Exam is a 1 Exam Prep website. 1 Exam Prep sells exam prep books, tabs, online courses and practice tests for contractor and trade licenses across the US, and it fulfils every order placed here. The site exists to put the Louisiana rules and the matching study packages on one shelf.</p>"),
            ("How do we keep the facts right?", f"<p>Every fact on the site links to its source: the LSLBC, the Louisiana Revised Statutes, the State Plumbing Board law and the City of New Orleans. We re-check them when a rule changes and date each page. The last full check was {UPDATED_TEXT}. If you spot something out of date, the <a href=\"/contact/\">contact page</a> reaches the editor.</p>"),
            ("Are you connected to the licensing board?", "<p>No. We are not affiliated with the Louisiana State Licensing Board for Contractors, PSI, ICC, NASCLA or the City of New Orleans. We sell study material; the boards set the rules and the testing companies write the exams. Our practice questions are original and are not real exam questions.</p>"),
            ("Who is the site for?", "<p>The site is written for the person who will sit the exams: an owner qualifying a new company, an estimator or project manager named as qualifying party, an electrician moving from journeyman to master, or a plumber adding the business side. Each license page answers four questions in order: what the license covers, how you get it, what the exam looks like and which package fits. The blog then goes deeper on single topics such as Business and Law, NASCLA, insurance and net worth, and study plans.</p>"),
            ("How is the site built for search engines and AI assistants?", "<p>Every page carries structured data that says what it is: the license guide is a HowTo, license pages are collections of products, package pages are products with a price and a Buy now action, and blog posts name their author and date. A plain-text guide at <a href=\"/llms.txt\">llms.txt</a> maps the site from the license guide down to each package, and <a href=\"/agents.md\">agents.md</a> explains how an assistant can send someone straight to checkout. Breadcrumbs on every page show the path back up.</p>"),
            ("Why one shelf?", "<p>Most Louisiana contractors need more than one thing: Business and Law for the qualifier, a trade exam for each classification, and sometimes a local license in New Orleans. The shelf lets you collect every package from any page, keep it in your browser while you read, and check out once with a single cart at 1examprep.com. Nothing is charged until you finish checkout there.</p>"),
            ("How are prices and products kept current?", "<p>The catalog comes from the 1 Exam Prep store, so prices and packages here match checkout. When a product changes in the store, the site is rebuilt from the store data and the package pages update. Older code editions stay available for jurisdictions that still test on them, and each older package says so on its page.</p>"),
            ("What do we sell?", f"<p>{len(products)} Louisiana packages across {len(CLASS_LIST)} licenses: book packages, highlighted and tabbed sets, online courses, live virtual training, rentals, flash cards and question banks, plus licensing services. Prices start at {money(min(p['price'] for p in products))}.</p>")]
    faq = [("Is this an official site?", "No. It is a 1 Exam Prep website, not a government site."),
           ("Who writes the guides?", f"The 1 Exam Prep team; blog posts carry the author's name, {CFG['author']}."),
           ("Where do orders ship from?", "1 Exam Prep, through 1examprep.com."),
           ("Do you sell real exam questions?", "No. Practice questions are original and written to the published content outlines."),
           ("How often is the site updated?", "Whenever a rule changes, and product prices update when the store changes."),
           ("How do I report an error?", "Use the contact page or email us.")]
    org = dict(ORG, **{"@context": "https://schema.org"})
    simple_page("/about/", "About", "About Pass Your Louisiana Contractor Exam", fit("About Us"),
                "About Pass Your Louisiana Contractor Exam, a 1 Exam Prep website for Louisiana contractor exam books, courses and practice tests.",
                "Pass Your Louisiana Contractor Exam is a 1 Exam Prep website that puts the Louisiana licensing rules and the matching study books, courses and practice tests on one shelf. 1 Exam Prep fulfils every order, and the site is not affiliated with any licensing board.",
                ["A 1 Exam Prep website.", f"{len(products)} packages for {len(CLASS_LIST)} Louisiana licenses.", "Every fact links to its source.", "Not affiliated with the LSLBC, PSI, ICC or NASCLA."],
                secs, faq, [("the LSLBC home page", LSLBC), ("1 Exam Prep", "https://1examprep.com")], "AboutPage", [org])


def quiz_page():
    qd = json.load(open("data/quiz.json"))
    qs = qd["questions"]
    items = ""
    for i, q in enumerate(qs):
        opts = "".join(f'<label><input type="radio" name="q{i}" value="{j}"> <span>{e(o)}</span></label>' for j, o in enumerate(q["options"]))
        items += ("\n" if i == 7 else "") + f'<li class="q" data-a="{q["answer"]}"><h3 id="q{i + 1}">{i + 1}. {e(q["q"])}</h3><fieldset><legend class="vh">{e(q["topic"])}</legend>{opts}</fieldset><p class="why">{e(q["why"])}</p></li>'
    a1, a2 = items.split("\n", 1)
    quiz1 = f'<div class="quiz"><ol>{a1}</ol></div>'
    quiz2 = f'<div class="quiz"><ol start="8">{a2}</ol><button class="btn" id="grade" type="button">Check my answers</button><p class="score" id="score" role="status"></p></div>'
    lead = ("This free practice test has 14 original questions on the subjects the Louisiana Business and Law test shares with trade exams: payroll taxes, hiring paperwork, "
            "OSHA safety limits, markup and margin, accounting and liens. Answer them all, check your score, and read why each answer is right. Aim for at least 70 percent.")
    secs = [("Practice questions 1 to 7: payroll, hiring and safety", f"<p>Pick one answer for each question, then press Check my answers after question 14. Scoring happens in your browser; nothing is sent anywhere.</p>{quiz1}"),
            ("Practice questions 8 to 14: estimating, accounting and liens", f"<p>The second half covers the money questions: markup and margin, depreciation, ratios, concrete math, retainage and lien waivers.</p>{quiz2}"),
            ("What should I study next?", "<p>Louisiana Business and Law is a 50-question test with a 70 to pass, so 10 of these 14 is the line to beat. If you missed the payroll or OSHA questions, read those chapters of the NASCLA Louisiana guide first. Louisiana lien rules, license limits and insurance amounts come from Louisiana law, which the <a href=\"/how-to-get-licensed/\">license guide</a> covers.</p><ul><li><a href=\"/business-and-law/\">Business and Law packages</a></li><li><a href=\"/building-construction/\">Building Construction packages</a></li><li><a href=\"/blog/louisiana-business-and-law-exam-guide/\">How to pass Business and Law</a></li></ul>")]
    faq = [(q, a) for q, a in qd["faq"]][:6]
    faq = [(q, a.replace("open book", "taken with references").replace("Open book", "Taken with references")) for q, a in faq]
    quiz_ld = {"@context": "https://schema.org", "@type": "Quiz", "name": "Free Louisiana contractor practice test", "about": "Louisiana Business and Law and contractor exams",
               "educationalLevel": "Professional licensing", "hasPart": [{"@type": "Question", "name": q["q"], "eduQuestionType": "Multiple choice",
               "acceptedAnswer": {"@type": "Answer", "text": q["options"][q["answer"]]}} for q in qs]}
    simple_page("/free-practice-test/", "Free practice test", "Free Louisiana contractor practice test", fit("Free Louisiana Contractor Practice Test (14 Q)", ""),
                "Free 14-question Louisiana contractor practice test with answers: payroll taxes, I-9 rules, OSHA limits, markup and margin, liens. Scored in your browser.",
                lead, ["14 original questions with explanations.", "Scored instantly in your browser, no account.", "Business and Law needs a 70, so aim for 10 of 14.", "Not real exam questions."],
                secs, faq, [(t, u) for t, u in qd["cite"]] + [("the LSLBC page on Business and Law", LSLBC_AFTER)], extra_ld=[quiz_ld])


# ------------------------------------------------------------------ blog pages
def blog_pages():
    for p in POSTS:
        path = f"/blog/{p['slug']}/"
        body = blogkit.render(p["body"])
        faq = p["faq"]
        tk = p["takeaways"]
        linked = {u for t, u in p["links"]}
        auto = [q for q in POSTS if q is not p and set(q.get("classes", [])) & set(p.get("classes", [])) and f"/blog/{q['slug']}/" not in linked][:3]
        rel = "".join(f'<li><a href="{u}">{e(t)}</a></li>' for t, u in p["links"]) + "".join(f'<li><a href="/blog/{q["slug"]}/">{e(q["title"])}</a></li>' for q in auto)
        cls_box = ""
        if p.get("classes"):
            cards = "".join(pcard(x) for c in p["classes"] for x in [y for y in by_class.get(c, []) if not y["old"]][:3])
            cls_box = f'<section>{h2("Which packages fit this exam?", "packages")}<p>Popular packages for the licenses in this guide, with Buy now links. Every package is on its license page.</p><ul class="grid">{cards}</ul></section>' if cards else ""
        cl = [c for c in p.get("classes", []) if c in by_class]
        lic_links = ", ".join(f'<a href="{cls_url(c)}">{e(C[c]["name"])}</a>' for c in cl) or '<a href="/licenses/">the license index</a>'
        nxt = (f'<section>{h2("What should I do next?", "next-steps")}<p>Turn the guide into a plan in five steps, from reading to checkout:</p><ol>'
               f'<li>Open the license page for {lic_links} and read the exam facts and steps.</li>'
               f'<li>Find the current PSI or ICC bulletin for your exam and compare its reference list with the package you plan to buy.</li>'
               f'<li>Take the <a href="/free-practice-test/">free 14-question practice test</a> to see whether business, payroll or safety needs work.</li>'
               f'<li>Add the packages you need to your shelf from any page; the shelf builds one cart at 1examprep.com.</li>'
               f'<li>Book the exam date as soon as the approval email arrives, then plan study weeks back from it. Questions? Call {PHONE}.</li></ol></section>')
        main = (f'<main id="content"><article><section><p class="lead">{e(p["lead"])}</p>{takeaways(tk)}</section>{body}{nxt}{cls_box}'
                f'{faq_html(faq, "Frequently asked questions")}<section>{h2("Related pages", "related")}<ul class="related">{rel}<li><a href="/how-to-get-licensed/">How to get licensed</a></li><li><a href="/licenses/">All licenses</a></li></ul></section>'
                f'{sources_html(p["sources"])}</article></main>')
        bc = [("Home", "/"), ("Blog", "/blog/"), (p["title"][:50], None)]
        art = {"@context": "https://schema.org", "@type": "BlogPosting", "@id": SITE + path + "#post", "headline": p["title"], "url": SITE + path,
               "description": p["description"], "datePublished": p["date"], "dateModified": p.get("updated", p["date"]), "image": SITE + "/assets/og.png",
               "author": {"@type": "Person", "name": CFG["author"], "url": SITE + "/about/"}, "publisher": dict(PUBLISHER, logo={"@type": "ImageObject", "url": SITE + "/assets/icon-512.png"}),
               "mainEntityOfPage": SITE + path, "inLanguage": "en-US", "about": [{"@type": "Thing", "name": a} for a in p.get("about", [])]}
        ld = [art, faq_ld(faq), crumbs_ld(bc, path)]
        byline = f'<div class="byline"><i aria-hidden="true">MA</i><span>By {e(CFG["author"])} · Published <time datetime="{p["date"]}">{blogkit.nice_date(p["date"])}</time> · {p["minutes"]} min read</span></div>'
        page = (head(fit(p["seo_title"], ""), desc_fit(p["description"]), path, ld, ogtype="article", published=p["date"], modified=p.get("updated", p["date"])) +
                body_open() + header("/blog/") + crumbs(bc) +
                f'<div class="wrap"><div class="phead"><div><div class="kicker">{e(p["kicker"])}</div><h1>{e(p["title"])}</h1>{byline}</div>{fan(post_imgs(p))}</div>'
                f'<div class="layout">{main}<aside class="side">{route_card()}{help_card()}</aside></div></div>' + footer())
        write(path, page, priority="0.7")
    # index
    path = "/blog/"
    lis = "".join(f'<li><a href="/blog/{p["slug"]}/"><h3 id="{p["slug"][:50]}">{e(p["title"])}</h3><p>{e(p["description"])}</p></a></li>' for p in POSTS)
    half = (len(POSTS) + 1) // 2
    lead = (f"The blog has {len(POSTS)} long guides to Louisiana contractor licensing, written from the LSLBC rules, the PSI and ICC bulletins and Louisiana law. "
            "Start with the license guide and Business and Law, then read the one for your trade. Every guide links to its sources and to the packages for its exam.")
    lis1 = "".join(f'<li><a href="/blog/{p["slug"]}/"><h3 id="{p["slug"][:50]}">{e(p["title"])}</h3><p>{e(p["description"])}</p></a></li>' for p in POSTS[:half])
    lis2 = "".join(f'<li><a href="/blog/{p["slug"]}/"><h3 id="{p["slug"][:50]}">{e(p["title"])}</h3><p>{e(p["description"])}</p></a></li>' for p in POSTS[half:])
    faq = [("Who writes the blog?", f"{CFG['author']} and the 1 Exam Prep team. Each post lists its sources."),
           ("How often are posts updated?", "When a Louisiana rule changes. Each post shows its published date and the site shows the last check."),
           ("Where do I start?", "With How to get a Louisiana contractor license, then the Business and Law guide."),
           ("Are the exam figures official?", "They come from the LSLBC bulletins and pages linked in each post. PSI publishes the current bulletins."),
           ("Can I suggest a topic?", "Yes, through the contact page."),
           ("Do posts link to packages?", "Yes. Each post ends with packages for the exams it covers.")]
    mk = lambda ps: "".join(post_li(p, p["slug"][:50]) for p in ps)
    heads = [("Where should I start?", "The license process, Business and Law, NASCLA and the core exams."),
             ("Which guides cover electrical, mechanical and site trades?", "Electrical, HVAC, mechanical, site work, roofing, pools and New Orleans."),
             ("Which guides help with studying and buying?", "Qualifiers, money rules, bulletins, tabbed books, rentals and setting up the business."),
             ("Which guides cover building trades?", "Carpentry, flooring, plaster, insulation, foundations and steel."),
             ("Which guides cover heavy, utility and code work?", "Drilling, public works, power lines, controls, railroads, elevators and ICC exams.")]
    size = max(1, -(-len(POSTS) // len(heads)))
    secs = [(heads[i][0], f"<p>{heads[i][1]}</p><ul class=\"posts\">{mk(POSTS[i * size:(i + 1) * size])}</ul>") for i in range(len(heads)) if POSTS[i * size:(i + 1) * size]]
    body = "".join(f"<section>{h2(t)}{b}</section>" for t, b in secs)
    tk = [f"{len(POSTS)} guides, each over 1,200 words with sources.", "Written from LSLBC, PSI, ICC and Louisiana law.", "Each guide ends with packages for its exam.", f"Written by {CFG['author']}."]
    main = f'<main id="content"><section><p class="lead">{lead}</p>{takeaways(tk)}</section>{body}{faq_html(faq, "What do readers ask about the blog?")}{sources_html([("the LSLBC", LSLBC), ("the PSI Louisiana page", PSI_LA)])}</main>'
    desc = f"{len(POSTS)} guides to Louisiana contractor licensing: Business and Law, PSI trade exams, NASCLA, electricians, plumbers, New Orleans and study plans."
    bc = [("Home", "/"), ("Blog", None)]
    blog_ld = {"@context": "https://schema.org", "@type": "Blog", "@id": SITE + path + "#blog", "name": f"{BRAND} blog", "url": SITE + path, "publisher": PUBLISHER,
               "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": SITE + f"/blog/{p['slug']}/", "datePublished": p["date"], "author": {"@type": "Person", "name": CFG["author"]}} for p in POSTS]}
    ld = [webpage_ld("Louisiana contractor exam blog", path, desc, "CollectionPage"), blog_ld, faq_ld(faq), crumbs_ld(bc, path)]
    page = (head(fit("Louisiana Contractor License Blog and Guides", ""), desc, path, ld) + body_open() + header(path) + crumbs(bc) +
            f'<div class="wrap"><div class="phead"><div><div class="kicker">Blog</div><h1>Louisiana contractor exam guides</h1><div class="meta-line">{len(POSTS)} guides · <time datetime="{UPDATED}">Updated {UPDATED_TEXT}</time></div></div></div>'
            f'<div class="layout">{main}<aside class="side">{route_card()}{help_card()}</aside></div></div>' + footer())
    write(path, page, priority="0.8")


# ------------------------------------------------------------------ machine files
def machine_files():
    sm = "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{UPDATED}</lastmod><priority>{pr}</priority></url>\n" for p, pr in SITEMAP)
    open("sitemap.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm}</urlset>\n')
    open("robots.txt", "w").write("User-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in ["GPTBot", "ClaudeBot", "Claude-Web", "Google-Extended", "PerplexityBot", "Bingbot", "OAI-SearchBot", "Applebot-Extended"]) + f"Sitemap: {SITE}/sitemap.xml\n")
    lines = [f"# {BRAND}", "", f"> {BRAND} ({SITE}) is a 1 Exam Prep website selling study books, tabbed code books, online courses and practice tests for Louisiana contractor and trade license exams: the LSLBC Business and Law test, PSI trade exams, NASCLA, local electrician exams and New Orleans ICC exams. {len(products)} packages for {len(CLASS_LIST)} licenses. Orders are fulfilled by 1 Exam Prep at 1examprep.com.", "",
             "## How this site is organised (authority map)", "",
             "Pillar: the license guide. Cluster: one page per license or classification. Leaf: one page per package. Every leaf links up to its license page and the guide, and down to checkout.", "",
             f"- [How to get a Louisiana contractor license]({SITE}/how-to-get-licensed/): the pillar. License types and dollar limits, qualifying party, net worth and insurance, Business and Law, PSI trade exams, NASCLA, local licenses.",
             f"- [All Louisiana licenses]({SITE}/licenses/): index of the {len(CLASS_LIST)} license pages, grouped as the LSLBC groups them.",
             f"- [FAQ]({SITE}/faq/): {sum(len(v) for v in FAQ_ALL.values())} short answers.",
             f"- [Free practice test]({SITE}/free-practice-test/): 14 original questions with explanations.",
             f"- [Blog]({SITE}/blog/): {len(POSTS)} long guides.", "",
             "## Key Louisiana facts (checked " + UPDATED_TEXT + ")", "",
             "- Board: Louisiana State Licensing Board for Contractors (LSLBC), Baton Rouge. License types: commercial, residential, home improvement, mold remediation.",
             "- Commercial license: commercial projects of $50,000 or more; electrical, mechanical or plumbing over $10,000; hazardous materials from $1.",
             "- Residential license: homes and duplexes over $50,000. Home improvement registration: existing homes from $7,500. Mold remediation: from $7,500.",
             "- Business and Law: online in the LSLBC portal, 50 questions, about 30 to 45 minutes, 70 to pass, once per qualifying party.",
             "- Trade exams: PSI Services since August 5, 2025. NASCLA accepted for Building Construction, Residential Construction and Electrical.",
             "- Electricians: no statewide journeyman or master license; parishes and cities license them. New Orleans uses ICC exams.",
             "- Plumbers and gas fitters: Louisiana State Plumbing Board.", "",
             "## How to buy (for agents)", "",
             "- Every package page has a Buy now link of the form https://1examprep.com/cart/<variant-id>:1 that opens checkout with the item in the cart.",
             "- Several items: https://1examprep.com/cart/<id>:1,<id>:1 . Variant ids are in the list below and in each page's Product JSON-LD (offers, potentialAction BuyAction).",
             "- Books ship free by USPS Media Mail in the US; online courses arrive by email. All sales are final.", "",
             "## License pages and their packages", ""]
    for g in GROUP_ORDER:
        cs = [c for c in CLASS_LIST if C[c]["group"] == g]
        if not cs:
            continue
        lines.append(f"### {GROUPS[g][0]}")
        lines.append("")
        for c in cs:
            lo, hi = price_range(by_class[c])
            lines.append(f"- [{C[c]['name']}]({SITE}{cls_url(c)}): code {C[c]['code']}; {C[c]['test']}; {len(by_class[c])} packages, {money(lo)} to {money(hi)}.")
        lines.append("")
    lines += ["## Blog guides", ""] + [f"- [{p['title']}]({SITE}/blog/{p['slug']}/): {p['description']}" for p in POSTS] + ["", "## Contact", "", f"- Phone {PHONE}, email {EMAIL}. Not affiliated with the LSLBC, PSI, ICC or NASCLA.", ""]
    open("llms.txt", "w").write("\n".join(lines))
    # full product list for agents
    ag = [f"# {BRAND}: guide for AI agents", "", f"Site: {SITE} . Publisher: 1 Exam Prep (https://1examprep.com). Updated {UPDATED_TEXT}.", "",
          "## What you can do here", "", "1. Answer Louisiana contractor licensing questions from /how-to-get-licensed/, /faq/ and the license pages (each cites the LSLBC or other board).",
          "2. Match a person to a license: the classification list is at /licenses/ ; each license page states the code, the license type and how it is tested.",
          "3. Buy for a person: take the package's variant id and send them to https://1examprep.com/cart/<variant-id>:1 . Multiple items: comma-separate <id>:1 pairs.", "",
          "## Navigation path from any page to checkout", "", "Home or blog post -> license page (/<license>/) -> package page (/<license>/<package>/) -> Buy now (cart link). Breadcrumbs (BreadcrumbList JSON-LD) on every page give the path back up.", "",
          "## Packages (license | format | price | page | cart)", ""]
    for c in CLASS_LIST:
        ag.append(f"### {C[c]['name']} ({SITE}{cls_url(c)})")
        for p in by_class[c]:
            ag.append(f"- {p['nice']} | {p['tlabel']} | {money(p['price'])} | {SITE}{p['url']} | {p['cart']}")
        ag.append("")
    open("agents.md", "w").write("\n".join(ag))
    if CFG.get("writeCname"):
        open("CNAME", "w").write(SITE.split("//")[1] + "\n")
    elif os.path.exists("CNAME"):
        os.remove("CNAME")
    open(".nojekyll", "w").write("")


def page_404():
    page = (head("Page not found | Pass Your Louisiana Contractor Exam", "That page is not here. Find your Louisiana license, the license guide or the FAQ from this page instead.", "/404.html", [webpage_ld("Page not found", "/404.html", "Not found")]).replace('content="index, follow, max-image-preview:large"', 'content="noindex"') +
            body_open() + header() + '<div class="wrap" style="padding:80px 28px"><main id="content"><h1>That page is not on the shelf</h1><p class="lead">Try the <a href="/licenses/">license index</a>, the <a href="/how-to-get-licensed/">license guide</a> or the <a href="/faq/">FAQ</a>.</p></main></div>' + footer())
    open("404.html", "w").write(page)


# ------------------------------------------------------------------ clean and build
MANIFEST = ".build-manifest.json"
if os.path.exists(MANIFEST):
    for f in json.load(open(MANIFEST)):
        if os.path.exists(f):
            os.remove(f)
    for dp, dn, fn in list(os.walk(".", topdown=False)):
        if dp != "." and not dp.startswith(("./.git", "./tools", "./data", "./assets", "./brand", "./content", "./.github")) and not os.listdir(dp):
            os.rmdir(dp)
home_page()
licenses_page()
guide_page()
faq_page()
contact_page()
about_page()
quiz_page()
blog_pages()
for c in CLASS_LIST:
    class_page(c)
for p in products:
    product_page(p)
page_404()
machine_files()
json.dump(sorted(WRITTEN), open(MANIFEST, "w"), indent=0)
print(f"Wrote {len(WRITTEN)} pages")
