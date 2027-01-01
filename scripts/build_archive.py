#!/usr/bin/env python3
"""Pflegt das Nachrichtenarchiv und erzeugt die Archivseiten.

Liest und schreibt ``zeitung/archiv.json``. Neue oder korrigierte Einträge aus
``zeitung/aktueller-kontext.json`` werden übernommen. Einträge, die aus der
Kontext-Datei fallen, bleiben im Archiv. Mit ``--from-history`` kommen zusätzlich
alle Fassungen aus der Git-Historie von ``zeitung/aktueller-kontext.json`` dazu.

Dubletten: gleiche ID, sonst gleicher Titel, gleiche Quelle und gleiches Datum.
Gespeichert werden nur öffentliche Angaben: Titel, eigene Kurzfassung, kurzer
Quellenname, Zeit und der bereits veröffentlichte Link ohne Tracking-Parameter.

Aufruf (Repo-Wurzel):
  python3 scripts/build_archive.py
  python3 scripts/build_archive.py --from-history
"""
import argparse
import datetime
import html
import importlib.util
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_nodes", ROOT / "scripts" / "build-nodes.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)
e = html.escape

ARCHIVE_PATH = ROOT / "zeitung" / "archiv.json"
CONTEXT_PATH = ROOT / "zeitung" / "aktueller-kontext.json"
PUBLIC_FIELDS = (
    "id", "date", "published", "title_de", "title_en", "text_de", "text_en",
    "source", "url", "post_url", "nodes", "rubrik", "unterrubrik",
)

ARCHIVE_CSS = """
.archive-filter{display:flex;flex-wrap:wrap;gap:.4rem;margin:1rem 0 0}
.archive-filter button{font:inherit;cursor:pointer;background:#fff;border:1px solid #d7dcdb;border-radius:1rem;padding:.25rem .8rem;color:#254a5d}
.archive-filter button[aria-pressed="true"]{background:#163243;color:#fff;border-color:#163243}
.archive-day{margin:1.6rem 0 0}
.archive-day h2{font-size:1.15rem}
.archive-list{display:grid;gap:.75rem}
.archive-list article.node h3 a{color:#254a5d}
.archive-meta{display:flex;flex-wrap:wrap;gap:.2rem .7rem;align-items:center}
.archive-label{display:inline-block;background:#163243;color:#fff;padding:0 .35rem;border-radius:3px;font-size:.68rem}
.archive-empty{display:none}
"""


def is_x(entry):
    return entry.get("unterrubrik") == "X-Kontext" or str(entry.get("source", "")).startswith("X ")


def section_of(entry):
    return "x" if is_x(entry) else "kontext"


def norm(value):
    return re.sub(r"\s+", " ", str(value or "")).strip().casefold()


def dedupe_date(entry):
    if entry.get("date"):
        return str(entry["date"])[:10]
    published = str(entry.get("published") or "")
    return published[:10]


def public_entry(raw):
    """Nur bereits veröffentlichte öffentliche Felder, Links ohne Tracking."""
    if not isinstance(raw, dict):
        return None
    title = (raw.get("title_de") or raw.get("title_en") or "").strip()
    source = (raw.get("source") or "").strip()
    if not title or not source:
        return None
    entry = {}
    for key in PUBLIC_FIELDS:
        if key not in raw or raw[key] in (None, "", []):
            continue
        entry[key] = raw[key]
    entry["title_de"] = (raw.get("title_de") or title).strip()
    entry["source"] = source
    if raw.get("url"):
        cleaned = build.clean_link(raw.get("url"))
        if cleaned:
            entry["url"] = cleaned
        else:
            entry.pop("url", None)
    if raw.get("post_url"):
        cleaned = build.clean_link(raw.get("post_url"))
        if cleaned:
            entry["post_url"] = cleaned
        else:
            entry.pop("post_url", None)
    nodes = [n for n in (raw.get("nodes") or []) if isinstance(n, str) and re.fullmatch(r"[A-Za-z0-9._-]+", n)]
    if nodes:
        entry["nodes"] = nodes
    else:
        entry.pop("nodes", None)
    if is_x(raw):
        entry["unterrubrik"] = "X-Kontext"
        entry["rubrik"] = raw.get("rubrik") or "Aktueller Kontext"
    else:
        entry.pop("unterrubrik", None)
        entry["rubrik"] = raw.get("rubrik") or "Aktueller Kontext"
    if not entry.get("id"):
        entry["id"] = "archiv-" + re.sub(r"[^a-z0-9]+", "-", norm(title))[:60].strip("-")
    return entry


def title_key(entry):
    return (norm(entry.get("title_de") or entry.get("title_en")), norm(entry.get("source")), dedupe_date(entry))


def prefer(old, new):
    """Neuere öffentliche Fassung behalten; ein vorhandener Link geht nicht verloren."""
    chosen = dict(new)
    for key in ("url", "post_url", "published", "text_de", "text_en", "title_en", "nodes"):
        if not chosen.get(key) and old.get(key):
            chosen[key] = old[key]
    if not chosen.get("date") and old.get("date"):
        chosen["date"] = old["date"]
    return chosen


def merge_entries(batches):
    by_id = {}
    order = []
    for batch in batches:
        for raw in batch:
            entry = public_entry(raw)
            if not entry:
                continue
            iid = entry["id"]
            if iid in by_id:
                by_id[iid] = prefer(by_id[iid], entry)
            else:
                by_id[iid] = entry
                order.append(iid)
    # Zweite Stufe: gleicher Titel, gleiche Quelle, gleiches Datum.
    by_title = {}
    kept = []
    for iid in order:
        entry = by_id[iid]
        key = title_key(entry)
        if key in by_title:
            prev_id = by_title[key]
            prev = by_id[prev_id]
            winner = prefer(prev, entry)
            # Die zuerst gesehene ID bleibt, damit bestehende Verweise stabil sind.
            winner["id"] = prev_id
            by_id[prev_id] = winner
            continue
        by_title[key] = iid
        kept.append(iid)
    return [by_id[iid] for iid in kept]


def load_json(path):
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data if isinstance(data, list) else []


def history_batches():
    try:
        commits = subprocess.check_output(
            ["git", "log", "--reverse", "--format=%H", "--", "zeitung/aktueller-kontext.json"],
            cwd=ROOT, text=True,
        ).split()
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Archiv: Git-Historie nicht lesbar, nur vorhandene Dateien werden zusammengeführt")
        return []
    batches = []
    for commit in commits:
        try:
            raw = subprocess.check_output(
                ["git", "show", f"{commit}:zeitung/aktueller-kontext.json"],
                cwd=ROOT,
            )
            data = json.loads(raw)
        except (subprocess.CalledProcessError, json.JSONDecodeError):
            continue
        if isinstance(data, list):
            batches.append(data)
    return batches


def sort_key(entry):
    return (display_date(entry), entry.get("published") or "", entry.get("id") or "")


def display_date(entry):
    raw = entry.get("published") or ""
    try:
        dt = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        try:
            from zoneinfo import ZoneInfo
            dt = dt.astimezone(ZoneInfo("Europe/Berlin"))
        except Exception:
            pass
        return dt.date().isoformat()
    except ValueError:
        try:
            return datetime.date.fromisoformat(entry.get("date") or "").isoformat()
        except ValueError:
            return ""


def format_day(iso, lang):
    try:
        d = datetime.date.fromisoformat(iso)
    except ValueError:
        return iso
    if lang == "de":
        return f"{d.day:02d}.{d.month:02d}.{d.year}"
    return f"{d.day} {build.MONTHS_EN[d.month - 1]} {d.year}"


def card(entry, lang, titles):
    source_link = build.clean_link(
        entry.get("post_url") if is_x(entry) and entry.get("post_url") else (entry.get("url") or entry.get("post_url"))
    )
    title = entry.get("title_de" if lang == "de" else "title_en") or entry.get("title_de") or ""
    date = build.news_date(entry, lang)
    stamp = entry.get("published") or entry.get("date") or ""
    date_html = f'<time datetime="{e(stamp)}">{e(date)}</time>' if date else ""
    if source_link:
        body = entry.get("text_de" if lang == "de" else "text_en") or entry.get("text_de") or ""
        head = f'<a href="{e(source_link)}" rel="noopener" target="_blank">{e(title)}</a>'
        note = ""
        link_label = ("X-Post ↗" if lang == "de" else "X post ↗") if is_x(entry) else ("Quelle ↗" if lang == "de" else "Source ↗")
        link_html = f'<a href="{e(source_link)}" rel="noopener" target="_blank">{e(link_label)}</a>'
    else:
        body = ""
        head = e(title)
        note = ("Originalquelle nicht verlinkt; Inhalt redaktionell ungeprüft."
                if lang == "de" else
                "Original source not linked; content awaiting editorial verification.")
        link_html = ""
    prefix = "/k/" if lang == "de" else "/en/k/"
    linked = [f'<a class="tag" href="{prefix}{e(nid)}">{e(titles[nid])}</a>' for nid in entry.get("nodes", []) if nid in titles]
    label = ""
    if is_x(entry):
        label = f'<span class="archive-label">{"X-Kontext" if lang == "de" else "X context"}</span>'
    note_html = f"<p>{e(note)}</p>" if note else ""
    body_html = f"<p>{e(body)}</p>" if body else ""
    return (
        f'<article class="node" data-section="{section_of(entry)}">'
        f"<h3>{head}</h3>{body_html}"
        f'<p class="archive-meta">{label}<span>{e(entry.get("source", ""))}</span>{date_html}{link_html}</p>'
        f"{note_html}<div>{''.join(linked)}</div></article>"
    )


def render_pages(entries):
    nodes = {lang: build.load(cfg["data"]) for lang, cfg in build.LANGS.items()}
    ordered = sorted(entries, key=sort_key, reverse=True)
    news_n = sum(1 for x in ordered if not is_x(x))
    posts_n = len(ordered) - news_n
    for lang, cfg in build.LANGS.items():
        titles = {n["id"]: n["title"] for n in nodes[lang]}
        title = "Nachrichtenarchiv" if lang == "de" else "News archive"
        intro = (
            "Ältere und aktuelle Meldungen sowie ausgewählte X-Beiträge, nach Datum gruppiert. "
            "Jede Karte nennt die eigene Kurzfassung, die Quelle und den veröffentlichten Link."
            if lang == "de" else
            "Older and current news items and selected X posts, grouped by date. "
            "Each card shows the short summary, the source and the published link."
        )
        all_label = "Alle" if lang == "de" else "All"
        news_label = "Kontext" if lang == "de" else "Context"
        posts_label = "X-Kontext" if lang == "de" else "X context"
        home = "/" if lang == "de" else "/en"
        home_label = "Startseite" if lang == "de" else "Home"
        groups = []
        current_day = None
        bucket = []
        def flush():
            if current_day is None:
                return
            groups.append(
                f'<section class="archive-day" data-day="{e(current_day)}">'
                f"<h2>{e(format_day(current_day, lang))}</h2>"
                f'<div class="archive-list">{"".join(bucket)}</div></section>'
            )
        for entry in ordered:
            day = display_date(entry) or entry.get("date") or ""
            if day != current_day:
                flush()
                current_day = day
                bucket = []
            bucket.append(card(entry, lang, titles))
        flush()
        body = (
            f'<p class="crumb"><a href="{home}">{e(home_label)}</a></p>'
            f"<style>{ARCHIVE_CSS}</style>"
            f"<h1>{e(title)}</h1><p>{e(intro)}</p>{build.all_paper_box(lang)}"
            f'<div class="archive-filter" role="group" aria-label="{e("Bereich" if lang == "de" else "Section")}">'
            f'<button type="button" data-filter="all" aria-pressed="true">{e(all_label)} ({len(ordered)})</button>'
            f'<button type="button" data-filter="kontext" aria-pressed="false">{e(news_label)} ({news_n})</button>'
            f'<button type="button" data-filter="x" aria-pressed="false">{e(posts_label)} ({posts_n})</button>'
            f"</div>"
            + "".join(groups)
            + """<script>
(function(){
  var buttons=[].slice.call(document.querySelectorAll('.archive-filter button'));
  function apply(name){
    buttons.forEach(function(b){b.setAttribute('aria-pressed', b.getAttribute('data-filter')===name?'true':'false');});
    document.querySelectorAll('.archive-day').forEach(function(day){
      var shown=0;
      day.querySelectorAll('article').forEach(function(card){
        var on=name==='all'||card.getAttribute('data-section')===name;
        card.hidden=!on;
        if(on) shown++;
      });
      day.hidden=shown===0;
    });
  }
  buttons.forEach(function(b){b.addEventListener('click', function(){apply(b.getAttribute('data-filter'));});});
})();
</script>"""
        )
        route = "/archiv" if lang == "de" else "/en/archiv"
        other = "/en/archiv" if lang == "de" else "/archiv"
        url = build.BASE + route
        meta = {
            "@context": "https://schema.org",
            "@type": "CollectionPage",
            "name": title,
            "url": url,
            "inLanguage": lang,
            "isPartOf": {"@type": "WebSite", "name": "Proxenos X", "url": build.BASE + ("/" if lang == "de" else "/en")},
        }
        page = build.page_shell(
            lang, cfg, title + " · Proxenos X", intro, url,
            build.BASE + "/archiv", build.BASE + "/en/archiv", body, meta, other,
        )
        dest = ROOT / ("archiv/index.html" if lang == "de" else "en/archiv/index.html")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page, encoding="utf-8")
        print(f"{dest.relative_to(ROOT)}: {news_n} Kontext, {posts_n} X-Kontext")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from-history", action="store_true", help="Git-Historie von zeitung/aktueller-kontext.json einbeziehen")
    args = parser.parse_args()
    batches = []
    if args.from_history:
        batches.extend(history_batches())
    batches.append(load_json(ARCHIVE_PATH))
    batches.append(load_json(CONTEXT_PATH))
    entries = merge_entries(batches)
    entries = sorted(entries, key=sort_key, reverse=True)
    ARCHIVE_PATH.write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"zeitung/archiv.json: {len(entries)} Einträge")
    render_pages(entries)


if __name__ == "__main__":
    main()
