#!/usr/bin/env python3
"""Rendert die Branchenzeitungen (Energie, Telko, Versicherung) als statisches HTML.

Je Branche und Zielgruppe (Kunden, Berater/Mittler, Marken) eine Seite auf Deutsch und Englisch
(18 Seiten), je Branche eine Übersicht (DE/EN) und je Tag mit Inhalten ein Tagesarchiv (DE/EN).
Ohne Modellaufruf: liest zeitung/branchen/<branche>/<datum>.json, data.json/data-en.json und
zeitung/aktueller-kontext.json.

Pfade (live):
  /zeitung/<branche>/                         Übersicht, z. B. /zeitung/energie
  /zeitung/<branche>/<zielgruppe>             z. B. /zeitung/energie/kunden
  /zeitung/<branche>/archiv/<datum>           Tagesarchiv
  /en/zeitung/<branche-en>/...                energy|telecom|insurance, customers|advisors|brands

Vor dem Startdatum (zeitung/config/branchen.json, "start") schreibt der Renderer nur nach
zeitung/_preview/ (mit noindex, ohne Sitemap). Ab dem Startdatum schreibt er in den Seitenbaum
und trägt die Seiten in sitemap.xml ein.

Aufruf (Repo-Wurzel):
  python3 scripts/zeitung/render.py --date JJJJ-MM-TT [--preview] [--publish] [--preview-publish] [--out ORDNER]
  python3 scripts/zeitung/render.py --sitemap-only [--lastmod JJJJ-MM-TT]

--preview-publish schreibt vor dem Start in den Seitenbaum (noindex, keine Sitemap).
Nur für Vercel-Preview-Deployments; die erzeugten HTML-Dateien nicht committen.
"""
import argparse
import datetime as dt
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = "https://x.interaktivierung.net"
BRANCHEN = ["energie", "telko", "versicherung"]
ZIELGRUPPEN = ["kunden", "mittler", "marken"]
e = html.escape


def load(path, default=None):
    full = path if os.path.isabs(path) else os.path.join(ROOT, path)
    if not os.path.exists(full):
        return default
    with open(full, encoding="utf-8") as f:
        return json.load(f)


CFG = load("zeitung/config/branchen.json", {})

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
h1{font-size:1.8rem;margin:0 0 .4rem;letter-spacing:-.02em}
.lead{font-size:1.05rem;margin:.4rem 0 1rem}
h2{font-size:1.25rem;margin:2rem 0 .8rem;border-bottom:2px solid #D7B35F;padding-bottom:.3rem}
.tabs{display:flex;flex-wrap:wrap;gap:.4rem;margin:1rem 0 1.4rem}
.tabs a{padding:.3rem .8rem;border:1px solid #d7dcdb;border-radius:1rem;background:#fff;text-decoration:none;font-size:.92rem}
.tabs a.active{background:#163243;color:#fff;border-color:#163243}
.layout{display:grid;grid-template-columns:minmax(0,2fr) minmax(240px,1fr);gap:1.4rem;align-items:start}
@media(max-width:820px){.layout{grid-template-columns:1fr}}
article.item{background:#fff;border:1px solid #d7dcdb;border-radius:.5rem;padding:1rem 1.2rem;margin:0 0 .9rem}
article.item h3{margin:.1rem 0 .4rem;font-size:1.1rem;line-height:1.35}
article.item p{margin:.35rem 0}
.meta{font-size:.85rem;color:#435b68}
.box{background:#f8f4ea;border-left:4px solid #D7B35F;padding:.5rem .8rem;margin:.6rem 0 .4rem;font-size:.95rem}
.box strong{display:block;font-size:.8rem;text-transform:uppercase;letter-spacing:.04em;color:#6b5a2e}
aside .panel{background:#fff;border:1px solid #d7dcdb;border-radius:.5rem;padding:.9rem 1rem;margin:0 0 1rem}
aside .panel h2{margin-top:0;font-size:1.05rem}
aside .panel ul{padding-left:1.1rem;margin:.3rem 0}
aside .panel li{margin:.25rem 0}
.tag{display:inline-block;background:#eef4f6;color:#254a5d;padding:.05rem .45rem;border-radius:4px;font-size:.75rem;margin:.1rem .3rem .1rem 0;text-decoration:none}
.nodes a{margin-right:.2rem}
.notice{background:#fff;border:1px dashed #D7B35F;border-radius:.5rem;padding:.7rem 1rem;margin:0 0 1rem}
.group-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:.75rem}
.node{background:#fff;border:1px solid #d7dcdb;border-radius:.5rem;padding:.9rem 1rem}
.node h3{margin:0 0 .3rem;font-size:1rem}
footer{border-top:1px solid #d7dcdb;padding:1.5rem 5%;text-align:center;color:#435b68;font-size:.9rem;background:#fff;margin-top:2rem}
footer nav.legal-links{margin-top:.5rem;display:flex;gap:1rem;justify-content:center;flex-wrap:wrap}"""

T = {
    "de": {
        "site": "Proxenos X · Wissensgraph", "home": "/", "k": "/k", "all_nodes": "Alle Knoten", "stack": "/stack",
        "stack_label": "Stack", "switch": "EN", "other": "en", "overview": "Übersicht", "paper": "Branchenzeitung",
        "zg": {"kunden": "Kunden", "mittler": "Berater & Mittler", "marken": "Marken"},
        "box": {"kunden": "Was heißt das für Sie", "mittler": "Für Berater", "marken": "Für Marken"},
        "panel": {"kunden": "Einordnung für Kunden", "mittler": "Einordnung für Berater und Mittler", "marken": "Einordnung für Marken"},
        "today": "Meldungen vom", "week": "Wochenüberblick", "older": "Weitere Meldungen der Woche",
        "quiet": "In den letzten sieben Tagen gab es für diese Ausgabe weniger als zwei passende Meldungen. Deshalb zeigen wir den Wochenüberblick der Branche.",
        "empty": "Für diesen Tag liegen keine Meldungen vor.", "source": "Quelle", "nodes": "Im Wissensgraph",
        "context": "Aktueller Kontext", "context_x": "X-Kontext", "archive": "Archiv", "audiences": "Ausgaben nach Zielgruppe",
        "branches": "Branchen", "other_aud": "Weitere Ausgaben", "intro_overview": "Tägliche Kurzmeldungen aus öffentlichen Quellen, eingeordnet über den Wissensgraph. Drei Ausgaben: für Kunden, für Berater und Mittler, für Marken.",
        "footer": '<strong>Proxenos X</strong> · Ein redaktioneller Wissensgraph von <a href="https://www.interaktivierung.net/" target="_blank" rel="noreferrer">interaktivierung.net</a>',
        "legal": [("https://academy.interaktivierung.net/", "Academy"), ("https://www.b2badgen.com/smarttech/", "Proxenos Media"),
                  ("https://atlas.b2badgen.com/impressum/", "Impressum"), ("https://atlas.b2badgen.com/datenschutz/", "Datenschutz")],
        "desc_aud": {"kunden": "Tarife, Preise, Wechsel und Rechte", "mittler": "Regulierung, Vertrieb, Provisionen und Vermittlerrecht", "marken": "Wettbewerb, Übernahmen und Positionierung"},
        "day_archive": "Tagesarchiv", "preview": "Vorschau – nicht zur Veröffentlichung",
    },
    "en": {
        "site": "Proxenos X · Knowledge Graph", "home": "/en", "k": "/en/k", "all_nodes": "All nodes", "stack": "/en/stack",
        "stack_label": "Stack", "switch": "DE", "other": "de", "overview": "Overview", "paper": "Industry newspaper",
        "zg": {"kunden": "Customers", "mittler": "Advisors & intermediaries", "marken": "Brands"},
        "box": {"kunden": "What this means for you", "mittler": "For advisors", "marken": "For brands"},
        "panel": {"kunden": "Background for customers", "mittler": "Background for advisors and intermediaries", "marken": "Background for brands"},
        "today": "News of", "week": "Weekly overview", "older": "More news from this week",
        "quiet": "Fewer than two relevant items appeared for this edition in the past seven days, so we show the industry's weekly overview.",
        "empty": "No items are available for this day.", "source": "Source", "nodes": "In the knowledge graph",
        "context": "Current context", "context_x": "X context", "archive": "Archive", "audiences": "Editions by audience",
        "branches": "Industries", "other_aud": "Other editions", "intro_overview": "Daily short news from public sources, placed in context through the knowledge graph. Three editions: for customers, for advisors and intermediaries, for brands.",
        "footer": '<strong>Proxenos X</strong> · An editorial knowledge graph by <a href="https://www.interaktivierung.net/" target="_blank" rel="noreferrer">interaktivierung.net</a>',
        "legal": [("https://academy.interaktivierung.net/", "Academy"), ("https://www.b2badgen.com/smarttech/", "Proxenos Media"),
                  ("https://atlas.b2badgen.com/impressum/", "Imprint"), ("https://atlas.b2badgen.com/datenschutz/", "Privacy")],
        "desc_aud": {"kunden": "tariffs, prices, switching and rights", "mittler": "regulation, distribution, commissions and intermediary law", "marken": "competition, acquisitions and positioning"},
        "day_archive": "Daily archive", "preview": "Preview – not for publication",
    },
}


def bslug(b, lang):
    return CFG["branchen"][b]["slug"][lang]


def zslug(z, lang):
    return CFG["zielgruppen"][z]["slug"][lang]


def bname(b, lang):
    return CFG["branchen"][b]["name"][lang]


def path_overview(b, lang):
    return ("/zeitung/" if lang == "de" else "/en/zeitung/") + bslug(b, lang)


def path_aud(b, z, lang):
    return path_overview(b, lang) + "/" + zslug(z, lang)


def path_archive(b, lang, date):
    return path_overview(b, lang) + "/archiv/" + date


def fmt_date(d, lang):
    dd = dt.date.fromisoformat(d)
    if lang == "de":
        return dd.strftime("%d.%m.%Y")
    return dd.strftime("%-d %B %Y")


def fmt_time(p, lang):
    if not p:
        return ""
    # Some first-party announcements provide only a publication date.
    # Do not present an invented midnight timestamp in those cases.
    if len(p) == 10:
        try:
            return fmt_date(p, lang)
        except ValueError:
            return ""
    try:
        t = dt.datetime.fromisoformat(p.replace("Z", "+00:00"))
    except ValueError:
        return ""
    return t.strftime("%d.%m.%Y %H:%M") if lang == "de" else t.strftime("%-d %b %Y %H:%M")


def meta_desc(text, limit=158):
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    cut = text[:limit - 1]
    if " " in cut:
        cut = cut[:cut.rfind(" ")]
    return cut.rstrip(",;:.") + "…"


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


def shell(lang, title, description, canonical, alt_de, alt_en, body, noindex=False):
    t = T[lang]
    legal = "".join(f'\n    <a href="{e(u)}">{e(x)}</a>' for u, x in t["legal"])
    robots = '\n<meta name="robots" content="noindex,nofollow">' if noindex else ""
    switch = alt_en if lang == "de" else alt_de
    switch_path = switch.replace(BASE, "") or "/"
    home_label = "Proxenos X Startseite" if lang == "de" else "Proxenos X Home"
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">{robots}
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
    <a href="{t['home']}" style="color:#163243;text-decoration:none;font-weight:700;border-left:1px solid #d7dcdb;padding-left:.8rem;font-size:.95rem" aria-label="{home_label}">X</a>
    <div class="header-actions">
      <a class="lang-switch" href="{e(switch_path)}" hreflang="{t['other']}">{t['switch']}</a>
      <a href="{t['k']}" style="font-weight:600;color:#254a5d;text-decoration:none;font-size:.9rem">{e(t['all_nodes'])}</a>
    </div>
  </div>
</header>
<main>
{body}
</main>
<footer>
  <p>{t['footer']} · <a href="{t['k']}">{e(t['all_nodes'])}</a> · <a href="{t['stack']}">{t['stack_label']}</a></p>
  <nav class="legal-links">{legal}
  </nav>
  {advisor_registration(lang, 'zeitung')}
</footer>
</body>
</html>
"""


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            if f.read() == content:
                return False
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return True


def entries_of(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        return data.get("eintraege") or []
    return []


def load_branch_days(b):
    days = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "zeitung", "branchen", b, "*.json"))):
        d = os.path.basename(p)[:-5]
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
            days[d] = entries_of(load(p, []))
    return days


def branch_node_ids(b, nodes, days):
    tags = set(CFG["branchen"][b].get("knoten_tags") or [])
    ids = {n["id"] for n in nodes if tags & set(n.get("tags") or [])}
    for lst in (CFG["branchen"][b].get("einordnung") or {}).values():
        ids |= set(lst)
    for ents in days.values():
        for x in ents:
            ids |= set(x.get("nodes") or [])
    ids |= set(CFG["branchen"][b].get("kontext_knoten") or [])
    return ids


def node_links(ids, lang, nodes_by_id):
    pre = T[lang]["k"]
    out = []
    for i in ids:
        n = nodes_by_id.get(i)
        if n:
            out.append(f'<a class="tag" href="{pre}/{e(i)}">{e(n["title"])}</a>')
    return "".join(out)


def score(x, z):
    s = (x.get("_scores") or {}).get(z)
    base = 2 if z in (x.get("zielgruppen") or []) else 0
    return base + (s or 0)


def render_item(x, lang, z, nodes_by_id, show_box=True):
    t = T[lang]
    title = x.get(f"title_{lang}") or x.get("title_de") or ""
    text = x.get(f"text_{lang}") or ""
    meta = " · ".join(p for p in [e(x.get("source") or ""), fmt_time(x.get("published") or "", lang)] if p)
    src = ""
    if x.get("url"):
        src = f' · <a href="{e(x["url"])}" target="_blank" rel="noopener nofollow">{e(t["source"])}</a>'
    box = ""
    if show_box and z:
        line = x.get(f"{z}_{lang}") or ""
        if line:
            box = f'<div class="box"><strong>{e(t["box"][z])}</strong>{e(line)}</div>'
    nl = node_links(x.get("nodes") or [], lang, nodes_by_id)
    nodes = f'<p class="nodes meta">{e(t["nodes"])}: {nl}</p>' if nl else ""
    return (f'<article class="item" id="{e(x.get("id") or "")}">\n<h3>{e(title)}</h3>\n<p class="meta">{meta}{src}</p>\n'
            f'<p>{e(text)}</p>\n{box}\n{nodes}\n</article>')


def context_items(b, ids, lang, limit=5):
    ctx = load("zeitung/aktueller-kontext.json", []) or []
    hits = [c for c in ctx if set(c.get("nodes") or []) & ids]
    hits.sort(key=lambda c: (c.get("date") or "", c.get("published") or ""), reverse=True)
    return hits[:limit]


def sidebar(b, z, lang, nodes_by_id, ids, days, date):
    t = T[lang]
    parts = []
    ein = (CFG["branchen"][b].get("einordnung") or {}).get(z or "kunden", [])
    lis = "".join(f'<li><a href="{t["k"]}/{e(i)}">{e(nodes_by_id[i]["title"])}</a></li>' for i in ein if i in nodes_by_id)
    if lis:
        parts.append(f'<div class="panel"><h2>{e(t["panel"][z or "kunden"])}</h2><ul>{lis}</ul></div>')
    others = [o for o in ZIELGRUPPEN if o != z]
    lis = "".join(f'<li><a href="{path_aud(b, o, lang)}">{e(t["zg"][o])}</a></li>' for o in others)
    lis += f'<li><a href="{path_overview(b, lang)}">{e(t["paper"])} {e(bname(b, lang))}</a></li>'
    parts.append(f'<div class="panel"><h2>{e(t["other_aud"])}</h2><ul>{lis}</ul></div>')
    ctx = context_items(b, ids, lang)
    if ctx:
        lis = ""
        for c in ctx:
            label = t["context_x"] if c.get("unterrubrik") == "X-Kontext" else t["context"]
            link = c.get("post_url") or c.get("url") or ""
            title = c.get(f"title_{lang}") or c.get("title_de") or ""
            a = f'<a href="{e(link)}" target="_blank" rel="noopener nofollow">{e(title)}</a>' if link else e(title)
            lis += f'<li>{a}<br><span class="meta">{e(label)} · {e(c.get("source") or "")} · {e(fmt_date(c["date"], lang)) if c.get("date") else ""}</span></li>'
        parts.append(f'<div class="panel"><h2>{e(t["context"])}</h2><ul>{lis}</ul></div>')
    arch = [d for d in sorted(days, reverse=True) if d <= date][:10]
    if arch:
        lis = "".join(f'<li><a href="{path_archive(b, lang, d)}">{e(fmt_date(d, lang))}</a></li>' for d in arch)
        parts.append(f'<div class="panel"><h2>{e(t["archive"])}</h2><ul>{lis}</ul></div>')
    bl = "".join(f'<li><a href="{path_overview(o, lang)}">{e(bname(o, lang))}</a></li>' for o in BRANCHEN if o != b)
    parts.append(f'<div class="panel"><h2>{e(t["branches"])}</h2><ul>{bl}</ul></div>')
    return "\n".join(parts)


def tabs(b, lang, active):
    t = T[lang]
    out = [f'<a href="{path_overview(b, lang)}"{" class=\"active\"" if active is None else ""}>{e(t["overview"])}</a>']
    for z in ZIELGRUPPEN:
        out.append(f'<a href="{path_aud(b, z, lang)}"{" class=\"active\"" if active == z else ""}>{e(t["zg"][z])}</a>')
    return '<nav class="tabs" aria-label="' + e(t["audiences"]) + '">' + "".join(out) + "</nav>"


def crumb(b, lang, tail=""):
    t = T[lang]
    s = f'<p class="crumb"><a href="{t["home"]}">{e(t["overview"])}</a> › '
    if tail:
        s += f'<a href="{path_overview(b, lang)}">{e(t["paper"])} {e(bname(b, lang))}</a> › {e(tail)}</p>'
    else:
        s += f'{e(t["paper"])} {e(bname(b, lang))}</p>'
    return s


def window(days, date, n=7):
    end = dt.date.fromisoformat(date)
    start = end - dt.timedelta(days=n - 1)
    out = []
    for d, ents in days.items():
        dd = dt.date.fromisoformat(d)
        if start <= dd <= end:
            for x in ents:
                y = dict(x)
                y["_date"] = d
                out.append(y)
    return out


def attach_scores(b, days_entries, inbox):
    sc = {c["id"]: c.get("zielgruppen_scores") for c in (inbox.get("branchen") or {}).get(b, [])}
    for x in days_entries:
        if x.get("id") in sc:
            x["_scores"] = sc[x["id"]]


def page_audience(b, z, lang, date, days, nodes_by_id, inbox, noindex):
    t = T[lang]
    attach_scores(b, [x for ents in days.values() for x in ents], inbox)
    today = [dict(x) for x in days.get(date, [])]
    attach_scores(b, today, inbox)
    week = window(days, date)
    aud_today = [x for x in today if z in (x.get("zielgruppen") or [])]
    aud_week = [x for x in week if z in (x.get("zielgruppen") or [])]
    quiet = len(aud_week) < 2
    key = lambda x: (-score(x, z), x.get("_date", date), -_ts(x.get("published")))
    main = []
    if quiet:
        main.append(f'<p class="notice">{e(t["quiet"])}</p>')
        items = sorted(week, key=key)
        main.append(f'<h2>{e(t["week"])} · {e(fmt_date((dt.date.fromisoformat(date) - dt.timedelta(days=6)).isoformat(), lang))} – {e(fmt_date(date, lang))}</h2>')
        main += [render_item(x, lang, z, nodes_by_id) for x in items] or [f'<p>{e(t["empty"])}</p>']
    else:
        items = sorted(aud_today or [], key=key)
        main.append(f'<h2>{e(t["today"])} {e(fmt_date(date, lang))}</h2>')
        main += [render_item(x, lang, z, nodes_by_id) for x in items]
        rest = [x for x in today if x not in aud_today and x.get("id") not in {i.get("id") for i in items}]
        earlier = [x for x in aud_week if x.get("_date") != date]
        more = sorted(rest, key=key) + sorted(earlier, key=key)
        if not items and not more:
            main.append(f'<p>{e(t["empty"])}</p>')
        if more:
            main.append(f'<h2>{e(t["older"])}</h2>')
            main += [render_item(x, lang, z, nodes_by_id) for x in more]
    ids = branch_node_ids(b, list(nodes_by_id.values()), days)
    title = f'{bname(b, lang)}: {t["zg"][z]} · {t["paper"]} · Proxenos X'
    if lang == "de":
        desc = f'{t["paper"]} {bname(b, lang)} für {t["zg"][z]}: tägliche Kurzmeldungen zu {t["desc_aud"][z]}, eingeordnet mit Knoten des Wissensgraphs.'
    else:
        desc = f'{bname(b, lang)} {t["paper"].lower()} for {t["zg"][z].lower()}: daily short news on {t["desc_aud"][z]}, linked to knowledge graph nodes.'
    h1 = f'{t["paper"]} {bname(b, lang)} · {t["zg"][z]}'
    body = (crumb(b, lang, t["zg"][z]) + f'\n<h1>{e(h1)}</h1>\n<p class="lead">{e(meta_desc(desc, 220))}</p>\n'
            + (f'<p class="notice">{e(t["preview"])}</p>\n' if noindex else "")
            + tabs(b, lang, z) + '\n<div class="layout">\n<section>\n' + "\n".join(main)
            + '\n</section>\n<aside>\n' + sidebar(b, z, lang, nodes_by_id, ids, days, date) + '\n</aside>\n</div>')
    de_url = BASE + path_aud(b, z, "de")
    en_url = BASE + path_aud(b, z, "en")
    canon = de_url if lang == "de" else en_url
    return shell(lang, title, meta_desc(desc), canon, de_url, en_url, body, noindex)


def _ts(p):
    try:
        return dt.datetime.fromisoformat((p or "").replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0


def page_overview(b, lang, date, days, nodes_by_id, noindex):
    t = T[lang]
    today = days.get(date) or (days[max(d for d in days if d <= date)] if any(d <= date for d in days) else [])
    shown = date if date in days else (max(d for d in days if d <= date) if any(d <= date for d in days) else date)
    cards = []
    for z in ZIELGRUPPEN:
        n = sum(1 for x in window(days, date) if z in (x.get("zielgruppen") or []))
        label = f"{n} Meldungen in 7 Tagen" if lang == "de" else f"{n} items in 7 days"
        cards.append(f'<div class="node"><h3><a href="{path_aud(b, z, lang)}">{e(t["zg"][z])}</a></h3><p class="meta">{e(label)} · {e(t["desc_aud"][z])}</p></div>')
    items = [render_item(x, lang, None, nodes_by_id, show_box=False) for x in today]
    ids = branch_node_ids(b, list(nodes_by_id.values()), days)
    title = f'{t["paper"]} {bname(b, lang)} · Proxenos X'
    desc = f'{t["paper"]} {bname(b, lang)}: {t["intro_overview"]}' if lang == "de" else f'{bname(b, lang)} {t["paper"].lower()}: {t["intro_overview"]}'
    body = (crumb(b, lang) + f'\n<h1>{e(t["paper"])} {e(bname(b, lang))}</h1>\n<p class="lead">{e(t["intro_overview"])}</p>\n'
            + (f'<p class="notice">{e(t["preview"])}</p>\n' if noindex else "")
            + tabs(b, lang, None) + f'\n<h2>{e(t["audiences"])}</h2>\n<div class="group-grid">\n' + "\n".join(cards) + "\n</div>\n"
            + '<div class="layout">\n<section>\n' + f'<h2>{e(t["today"])} {e(fmt_date(shown, lang))}</h2>\n'
            + ("\n".join(items) or f'<p>{e(t["empty"])}</p>')
            + '\n</section>\n<aside>\n' + sidebar(b, None, lang, nodes_by_id, ids, days, date) + '\n</aside>\n</div>')
    de_url = BASE + path_overview(b, "de")
    en_url = BASE + path_overview(b, "en")
    return shell(lang, title, meta_desc(desc), de_url if lang == "de" else en_url, de_url, en_url, body, noindex)


def page_archive(b, lang, d, days, nodes_by_id, noindex):
    t = T[lang]
    items = [render_item(x, lang, None, nodes_by_id, show_box=False) for x in days.get(d, [])]
    # Zielgruppenzeilen kompakt ergänzen
    ids = branch_node_ids(b, list(nodes_by_id.values()), days)
    title = f'{t["day_archive"]} {fmt_date(d, lang)} · {t["paper"]} {bname(b, lang)} · Proxenos X'
    desc = (f'{t["day_archive"]} der {t["paper"]} {bname(b, lang)} vom {fmt_date(d, lang)}: Kurzmeldungen mit Einordnung im Wissensgraph.'
            if lang == "de" else f'{t["day_archive"]} of the {bname(b, lang)} {t["paper"].lower()} for {fmt_date(d, lang)}: short news linked to the knowledge graph.')
    body = (crumb(b, lang, f'{t["day_archive"]} {fmt_date(d, lang)}') + f'\n<h1>{e(t["day_archive"])} {e(bname(b, lang))} · {e(fmt_date(d, lang))}</h1>\n'
            + (f'<p class="notice">{e(t["preview"])}</p>\n' if noindex else "")
            + tabs(b, lang, "archiv") + '\n<div class="layout">\n<section>\n' + ("\n".join(items) or f'<p>{e(t["empty"])}</p>')
            + '\n</section>\n<aside>\n' + sidebar(b, None, lang, nodes_by_id, ids, days, d) + '\n</aside>\n</div>')
    de_url = BASE + path_archive(b, "de", d)
    en_url = BASE + path_archive(b, "en", d)
    return shell(lang, title, meta_desc(desc), de_url if lang == "de" else en_url, de_url, en_url, body, noindex)


def out_file(root, url_path):
    return os.path.join(root, url_path.strip("/"), "index.html")


def sitemap_entries(lastmod_default):
    """Sitemap-Einträge für alle vorhandenen, indexierbaren Zeitungsseiten im Seitenbaum."""
    start = CFG.get("start", "2027-01-01")
    urls = []
    for b in BRANCHEN:
        for lang in ("de", "en"):
            ov = path_overview(b, lang)
            pages = [(ov, path_overview(b, "de"), path_overview(b, "en"), "daily", "0.8")]
            for z in ZIELGRUPPEN:
                pages.append((path_aud(b, z, lang), path_aud(b, z, "de"), path_aud(b, z, "en"), "daily", "0.7"))
            for p in sorted(glob.glob(os.path.join(ROOT, path_archive(b, lang, "").strip("/"), "*", "index.html"))):
                d = os.path.basename(os.path.dirname(p))
                if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) and d >= start:
                    pages.append((path_archive(b, lang, d), path_archive(b, "de", d), path_archive(b, "en", d), "monthly", "0.5"))
            for loc, d_, e_, freq, prio in pages:
                f = out_file(ROOT, loc)
                if not os.path.exists(f):
                    continue
                with open(f, encoding="utf-8") as fh:
                    if "noindex" in fh.read():
                        continue
                if freq == "monthly":
                    lm = os.path.basename(loc)  # Archiv: Datum des Tages
                else:
                    ds = [os.path.basename(p)[:-5] for b2 in BRANCHEN
                          for p in glob.glob(os.path.join(ROOT, "zeitung", "branchen", b2, "*.json"))]
                    ds = [d for d in ds if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) and d >= start]
                    lm = max(ds) if ds else start
                urls.append((BASE + loc, BASE + d_, BASE + e_, lm, freq, prio))
    out = []
    for loc, d_, e_, lm, freq, prio in urls:
        out.append("  <url>\n" f"    <loc>{e(loc)}</loc>\n"
                   f'    <xhtml:link rel="alternate" hreflang="de" href="{e(d_)}"/>\n'
                   f'    <xhtml:link rel="alternate" hreflang="en" href="{e(e_)}"/>\n'
                   f"    <lastmod>{lm}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>\n")
    return out


def update_sitemap():
    sm = os.path.join(ROOT, "sitemap.xml")
    with open(sm, encoding="utf-8") as f:
        xml = f.read()
    # vorhandene Zeitungseinträge entfernen, dann neu anhängen
    xml = re.sub(r"  <url>\n    <loc>" + re.escape(BASE) + r"(?:/en)?/zeitung/[^<]*</loc>\n.*?  </url>\n", "", xml, flags=re.S)
    entries = sitemap_entries(None)
    xml = xml.replace("</urlset>\n", "".join(entries) + "</urlset>\n") if "</urlset>\n" in xml else xml.replace("</urlset>", "".join(entries) + "</urlset>\n")
    with open(sm, "w", encoding="utf-8") as f:
        f.write(xml)
    return len(entries)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--preview", action="store_true", help="nach zeitung/_preview schreiben (noindex, keine Sitemap)")
    ap.add_argument("--publish", action="store_true", help="auch vor dem Startdatum in den Seitenbaum schreiben")
    ap.add_argument("--preview-publish", action="store_true",
                    help="vor dem Start in den Seitenbaum schreiben (noindex, keine Sitemap, nicht committen)")
    ap.add_argument("--out", help="Ausgabewurzel (Standard: Repo bzw. zeitung/_preview)")
    ap.add_argument("--sitemap-only", action="store_true")
    ap.add_argument("--lastmod")
    args = ap.parse_args()
    start = CFG.get("start", "2027-01-01")
    if args.sitemap_only:
        print(f"sitemap.xml: {update_sitemap()} Zeitungs-URLs")
        return
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
        sys.exit("--date muss JJJJ-MM-TT sein")
    preview_publish = args.preview_publish and not args.publish
    preview = args.preview or (args.date < start and not args.publish and not preview_publish)
    if preview_publish:
        out_root = args.out or ROOT
        noindex = True
    else:
        out_root = args.out or (os.path.join(ROOT, "zeitung", "_preview") if preview else ROOT)
        noindex = preview or os.path.abspath(out_root) != os.path.abspath(ROOT)
    nodes = {lang: load("data.json" if lang == "de" else "data-en.json", []) for lang in ("de", "en")}
    inbox = load(f"zeitung/inbox/{args.date}.json", {}) or {}
    count = 0
    aud_count = 0
    for b in BRANCHEN:
        days = load_branch_days(b)
        if args.date not in days:
            print(f"Hinweis: zeitung/branchen/{b}/{args.date}.json fehlt – Seiten zeigen den letzten Stand bzw. Wochenüberblick")
        for lang in ("de", "en"):
            nb = {n["id"]: n for n in nodes[lang]}
            write(out_file(out_root, path_overview(b, lang)), page_overview(b, lang, args.date, days, nb, noindex))
            count += 1
            for z in ZIELGRUPPEN:
                write(out_file(out_root, path_aud(b, z, lang)), page_audience(b, z, lang, args.date, days, nb, inbox, noindex))
                count += 1
                aud_count += 1
            for d in sorted(days):
                if d <= args.date and (preview or preview_publish or d >= start):
                    write(out_file(out_root, path_archive(b, lang, d)), page_archive(b, lang, d, days, nb, noindex))
                    count += 1
    rel = os.path.relpath(out_root, ROOT)
    print(f"{count} Seiten geschrieben nach {rel if rel != '.' else 'Seitenbaum'} ({aud_count} Zielgruppenseiten){' – Vorschau mit noindex' if noindex else ''}")
    if not noindex:
        print(f"sitemap.xml: {update_sitemap()} Zeitungs-URLs")
    else:
        print("sitemap.xml unverändert (Vorschau)")


if __name__ == "__main__":
    main()
