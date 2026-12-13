"""Blog posts for the Louisiana site: content/posts/*.md with a small front matter block and a Markdown subset.

Front matter keys (one per line, "key: value"):
  title, seo_title, slug, date (YYYY-MM-DD), updated, kicker, description, lead,
  takeaways   a || b || c
  faq         Question? => Answer || Question? => Answer
  links       Title => /path/ || Title => /path/
  sources     Title => https://... || ...
  classes     license slugs whose packages are shown under the post, comma separated
  about       entity names for schema "about", comma separated
Body: "## Heading" starts a section, "### Sub" a sub-heading, "- " bullets, "1. " numbered items,
"| a | b |" table rows (first row is the header), **bold**, [text](url). Nothing else is interpreted.
"""
import html, os, re, datetime

e = lambda s: html.escape(str(s), quote=True)


def _pairs(v):
    out = []
    for part in [x.strip() for x in v.split("||") if x.strip()]:
        a, b = part.split("=>", 1)
        out.append((a.strip(), b.strip()))
    return out


def load_posts(folder):
    posts = []
    if not os.path.isdir(folder):
        return posts
    for f in sorted(os.listdir(folder)):
        if not f.endswith(".md"):
            continue
        raw = open(os.path.join(folder, f)).read()
        m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
        meta, body = {}, raw
        if m:
            body = m.group(2)
            for line in m.group(1).splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
        p = dict(meta)
        p["slug"] = meta.get("slug") or re.sub(r"^\d+-", "", f[:-3])
        p["seo_title"] = meta.get("seo_title") or meta["title"]
        p["kicker"] = meta.get("kicker", "Guide")
        p["takeaways"] = [x.strip() for x in meta.get("takeaways", "").split("||") if x.strip()]
        p["faq"] = _pairs(meta.get("faq", ""))
        p["links"] = _pairs(meta.get("links", ""))
        p["sources"] = _pairs(meta.get("sources", ""))
        p["classes"] = [x.strip() for x in meta.get("classes", "").split(",") if x.strip()]
        p["about"] = [x.strip() for x in meta.get("about", "").split(",") if x.strip()]
        p["body"] = body
        words = len(re.findall(r"\w+", body)) + len(re.findall(r"\w+", meta.get("faq", "")))
        p["words"] = words
        p["minutes"] = max(4, round(words / 230))
        posts.append(p)
    posts.sort(key=lambda p: int(p.get("order", "99")))
    return posts


def nice_date(d):
    return datetime.date.fromisoformat(d).strftime("%B %-d, %Y")


def _inline(t):
    t = e(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\[(.+?)\]\((.+?)\)", lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', t)
    return t


def _id(t):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", t.lower())).strip("-")[:60]


def render(body):
    out, sec, para, lst, ltype, table = [], [], [], [], None, []

    def flush_para():
        if para:
            sec.append("<p>" + _inline(" ".join(para)) + "</p>")
            para.clear()

    def flush_list():
        nonlocal ltype
        if lst:
            tag = "ol" if ltype == "ol" else "ul"
            sec.append(f"<{tag}>" + "".join(f"<li>{_inline(x)}</li>" for x in lst) + f"</{tag}>")
            lst.clear()
        ltype = None

    def flush_table():
        if table:
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table if not re.match(r"^\|[\s:|-]+\|$", r.strip())]
            th = "".join(f"<th>{_inline(c)}</th>" for c in rows[0])
            tb = "".join("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
            sec.append(f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></div>')
            table.clear()

    def flush_all():
        flush_para(); flush_list(); flush_table()

    def close_sec():
        flush_all()
        if sec:
            out.append("<section>" + "".join(sec) + "</section>")
            sec.clear()

    for line in body.splitlines():
        s = line.rstrip()
        if s.startswith("## "):
            close_sec()
            t = s[3:].strip()
            sec.append(f'<h2 id="{_id(t)}">{_inline(t)}</h2>')
        elif s.startswith("### "):
            flush_all()
            t = s[4:].strip()
            sec.append(f'<h3 id="{_id(t)}">{_inline(t)}</h3>')
        elif s.startswith("|"):
            flush_para(); flush_list()
            table.append(s)
        elif re.match(r"^- ", s):
            flush_para(); flush_table()
            if ltype not in (None, "ul"):
                flush_list()
            ltype = "ul"
            lst.append(s[2:])
        elif re.match(r"^\d+\. ", s):
            flush_para(); flush_table()
            if ltype not in (None, "ol"):
                flush_list()
            ltype = "ol"
            lst.append(re.sub(r"^\d+\. ", "", s))
        elif not s.strip():
            flush_all()
        else:
            flush_list(); flush_table()
            para.append(s.strip())
    close_sec()
    return "".join(out)
