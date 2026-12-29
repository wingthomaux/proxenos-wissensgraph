#!/usr/bin/env python3
"""Build a static bilingual archive from the editorial news context."""
import html
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_nodes", ROOT / "scripts" / "build-nodes.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
e = html.escape

entries = json.loads((ROOT / "zeitung" / "aktueller-kontext.json").read_text(encoding="utf-8"))
nodes = {lang: build.load(cfg["data"]) for lang, cfg in build.LANGS.items()}

def card(entry, lang, titles):
    is_x = entry.get("unterrubrik") == "X-Kontext" or str(entry.get("source", "")).startswith("X ")
    source = build.clean_link(entry.get("post_url") if is_x and entry.get("post_url") else (entry.get("url") or entry.get("post_url")))
    title = entry.get("title_de" if lang == "de" else "title_en") or entry.get("title_de") or ""
    date = build.news_date(entry, lang)
    date_html = f'<time datetime="{e(entry.get("published") or entry.get("date") or "")}">{e(date)}</time>' if date else ""
    if source:
        body = entry.get("text_de" if lang == "de" else "text_en") or entry.get("text_de") or ""
        head = f'<a href="{e(source)}" rel="noopener" target="_blank">{e(title)}</a>'
        note = ""
    else:
        # Retain historical records without presenting unsupported claims as verified.
        body = ""
        head = e(title)
        note = "Originalquelle nicht verlinkt; Inhalt redaktionell ungeprüft." if lang == "de" else "Original source not linked; content awaiting editorial verification."
    prefix = "/k/" if lang == "de" else "/en/k/"
    linked = [f'<a class="tag" href="{prefix}{e(nid)}">{e(titles[nid])}</a>' for nid in entry.get("nodes", []) if nid in titles]
    return (f'<article class="node"><h3>{head}</h3>'
            f'<p>{e(body)}</p><p>{e(entry.get("source", ""))} {date_html}</p>'
            f'<p>{e(note)}</p><div>{"".join(linked)}</div></article>')

for lang, cfg in build.LANGS.items():
    titles = {n["id"]: n["title"] for n in nodes[lang]}
    ordered = sorted((x for x in entries if isinstance(x, dict)), key=build.news_sort_key, reverse=True)
    news = [x for x in ordered if not (x.get("unterrubrik") == "X-Kontext" or str(x.get("source", "")).startswith("X "))]
    posts = [x for x in ordered if x not in news]
    title = "Nachrichtenarchiv" if lang == "de" else "News archive"
    intro = ("Meldungen und ausgewählte X-Beiträge mit Datum, Quellen und Verbindungen zum Wissensgraphen. Ältere Einträge ohne direkten Quellenlink sind als ungeprüft gekennzeichnet." if lang == "de" else "News and selected X posts with dates, sources and links to the knowledge graph. Older entries without a direct source link are marked as unverified.")
    news_heading = "Nachrichten" if lang == "de" else "News"
    posts_heading = "X-Kontext" if lang == "de" else "X context"
    body = (f'<h1>{e(title)}</h1><p>{e(intro)}</p>'
            f'<nav class="tag-nav"><a class="tag" href="#news">{e(news_heading)} ({len(news)})</a>'
            f'<a class="tag" href="#x">{e(posts_heading)} ({len(posts)})</a></nav>'
            f'<section id="news"><h2>{e(news_heading)}</h2><div class="group-grid">'
            + "".join(card(x, lang, titles) for x in news) + "</div></section>"
            + f'<section id="x"><h2>{e(posts_heading)}</h2><div class="group-grid">'
            + "".join(card(x, lang, titles) for x in posts) + "</div></section>")
    route = "/archiv" if lang == "de" else "/en/archiv"
    other = "/en/archiv" if lang == "de" else "/archiv"
    url = build.BASE + route
    meta = {"@context":"https://schema.org","@type":"CollectionPage","name":title,"url":url,"inLanguage":lang}
    page = build.page_shell(lang, cfg, title + " · Proxenos X", intro, url, build.BASE + "/archiv", build.BASE + "/en/archiv", body, meta, other)
    dest = ROOT / ("archiv/index.html" if lang == "de" else "en/archiv/index.html")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding="utf-8")
    print(f"{dest.relative_to(ROOT)}: {len(news)} news, {len(posts)} X posts")
