#!/usr/bin/env python3
"""Generate static node pages for x.interaktivierung.net.

Reads data.json (DE) and data-en.json (EN) and writes:
  k/<id>.html        -> served at /k/<id>        (DE node page)
  k/index.html       -> served at /k            (DE overview of all nodes)
  en/k/<id>.html     -> served at /en/k/<id>    (EN node page)
  en/k/index.html    -> served at /en/k         (EN overview of all nodes)
  sitemap.xml        -> all pages incl. node pages

Usage (from the repository root):
  python3 scripts/build-nodes.py
  python3 scripts/build-nodes.py --lastmod 2026-12-25
  python3 scripts/build-nodes.py --news-only

Python standard library only. Pages of ids that no longer exist are removed.
--news-only aktualisiert nur die Nachrichtenboxen der Startseiten.
"""
import argparse
import datetime
import functools
import html
import json
import os
import re
import sys
import unicodedata
import urllib.parse
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://x.interaktivierung.net"

LANGS = {
    "de": {
        "data": "data.json", "dir": "k", "prefix": "/k", "home": "/", "other_home": "/en",
        "locale": "de", "other_locale": "en", "switch_label": "EN", "switch_href_other": True,
        "site_title": "Proxenos X · Wissensgraph",
        "overview_title": "Alle Knoten",
        "overview_desc": "Übersicht aller Knoten des Wissensgraphs Proxenos X, gruppiert nach Tags.",
        "overview_intro": "Alle Knoten des Wissensgraphs als statische Seiten, gruppiert nach Tags. Ein Knoten kann unter mehreren Tags erscheinen.",
        "source": "Quelle ↗", "xpost": "X-Post ↗", "node_link": "Zum Knoten →",
        "connections": "Verbindungen", "no_connections": "Keine verwandten Knoten gefunden.",
        "back": "← Zur Übersicht", "all_nodes": "Alle Knoten", "tags_label": "Tags",
        "stack": "/stack", "stack_label": "Stack",
        "footer": '<strong>Proxenos X</strong> · Ein redaktioneller Wissensgraph von <a href="https://www.interaktivierung.net/" target="_blank" rel="noreferrer">interaktivierung.net</a>',
        "legal": [("https://academy.interaktivierung.net/", "Academy"), ("https://www.b2badgen.com/smarttech/", "Proxenos Media"),
                  ("https://atlas.b2badgen.com/impressum/", "Impressum"), ("https://atlas.b2badgen.com/datenschutz/", "Datenschutz")],
        "person_tags": {"Person"}, "org_tags": {"Portal", "Medien", "Unternehmen", "Versorger"},
        "home_anchor": "/",
    },
    "en": {
        "data": "data-en.json", "dir": os.path.join("en", "k"), "prefix": "/en/k", "home": "/en", "other_home": "/",
        "locale": "en", "other_locale": "de", "switch_label": "DE",
        "site_title": "Proxenos X · Knowledge Graph",
        "overview_title": "All Nodes",
        "overview_desc": "Overview of all nodes of the Proxenos X knowledge graph, grouped by tag.",
        "overview_intro": "All nodes of the knowledge graph as static pages, grouped by tag. A node may appear under several tags.",
        "source": "Source ↗", "xpost": "X Post ↗", "node_link": "View node →",
        "connections": "Connections", "no_connections": "No related nodes found.",
        "back": "← Back to overview", "all_nodes": "All nodes", "tags_label": "Tags",
        "stack": "/en/stack", "stack_label": "Stack",
        "footer": '<strong>Proxenos X</strong> · An editorial knowledge graph by <a href="https://www.interaktivierung.net/" target="_blank" rel="noreferrer">interaktivierung.net</a>',
        "legal": [("https://academy.interaktivierung.net/", "Academy"), ("https://www.b2badgen.com/smarttech/", "Proxenos Media"),
                  ("https://atlas.b2badgen.com/impressum/", "Imprint"), ("https://atlas.b2badgen.com/datenschutz/", "Privacy")],
        "person_tags": {"Person"}, "org_tags": {"Portal", "Media", "Company", "Utilities"},
        "home_anchor": "/en",
    },
}

CSS = """*{box-sizing:border-box}
body{margin:0;color:#163243;background:#F5F3F0;font:1rem/1.6 Inter,system-ui,-apple-system,Arial,sans-serif}
.banner{width:100%;height:80px;background:#163243 url('/banner.jpg') center bottom/cover no-repeat;border-bottom:1px solid #D7B35F}
@media(max-width:600px){.banner{height:56px}}
.masthead{background:#fff;border-bottom:1px solid #d7dcdb;border-top:4px solid #D7B35F;padding:.7rem max(5%,calc((100% - 1040px)/2))}
.brand{display:inline-flex;align-items:center;gap:.8rem;color:#163243;text-decoration:none;font-weight:700;line-height:1.25}
.brand img{display:block;width:8rem;height:auto}
.header-actions{margin-left:auto;display:flex;align-items:center;gap:1rem}
.lang-switch{font-weight:600;color:#254a5d;text-decoration:none;padding:.4rem .7rem;border:1px solid #d7dcdb;border-radius:.4rem;font-size:.9rem}
.lang-switch:hover{background:#f8f9fa}
main{max-width:1040px;margin:2rem auto;padding:0 5%}
a{color:#254a5d;text-decoration:underline;text-underline-offset:.2em}
a:hover{color:#163243}
.crumb{font-size:.9rem;color:#435b68;margin:0 0 1rem}
article.node-page{background:#fff;border:1px solid #d7dcdb;border-radius:.5rem;padding:1.4rem 1.6rem}
article.node-page h1{font-size:1.8rem;margin:0 0 .6rem;letter-spacing:-.02em}
.lead{font-size:1.05rem;margin:.6rem 0 1rem}
.links{display:flex;gap:1.2rem;flex-wrap:wrap;margin:.6rem 0}
.links a.primary{font-weight:600}
.tag{display:inline-block;background:#eef4f6;color:#254a5d;padding:.05rem .45rem;border-radius:4px;font-size:.75rem;margin:.1rem .3rem .1rem 0;text-decoration:none}
a.tag:hover{background:#dfe9ed}
h2{font-size:1.25rem;margin:2rem 0 .8rem;border-bottom:2px solid #D7B35F;padding-bottom:.3rem}
.group-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:.75rem}
.node{background:#fff;border:1px solid #d7dcdb;border-radius:.5rem;padding:.9rem 1rem}
.node h3{margin:0 0 .3rem;font-size:1rem}
.node p{margin:.4rem 0 0;font-size:.9rem;color:#435b68}
.tag-nav{display:flex;flex-wrap:wrap;gap:.3rem;margin:1rem 0 0}
.tag-nav a{font-size:.85rem}
footer{border-top:1px solid #d7dcdb;padding:1.5rem 5%;text-align:center;color:#435b68;font-size:.9rem;background:#fff;margin-top:2rem}
footer nav.legal-links{margin-top:.5rem;display:flex;gap:1rem;justify-content:center;flex-wrap:wrap}"""

e = html.escape


def tag_anchor(tag):
    s = tag.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("Ä", "Ae").replace("Ö", "Oe").replace("Ü", "Ue").replace("ß", "ss")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii").lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return "tag-" + (s or "x")


def meta_desc(text, limit=160):
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    cut = text[:limit - 1]
    if " " in cut:
        cut = cut[:cut.rfind(" ")]
    return cut.rstrip(",;:.") + "…"


def load(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        data = json.load(f)
    ids = [n["id"] for n in data]
    dup = [i for i, c in Counter(ids).items() if c > 1]
    if dup:
        sys.exit(f"{path}: duplicate ids {dup}")
    for n in data:
        if not re.fullmatch(r"[A-Za-z0-9._-]+", n["id"]):
            sys.exit(f"{path}: unsafe id {n['id']!r}")
    return data


def source_of(n):
    return n.get("url") or n.get("x") or ""


def related(node, nodes, freq, limit=8):
    tags = set(node.get("tags") or [])
    scored = []
    for other in nodes:
        if other["id"] == node["id"]:
            continue
        shared = tags & set(other.get("tags") or [])
        if not shared:
            continue
        score = sum(1.0 / freq[t] for t in shared)
        scored.append((-score, -len(shared), other["title"].lower(), other))
    scored.sort(key=lambda x: (x[0], x[1], x[2]))
    # Explicit, editorially verified relationships take precedence over tag similarity.
    by_id = {n["id"]: n for n in nodes}
    selected = []
    for nid in node.get("related", []):
        if nid in by_id and nid != node["id"] and by_id[nid] not in selected:
            selected.append(by_id[nid])
    for item in scored:
        if item[3] not in selected:
            selected.append(item[3])
    return selected[:max(limit, len(node.get("related", [])))]


def entity_type(node, cfg):
    tags = set(node.get("tags") or [])
    if tags & cfg["person_tags"]:
        return "Person"
    if tags & cfg["org_tags"]:
        return "Organization"
    return "DefinedTerm"


def advisor_registration(lang, content):
    """Fußzeilen-Hinweis „Berater werden“ mit Kampagnen-UTM (Schema wie b2badgen.com/smarttech: utm_content = Seitentyp)."""
    href = ("https://www.proxenos.com/berater?utm_source=x-interaktivierung&amp;utm_medium=website"
            "&amp;utm_campaign=berater-rekrutierung-twi-2026&amp;utm_content=" + content)
    if lang == "de":
        text = (f'Möchten Sie <a href="https://www.b2badgen.com/smarttech/funktionen/freie-handelsvertreter">Berater</a> werden? '
                f'Registrieren Sie sich kostenfrei bei <a href="{href}">Proxenos</a>')
        label = "Berater werden"
    else:
        text = (f'Want to become an <a href="https://www.b2badgen.com/smarttech/en/functions/freie-handelsvertreter">advisor</a>? '
                f'Register for free with <a href="{href}">Proxenos</a>')
        label = "Become an advisor"
    return (f'<p class="advisor-registration" id="advisor-registration" aria-label="{label}" '
            f'style="flex-basis:100%;margin:.75rem 0 0">{text}</p>')


def page_shell(lang, cfg, title, description, canonical, alt_de, alt_en, body, jsonld, switch_href):
    ld = json.dumps(jsonld, ensure_ascii=False, indent=1).replace("</", "<\\/")
    legal = "".join(f'\n    <a href="{e(u)}">{e(t)}</a>' for u, t in cfg["legal"])
    home_label = "Proxenos X Startseite" if lang == "de" else "Proxenos X Home"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(canonical)}">
<link rel="alternate" hreflang="de" href="{e(alt_de)}">
<link rel="alternate" hreflang="en" href="{e(alt_en)}">
<link rel="alternate" hreflang="x-default" href="{e(alt_de)}">
<link rel="icon" href="/favicon.ico" type="image/x-icon">
<style>
@font-face{{font-family:Inter;font-style:normal;font-weight:400;font-display:swap;src:url('/assets/fonts/inter-latin-400-normal.woff2') format('woff2')}}
@font-face{{font-family:Inter;font-style:normal;font-weight:600;font-display:swap;src:url('/assets/fonts/inter-latin-600-normal.woff2') format('woff2')}}
@font-face{{font-family:Inter;font-style:normal;font-weight:700;font-display:swap;src:url('/assets/fonts/inter-latin-700-normal.woff2') format('woff2')}}
</style>
<style>
{CSS}
</style>
<script type="application/ld+json">
{ld}
</script>
<script>
window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};
</script>
<script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
<div class="banner"></div>
<header class="masthead">
  <div style="display:flex;align-items:center;gap:1rem">
    <a class="brand" href="https://www.b2badgen.com/smarttech/" aria-label="Proxenos Media">
      <img src="https://frauen.interaktivierung.net/proxenos-logo.png" alt="Proxenos">
    </a>
    <a href="{cfg['home']}" style="color:#163243;text-decoration:none;font-weight:700;border-left:1px solid #d7dcdb;padding-left:.8rem;font-size:.95rem" aria-label="{home_label}">X</a>
    <div class="header-actions">
      <a class="lang-switch" href="{e(switch_href)}" hreflang="{cfg['other_locale']}">{cfg['switch_label']}</a>
      <a href="{cfg['prefix']}" style="font-weight:600;color:#254a5d;text-decoration:none;font-size:.9rem">{e(cfg['all_nodes'])}</a>
    </div>
  </div>
</header>
<main>
{body}
</main>
<footer>
  <p>{cfg['footer']} · <a href="{cfg['prefix']}">{e(cfg['all_nodes'])}</a> · <a href="{cfg['stack']}">{cfg['stack_label']}</a></p>
  <nav class="legal-links">{legal}
  </nav>
  {advisor_registration(lang, 'archiv' if canonical.rstrip('/').endswith('/archiv') else ('knotenverzeichnis' if canonical.rstrip('/').endswith('/k') else 'knoten'))}
</footer>
</body>
</html>
"""


def chips(node, cfg):
    return "".join(
        f'<a class="tag" href="{cfg["prefix"]}#{tag_anchor(t)}">{e(t)}</a>' for t in (node.get("tags") or [])
    )


def connection_label(node, target, lang):
    """Label curated connections and tag-based suggestions on opted-in nodes."""
    labels = node.get("relationship_labels")
    if not isinstance(labels, dict):
        return ""
    text = labels.get(target["id"])
    if not text:
        explicit = target["id"] in (node.get("related") or [])
        text = ("Redaktionell verknüpft" if explicit else "Thematisch ähnlich · Vorschlag") if lang == "de" else ("Editorial connection" if explicit else "Related topic · suggestion")
    return f'<p class="connection-label">{e(text)}</p>'


def node_page(lang, cfg, node, nodes, freq, has_other):
    nid = node["id"]
    url = f"{BASE}{cfg['prefix']}/{nid}"
    de_url = f"{BASE}/k/{nid}" if lang == "de" else f"{BASE}/k/{nid}"
    en_url = f"{BASE}/en/k/{nid}"
    other_prefix = "/en/k" if lang == "de" else "/k"
    switch = f"{other_prefix}/{nid}" if has_other else ("/en" if lang == "de" else "/")
    src = source_of(node)
    desc = node.get("desc") or ""
    title = node["title"]

    src_links = []
    if node.get("url"):
        src_links.append(f'<a href="{e(node["url"])}" target="_blank" rel="noopener">{cfg["source"]}</a>')
    if node.get("x"):
        src_links.append(f'<a href="{e(node["x"])}" target="_blank" rel="noopener">{cfg["xpost"]}</a>')
    review_url = clean_link(node.get("source_review_url"))
    if review_url and review_url != node.get("url"):
        review_label = "Prüfquelle" if lang == "de" else "Review source"
        src_links.append(f'<a href="{e(review_url)}" target="_blank" rel="noopener">{review_label}</a>')
    checked = node.get("source_checked_at")
    if checked:
        checked_date = datetime.date.fromisoformat(checked)
        stamp = checked_date.strftime("%d.%m.%Y") if lang == "de" else checked_date.strftime("%b %d, %Y")
        status_text = ("Quelle geprüft am " if lang == "de" else "Source checked on ") + stamp
    elif src:
        status_text = "Prüfdatum der Quelle nicht dokumentiert" if lang == "de" else "Source review date not recorded"
    else:
        status_text = "Keine Quelle hinterlegt" if lang == "de" else "No source recorded"

    if checked and node.get("source_review_scope"):
        status_text += " · " + node["source_review_scope"]

    rel = related(node, nodes, freq)
    if rel:
        cards = "\n".join(
            f'<div class="node"><h3><a href="{cfg["prefix"]}/{e(r["id"])}">{e(r["title"])}</a></h3>'
            f'{connection_label(node, r, lang)}<div>{chips(r, cfg)}</div><p>{e(meta_desc(r.get("desc") or "", 180))}</p></div>'
            for r in rel
        )
        rel_html = f'<div class="group-grid">\n{cards}\n</div>'
    else:
        rel_html = f'<p>{e(cfg["no_connections"])}</p>'

    node_papers = node_paper_box(lang, node)
    if node_papers:
        node_papers = "\n" + node_papers
    overview_label = "Übersicht" if lang == "de" else "Overview"
    body = f"""<p class="crumb"><a href="{cfg['home']}">{overview_label}</a> › <a href="{cfg['prefix']}">{e(cfg['all_nodes'])}</a> › {e(title)}</p>
<article class="node-page">
<h1>{e(title)}</h1>
<div>{chips(node, cfg)}</div>
<p class="lead">{e(desc)}</p>
<p class="links">{' '.join(src_links)}</p>
<p class="source-status">{e(status_text)}</p>
</article>{node_papers}
<section>
<h2>{e(cfg['connections'])}</h2>
{rel_html}
</section>
<p style="margin-top:2rem"><a href="{cfg['home']}">{e(cfg['back'])}</a></p>"""

    etype = entity_type(node, cfg)
    entity = {"@type": etype, "@id": url + "#entity", "name": title, "description": desc, "url": url}
    # A citation can be an article about the entity; it is not automatically
    # an equivalent identity URL. Add sameAs only when explicitly verified.
    if node.get("same_as"):
        entity["sameAs"] = node["same_as"]
    if etype == "DefinedTerm":
        entity["inDefinedTermSet"] = BASE + cfg["prefix"]
    webpage = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "@id": url,
        "url": url,
        "name": title,
        "description": desc,
        "inLanguage": lang,
        "isPartOf": {"@type": "WebSite", "@id": BASE + "/#website", "name": "Proxenos X", "url": BASE + "/"},
        "mainEntity": entity,
        "keywords": ", ".join(node.get("tags") or []),
    }
    if src:
        webpage["citation"] = src
    if rel:
        webpage["relatedLink"] = [f"{BASE}{cfg['prefix']}/{r['id']}" for r in rel]
    return page_shell(lang, cfg, f"{title} · Proxenos X", meta_desc(desc or title), url, de_url, en_url, body, webpage, switch)


def overview_page(lang, cfg, nodes):
    url = BASE + cfg["prefix"]
    freq = Counter(t for n in nodes for t in (n.get("tags") or []))
    tags = sorted(freq, key=lambda t: t.lower())
    nav = "".join(f'<a class="tag" href="#{tag_anchor(t)}">{e(t)} ({freq[t]})</a>' for t in tags)
    sections = []
    for t in tags:
        items = sorted([n for n in nodes if t in (n.get("tags") or [])], key=lambda n: n["title"].lower())
        lis = "\n".join(
            f'<li><a href="{cfg["prefix"]}/{e(n["id"])}">{e(n["title"])}</a>'
            + (f' – {e(meta_desc(n.get("desc") or "", 140))}' if n.get("desc") else "")
            + "</li>"
            for n in items
        )
        sections.append(f'<section id="{tag_anchor(t)}">\n<h2>{e(t)} ({len(items)})</h2>\n<ul>\n{lis}\n</ul>\n</section>')
    untagged = [n for n in nodes if not n.get("tags")]
    if untagged:
        lis = "\n".join(f'<li><a href="{cfg["prefix"]}/{e(n["id"])}">{e(n["title"])}</a></li>' for n in untagged)
        sections.append(f'<section id="tag-ohne-tags">\n<h2>{"Ohne Tags" if lang == "de" else "Untagged"}</h2>\n<ul>\n{lis}\n</ul>\n</section>')
    count_label = f"{len(nodes)} Knoten" if lang == "de" else f"{len(nodes)} nodes"
    overview_label = "Übersicht" if lang == "de" else "Overview"
    body = f"""<p class="crumb"><a href="{cfg['home']}">{overview_label}</a> › {e(cfg['overview_title'])}</p>
<h1>{e(cfg['overview_title'])} <small style="font-size:1rem;color:#435b68">({count_label})</small></h1>
<p>{e(cfg['overview_intro'])}</p>{all_paper_box(lang)}
<nav class="tag-nav" aria-label="Tags">{nav}</nav>
""" + "\n".join(sections) + f"""
<p style="margin-top:2rem"><a href="{cfg['home']}">{e(cfg['back'])}</a></p>"""
    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "@id": url,
        "url": url,
        "name": cfg["overview_title"] + " · Proxenos X",
        "description": cfg["overview_desc"],
        "inLanguage": lang,
        "isPartOf": {"@type": "WebSite", "@id": BASE + "/#website", "name": "Proxenos X", "url": BASE + "/"},
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(nodes),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": f"{url}/{n['id']}", "name": n["title"]}
                for i, n in enumerate(nodes)
            ],
        },
    }
    switch = "/en/k" if lang == "de" else "/k"
    return page_shell(lang, cfg, cfg["overview_title"] + " · Proxenos X", cfg["overview_desc"], url,
                      BASE + "/k", BASE + "/en/k", body, ld, switch)


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    if os.path.exists(full):
        with open(full, encoding="utf-8") as f:
            if f.read() == content:
                return False
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    return True


def clean_dir(rel_dir, keep):
    full = os.path.join(ROOT, rel_dir)
    removed = []
    if not os.path.isdir(full):
        return removed
    for name in os.listdir(full):
        if name.endswith(".html") and name not in keep:
            os.remove(os.path.join(full, name))
            removed.append(name)
    return removed


def sitemap(de, en, lastmod):
    de_ids = {n["id"] for n in de}
    en_ids = {n["id"] for n in en}

    def entry(loc, de_alt, en_alt, freq, prio):
        return (
            "  <url>\n"
            f"    <loc>{e(loc)}</loc>\n"
            f"    <xhtml:link rel=\"alternate\" hreflang=\"de\" href=\"{e(de_alt)}\"/>\n"
            f"    <xhtml:link rel=\"alternate\" hreflang=\"en\" href=\"{e(en_alt)}\"/>\n"
            f"    <lastmod>{lastmod}</lastmod>\n"
            f"    <changefreq>{freq}</changefreq>\n"
            f"    <priority>{prio}</priority>\n"
            "  </url>\n"
        )

    out = ['<?xml version="1.0" encoding="UTF-8"?>\n',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n']
    out.append(entry(BASE + "/", BASE + "/", BASE + "/en", "daily", "1.0"))
    out.append(entry(BASE + "/en", BASE + "/", BASE + "/en", "daily", "1.0"))
    out.append(entry(BASE + "/stack", BASE + "/stack", BASE + "/en/stack", "monthly", "0.6"))
    out.append(entry(BASE + "/en/stack", BASE + "/stack", BASE + "/en/stack", "monthly", "0.6"))
    out.append(entry(BASE + "/k", BASE + "/k", BASE + "/en/k", "daily", "0.9"))
    out.append(entry(BASE + "/en/k", BASE + "/k", BASE + "/en/k", "daily", "0.9"))
    out.append(entry(BASE + "/archiv", BASE + "/archiv", BASE + "/en/archiv", "weekly", "0.6"))
    out.append(entry(BASE + "/en/archiv", BASE + "/archiv", BASE + "/en/archiv", "weekly", "0.6"))
    for n in de:
        d = f"{BASE}/k/{n['id']}"
        o = f"{BASE}/en/k/{n['id']}" if n["id"] in en_ids else BASE + "/en/k"
        out.append(entry(d, d, o, "weekly", "0.7"))
    for n in en:
        o = f"{BASE}/en/k/{n['id']}"
        d = f"{BASE}/k/{n['id']}" if n["id"] in de_ids else BASE + "/k"
        out.append(entry(o, d, o, "weekly", "0.7"))
    out.append("</urlset>\n")
    return "".join(out)



# --- News des Tages: Kasten oben auf den Startseiten (index.html, en/index.html) ---
NEWS_START = "<!-- news-des-tages:start -->"
NEWS_END = "<!-- news-des-tages:end -->"
NEWS_LIMIT = 7
# /en wird von Vercel aus der Datei en.html im Wurzelverzeichnis ausgeliefert; en/index.html wird mitgepflegt.
NEWS_HOME = {"de": ["index.html"], "en": ["en.html", os.path.join("en", "index.html")]}
NEWS_TEXT = {
    "de": {"title": "News des Tages", "x": "X-Kontext", "source": "Quelle", "post": "X-Post", "nodes": "Themen",
           "archive": "Ältere Nachrichten / Archiv", "archive_href": "/archiv",
           "papers": "Branchenzeitungen",
           "paper_links": [("/zeitung/energie", "Energie"), ("/zeitung/telko", "Telekommunikation"),
                           ("/zeitung/versicherung", "Versicherungen")]},
    "en": {"title": "News of the Day", "x": "X context", "source": "Source", "post": "X post", "nodes": "Topics",
           "archive": "Older news / Archive", "archive_href": "/en/archiv",
           "papers": "Industry newspapers",
           "paper_links": [("/en/zeitung/energy", "Energy"), ("/en/zeitung/telecom", "Telecommunications"),
                           ("/en/zeitung/insurance", "Insurance")]},
}
# Übersichtsseiten der drei Branchenzeitungen (DE/EN). Der Startseiten-Block erscheint erst, wenn sie da sind.
PAPER_INDEX = [
    os.path.join("zeitung", "energie", "index.html"),
    os.path.join("zeitung", "telko", "index.html"),
    os.path.join("zeitung", "versicherung", "index.html"),
    os.path.join("en", "zeitung", "energy", "index.html"),
    os.path.join("en", "zeitung", "telecom", "index.html"),
    os.path.join("en", "zeitung", "insurance", "index.html"),
]
PAPER_START = "2027-01-01"
NEWS_CSS = (
    "<style>"
    ".news-day{max-width:1040px;margin:1.25rem auto 0;padding:0 5%}"
    ".news-day-box{background:#fff;border:1px solid #d7dcdb;border-top:3px solid #D7B35F;border-radius:.5rem;padding:.8rem 1rem .4rem}"
    ".news-day h2{font-size:1.15rem;margin:0 0 .4rem;color:#163243}"
    ".news-day ol{list-style:none;margin:0;padding:0}"
    ".news-day li{padding:.5rem 0;border-top:1px solid #eceff0}"
    ".news-day li:first-child{border-top:0}"
    ".news-day h3{font-size:.98rem;margin:0 0 .15rem;line-height:1.35}"
    ".news-day h3 a{color:#254a5d;text-decoration:underline;text-underline-offset:.2em}"
    ".news-day p{margin:0 0 .25rem;font-size:.88rem;color:#435b68;line-height:1.45}"
    ".news-meta{font-size:.76rem;color:#5b6f7a;display:flex;flex-wrap:wrap;gap:.2rem .6rem;align-items:center}"
    ".news-meta a{color:#254a5d}"
    ".news-label{display:inline-block;background:#163243;color:#fff;padding:0 .35rem;border-radius:3px;font-size:.68rem;letter-spacing:.02em}"
    ".news-chips{display:flex;flex-wrap:wrap;gap:.25rem;margin-top:.3rem}"
    ".news-chips a{display:inline-block;background:#eef4f6;color:#254a5d;padding:.02rem .45rem;border-radius:4px;font-size:.72rem;text-decoration:none}"
    ".news-chips a:hover{text-decoration:underline}"
    ".news-day-more{margin:.35rem 0 .55rem;font-size:.9rem}"
    ".news-day-more a{color:#254a5d;font-weight:600}"
    ".news-papers{margin:.35rem 0 .65rem;padding:.65rem .75rem;background:#f7f5ee;border:1px solid #e5dfcf;border-radius:.4rem}"
    ".news-day .news-papers h3{font-size:.95rem;margin:0 0 .35rem;color:#163243;font-weight:700;letter-spacing:.02em;line-height:1.35}"
    ".news-papers ul{display:flex;flex-wrap:wrap;gap:.35rem;list-style:none;margin:0;padding:0}"
    ".news-papers li,.news-papers li:first-child{padding:0;border-top:0}"
    ".news-day .news-papers a{display:inline-block;background:#eef4f6;color:#254a5d;padding:.2rem .7rem;border-radius:4px;font-size:.9rem;text-decoration:none;font-weight:600}"
    ".news-day .news-papers a:hover{text-decoration:underline}"
    "@media(max-width:600px){.news-day{margin-top:.9rem}.news-day-box{padding:.65rem .75rem .3rem}.news-day h2{font-size:1.05rem}}"
    "</style>"
)
TRACKING_PARAM = re.compile(r"^(utm_.*|oc|ocid|gclid|fbclid|mc_cid|mc_eid|igshid|ref_src|ref|cmpid|ncid|s|t|cxt|twclid|msclkid|_ga)$", re.I)
MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def clean_link(url):
    """Nur http(s)-Links, ohne Tracking-Parameter."""
    if not url or not isinstance(url, str) or not re.match(r"^https?://", url):
        return ""
    parts = urllib.parse.urlsplit(url.strip())
    query = [(k, v) for k, v in urllib.parse.parse_qsl(parts.query, keep_blank_values=True) if not TRACKING_PARAM.match(k)]
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, parts.path, urllib.parse.urlencode(query), ""))


def news_date(entry, lang):
    raw = entry.get("published") or ""
    d = None
    try:
        dt = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        try:
            from zoneinfo import ZoneInfo
            dt = dt.astimezone(ZoneInfo("Europe/Berlin"))
        except Exception:
            pass
        d = dt.date()
    except ValueError:
        try:
            d = datetime.date.fromisoformat(entry.get("date") or "")
        except ValueError:
            return ""
    if lang == "de":
        return f"{d.day:02d}.{d.month:02d}.{d.year}"
    return f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"


def news_sort_key(entry):
    return (entry.get("date") or "", entry.get("published") or "")


def berlin_today():
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.now(ZoneInfo("Europe/Berlin")).date()
    except Exception:
        return datetime.date.today()


def newspaper_start():
    path = os.path.join(ROOT, "zeitung", "config", "branchen.json")
    try:
        with open(path, encoding="utf-8") as f:
            start = json.load(f).get("start") or PAPER_START
        datetime.date.fromisoformat(start)
        return start
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return PAPER_START


def newspaper_pages_exist():
    return all(os.path.exists(os.path.join(ROOT, rel)) for rel in PAPER_INDEX)


def newspapers_live():
    """Startseiten-Block nur, wenn die Zeitungsübersichten existieren und der Start erreicht ist.

    Vorschau: ZEITUNG_HOME_LINKS=1 oder VERCEL_ENV=preview, nachdem Beispielseiten erzeugt wurden.
    """
    flag = (os.environ.get("ZEITUNG_HOME_LINKS") or "").strip().lower()
    if flag in ("0", "false", "no"):
        return False
    if not newspaper_pages_exist():
        return False
    if flag in ("1", "true", "yes"):
        return True
    if os.environ.get("VERCEL_ENV") == "preview":
        return True
    return berlin_today().isoformat() >= newspaper_start()


def papers_block(lang):
    if not newspapers_live():
        return ""
    t = NEWS_TEXT[lang]
    items = "".join(f'<li><a href="{e(href)}">{e(label)}</a></li>' for href, label in t["paper_links"])
    return (
        f'<nav class="news-papers" aria-labelledby="news-papers-title">\n'
        f'<h3 id="news-papers-title">{e(t["papers"])}</h3>\n'
        f"<ul>{items}</ul>\n</nav>\n"
    )


def news_box(lang, entries, titles):
    t = NEWS_TEXT[lang]
    prefix = "/k" if lang == "de" else "/en/k"
    items = []
    for x in entries:
        is_x = x.get("unterrubrik") == "X-Kontext" or str(x.get("source", "")).startswith("X ")
        link = clean_link(x.get("post_url") if is_x and x.get("post_url") else (x.get("url") or x.get("post_url")))
        title = x.get("title_de" if lang == "de" else "title_en") or x.get("title_de") or ""
        text = x.get("text_de" if lang == "de" else "text_en") or x.get("text_de") or ""
        head = (f'<a href="{e(link)}" target="_blank" rel="noopener">{e(title)}</a>' if link else e(title))
        meta = []
        if is_x:
            meta.append(f'<span class="news-label">{e(t["x"])}</span>')
        if x.get("source"):
            meta.append(f'<span>{e(x["source"])}</span>')
        date = news_date(x, lang)
        if date:
            meta.append(f'<time datetime="{e((x.get("published") or x.get("date") or ""))}">{e(date)}</time>')
        if link:
            label = t["post"] if is_x else t["source"]
            meta.append(f'<a href="{e(link)}" target="_blank" rel="noopener">{e(label)} ↗</a>')
        chips = "".join(
            f'<a href="{prefix}/{e(nid)}">{e(titles[nid])}</a>' for nid in (x.get("nodes") or []) if nid in titles
        )
        chips_html = f'\n<div class="news-chips" aria-label="{e(t["nodes"])}">{chips}</div>' if chips else ""
        items.append(
            f'<li>\n<h3>{head}</h3>\n<p>{e(text)}</p>\n<div class="news-meta">{"".join(meta)}</div>{chips_html}\n</li>'
        )
    return (
        f"{NEWS_START}\n{NEWS_CSS}\n"
        f'<section class="news-day" aria-labelledby="news-day-title">\n<div class="news-day-box">\n'
        f'<h2 id="news-day-title">{e(t["title"])}</h2>\n'
        + papers_block(lang) +
        '<ol>\n' + "\n".join(items) + "\n</ol>\n"
        f'<p class="news-day-more"><a href="{e(t["archive_href"])}">{e(t["archive"])}</a></p>\n'
        f"</div>\n</section>\n"
        f"{NEWS_END}"
    )


# Branchenlinks auf thematisch passenden Knotenseiten. Nur öffentliche, eindeutige Zuordnungen.
PAPER_TAGS = {
    "energie": {"Energie", "Energy", "Versorger", "Utilities"},
    "telko": {"Telekommunikation", "Telecommunications"},
    "versicherung": {"Versicherung", "Insurance"},
}
PAPER_EXTRA = {
    "energie": {"person-tim-latimer", "check24", "vergleichsportale"},
    "telko": {"m-net", "comcast", "check24", "vergleichsportale"},
    "versicherung": {"check24", "vergleichsportale"},
}
# Seitentags allein machen diese allgemeinen Profile und Kataloge nicht zu einem Branchenthema.
PAPER_EXCLUDE = {
    "stack", "stack-page", "tech-stack-ki", "x-tech-stack",
    "topic-data-centers", "nlighten", "smarttech-katalog", "portal-smarttech",
    "juliet-rothenberg", "benjamin-lakatos",
}


@functools.lru_cache(maxsize=1)
def linked_papers_live():
    return newspapers_live()


def paper_links_for(lang, indices):
    t = NEWS_TEXT[lang]
    links = " · ".join(
        f'<a href="{e(t["paper_links"][i][0])}">{e(t["paper_links"][i][1])}</a>' for i in indices
    )
    if lang == "de":
        label = "Branchenzeitung" if len(indices) == 1 else "Branchenzeitungen"
    else:
        label = "Industry newspaper" if len(indices) == 1 else "Industry newspapers"
    return (
        f'<aside class="node-papers" aria-label="{e(label)}" '
        'style="margin:1rem 0;padding:.65rem .9rem;background:#f7f5ee;border:1px solid #e5dfcf;border-radius:.4rem;font-size:.92rem">'
        f'<strong>{e(label)}:</strong> {links}</aside>'
    )


def node_papers_indices(node):
    nid = node["id"]
    if nid in PAPER_EXCLUDE:
        return []
    tags = set(node.get("tags") or [])
    return [
        i for i, branch in enumerate(("energie", "telko", "versicherung"))
        if tags & PAPER_TAGS[branch] or nid in PAPER_EXTRA[branch]
    ]


def node_paper_box(lang, node):
    indices = node_papers_indices(node)
    if not indices or not linked_papers_live():
        return ""
    return paper_links_for(lang, indices)


def all_paper_box(lang):
    return paper_links_for(lang, [0, 1, 2]) if linked_papers_live() else ""


def update_news_boxes(data):
    path = os.path.join(ROOT, "zeitung", "aktueller-kontext.json")
    if not os.path.exists(path):
        print("News des Tages: zeitung/aktueller-kontext.json fehlt, Startseiten unverändert")
        return 0
    with open(path, encoding="utf-8") as f:
        entries = json.load(f)
    entries = sorted((x for x in entries if isinstance(x, dict)), key=news_sort_key, reverse=True)[:NEWS_LIMIT]
    changed = 0
    for lang, homes in NEWS_HOME.items():
        for home in homes:
            full = os.path.join(ROOT, home)
            if not os.path.exists(full):
                continue
            with open(full, encoding="utf-8") as f:
                page = f.read()
            titles = {n["id"]: n["title"] for n in data[lang]}
            box = news_box(lang, entries, titles)
            if NEWS_START in page and NEWS_END in page:
                new = re.sub(re.escape(NEWS_START) + r".*?" + re.escape(NEWS_END), lambda m: box, page, count=1, flags=re.S)
            else:
                anchor = '<main id="results">'
                if anchor not in page:
                    print(f"News des Tages: Einfügestelle in {home} nicht gefunden")
                    continue
                new = page.replace(anchor, box + "\n" + anchor, 1)
            changed += write(home, new)
    live = newspapers_live()
    print(f"News des Tages: {len(entries)} Einträge auf den Startseiten"
          + ("; Branchenzeitungen verlinkt" if live else "; Branchenzeitungen noch nicht live"))
    return changed

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lastmod", default=datetime.date.today().isoformat(), help="lastmod date for sitemap.xml (YYYY-MM-DD)")
    ap.add_argument("--news-only", action="store_true", help="nur die Nachrichtenboxen der Startseiten aktualisieren")
    args = ap.parse_args()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.lastmod):
        sys.exit("--lastmod must be YYYY-MM-DD")

    data = {lang: load(cfg["data"]) for lang, cfg in LANGS.items()}
    if args.news_only:
        update_news_boxes(data)
        return
    ids = {lang: {n["id"] for n in data[lang]} for lang in LANGS}
    changed = 0
    for lang, cfg in LANGS.items():
        nodes = data[lang]
        other = "en" if lang == "de" else "de"
        freq = Counter(t for n in nodes for t in (n.get("tags") or []))
        for n in nodes:
            changed += write(os.path.join(cfg["dir"], n["id"] + ".html"), node_page(lang, cfg, n, nodes, freq, n["id"] in ids[other]))
        changed += write(os.path.join(cfg["dir"], "index.html"), overview_page(lang, cfg, nodes))
        removed = clean_dir(cfg["dir"], {n["id"] + ".html" for n in nodes} | {"index.html"})
        if removed:
            print(f"{cfg['dir']}: removed stale pages {removed}")
        print(f"{lang}: {len(nodes)} node pages + overview in {cfg['dir']}/")
    changed += write("sitemap.xml", sitemap(data["de"], data["en"], args.lastmod))
    changed += update_news_boxes(data)
    archive = os.path.join(ROOT, "scripts", "build_archive.py")
    if os.path.exists(archive):
        import subprocess
        subprocess.run([sys.executable, archive], check=True)
    # Branchenzeitungen: Einträge vorhandener Zeitungsseiten wieder anhängen (ab Start 1.1.2027)
    zr = os.path.join(ROOT, "scripts", "zeitung", "render.py")
    if os.path.exists(zr):
        import subprocess
        subprocess.run([sys.executable, zr, "--sitemap-only"], check=False)
    print(f"sitemap.xml: {8 + len(data['de']) + len(data['en'])} URLs, lastmod {args.lastmod}")
    print(f"{changed} files written")


if __name__ == "__main__":
    main()
