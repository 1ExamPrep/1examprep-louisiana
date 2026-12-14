# Pass Your Louisiana Contractor Exam

https://passyourlouisianacontractorexam.com, a 1 Exam Prep website. Static site on GitHub Pages, built from the Shopify collection "Louisiana Contractor License" (ID 415587533).

## Build

```bash
pip install beautifulsoup4 pillow
python3 build.py              # writes every page into the repo root
python3 tools/check_pages.py  # grades every page against "What every page and post needs to pass"
```

`build.py` deletes only the files it wrote last time (`.build-manifest.json`), then writes the pages, `sitemap.xml`, `robots.txt`, `llms.txt`, `agents.md`, `404.html`, `CNAME` and `.nojekyll`. There is no CI: commit the output. Other sessions may push here too, so fetch and rebase before pushing.

## Where things live

```
site-config.json         brand, domain, contact, featured books, form id, dashboard key
build.py                 every page, copy and JSON-LD
tools/lacopy.py          Louisiana facts, the 50 license pages, title rules -> license, package types
tools/blogkit.py         blog front matter + Markdown subset
tools/schemakit.py       Product offers: free Media Mail / email delivery, no-returns policy (shared with the other sites)
tools/check_pages.py     the page checker (word count leaves out nav, header, footer, aside and form, like the dashboard audit)
content/posts/*.md       25 blog posts (author Max Ace)
data/products-raw.json   Shopify products (pulled December 12, 2026)
data/quiz.json           free practice test questions
assets/site.css, site.js design, shelf (multi-item cart), 3D book orbit on the home page, filters, quiz, form
brand/DESIGN.md          the design system
```

## How a visitor or an AI agent gets to checkout

Home or blog post -> license page `/collections/<license>/` -> package page `/products/<package>/` -> Buy now `https://1examprep.com/cart/<variant-id>:1`.
The shelf on every page collects several packages into one cart link (`/cart/<id>:1,<id>:1`). Product JSON-LD carries a `BuyAction` with the cart link; `agents.md` lists every package with its cart link; `llms.txt` maps pillar -> licenses -> packages.

## Updating

- Products: re-pull the collection into `data/products-raw.json` (same fields as now), rebuild. New titles that match no rule fall into "Code Courses and Safety"; add a rule in `CLASS_RULES` in `tools/lacopy.py`.
- Facts: `tools/lacopy.py` header lists the sources and the date they were checked.
- Featured books in the home orbit: `featured` in `site-config.json` (12 variant IDs).
- Contact form: `contactFormId` in `site-config.json` (currently the shared 1 Exam Prep form).
- Dashboard tracker: put the `sk_` key in `siteKey` and rebuild.

## Launch checklist

1. GitHub: Settings > Pages > Deploy from a branch > `main`, `/ (root)`. Test at https://1examprep.github.io/1examprep-louisiana/ (all links are relative, so it works there). For the real domain, set `writeCname` to true in site-config.json, rebuild, push, and enter `passyourlouisianacontractorexam.com` under Pages > Custom domain.
2. DNS: four A records 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153; `www` CNAME `1examprep.github.io`. Then Enforce HTTPS.
3. Dashboard: connect the site with collection 415587533, add the siteKey.
4. Run Rankwork's Test page on a live license page, product page and blog post.
