#!/usr/bin/env python3
"""Sammelt öffentliche Google-News-Signale für die Branchenzeitungen (Energie, Telko, Versicherung).

Ohne Modellaufruf. Holt RSS-Suchen (DE/EN), behält nur Titel, kurzen Quellennamen, Zeit und
einen bereinigten Link, filtert per Stichwortliste, dedupliziert über einen Hash der
normalisierten Schlagzeile (zeitung/state/seen.json, Bereinigung nach 30 Tagen), ordnet
Zielgruppen per Stichwort-Scoring zu, schlägt passende Knoten-IDs aus data.json vor und
schreibt höchstens 8 Kandidaten pro Branche nach zeitung/inbox/<datum>.json.

Aufruf (Repo-Wurzel):
  python3 scripts/zeitung/collect.py [--date JJJJ-MM-TT] [--offline-dir ORDNER]
"""
import argparse
import datetime as dt
import email.utils
import hashlib
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CONFIG = os.path.join(ROOT, "zeitung", "config", "branchen.json")
SEEN = os.path.join(ROOT, "zeitung", "state", "seen.json")
INBOX = os.path.join(ROOT, "zeitung", "inbox")
UA = "Mozilla/5.0 (compatible; ProxenosWissensgraph/1.0; +https://x.interaktivierung.net/)"
TRACKING = re.compile(r"^(utm_.*|oc|ocid|gclid|fbclid|mc_cid|mc_eid|igshid|ref|ref_src|cmpid|ncid|sr_share|ito|wt_.*|pk_.*|mtm_.*|yclid|msclkid|_ga|s_cid)$", re.I)


def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def norm(text):
    text = html.unescape(text or "").lower()
    text = text.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9&+]+", " ", text)).strip()


def kw_pattern(kw):
    """Kurze Stichworte (<= 4 Zeichen) nur als ganzes Wort; laengere auch in Komposita
    (z. B. 'versicher' trifft 'Krankenversicherung'); '*' am Ende = Wortanfang."""
    prefix = kw.endswith("*")
    k = norm(kw[:-1] if prefix else kw)
    if not k:
        return None
    body = re.escape(k).replace(r"\ ", r"\s+")
    if prefix:
        return re.compile(r"\b" + body)
    if len(k) <= 4:
        return re.compile(r"\b" + body + r"\b")
    return re.compile(body)


_cache = {}


def hits(text_norm, keywords):
    n = 0
    for kw in keywords:
        if kw not in _cache:
            _cache[kw] = kw_pattern(kw)
        p = _cache[kw]
        if p and p.search(text_norm):
            n += 1
    return n


def clean_url(url):
    if not url:
        return ""
    try:
        p = urllib.parse.urlsplit(url.strip())
    except ValueError:
        return ""
    if p.scheme not in ("http", "https") or not p.netloc:
        return ""
    host = p.netloc.lower()
    if "news.google." in host or host.endswith("google.com"):
        return ""  # Google-Redirects werden nicht aufgelöst: nur die Quelle nennen
    q = [(k, v) for k, v in urllib.parse.parse_qsl(p.query, keep_blank_values=True) if not TRACKING.match(k)]
    return urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, urllib.parse.urlencode(q), ""))


def split_title(raw, source):
    title = html.unescape(raw or "").strip()
    if source and title.endswith(" - " + source):
        title = title[: -len(" - " + source)].strip()
    elif " - " in title:
        head, tail = title.rsplit(" - ", 1)
        if len(tail) <= 40 and head:
            title = head.strip()
    return title


def fetch(url, timeout=20, tries=3):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as ex:
            if ex.code == 429 and attempt < tries - 1:
                time.sleep(5 * (attempt + 1))
                continue
            raise
    raise RuntimeError("fetch failed")


def feed_items(xml_bytes, lang, query):
    out = []
    root = ET.fromstring(xml_bytes)
    for it in root.findall(".//item"):
        src_el = it.find("source")
        source = (src_el.text or "").strip() if src_el is not None else ""
        source_url = clean_url(src_el.get("url")) if src_el is not None else ""
        title = split_title(it.findtext("title"), source)
        if not title:
            continue
        pub = it.findtext("pubDate") or ""
        try:
            published = email.utils.parsedate_to_datetime(pub).astimezone(dt.timezone.utc)
        except (TypeError, ValueError):
            published = None
        out.append({
            "title": title, "lang": lang, "source": source or (urllib.parse.urlsplit(source_url).netloc if source_url else ""),
            "source_url": source_url, "published": published, "query": query,
        })
    return out


STOP = set("""aber alle allem allen aller alles also beim beide beiden beim dann dass dein deine dem den denn
deren dessen dich dies diese diesem diesen dieser dieses doch dort durch eine einem einen einer eines etwa euer eure fuer
gibt haben hatte hier ihre ihrem ihren ihrer immer jede jedem jeden jeder jedes jetzt kann kein keine koennen mehr muss
muessen nach nicht noch oder ohne schon sehr sein seine seit sich sie sind soll sollen sonst ueber unter viel viele vom von
vor wann warum weil werden wie wieder wird wurde wurden zwischen
about after again against also been before being between both could does doing down during each from further have having
here into itself more most other ours over same should some such than that their theirs them then there these they this
those through under until very were what when where which while whom will with would your germany german deutschland
home neue neuen neuer neues new news energy strom gas grid power solar water wasser group gruppe
media world global international""".split())

BRANCH_STOP = set()


def tokens(text, minlen=4):
    return {t for t in norm(text).split() if len(t) >= minlen and t not in STOP and not t.isdigit()}


def stem(t):
    for suf in ("ungen", "en", "er", "es", "e", "n", "s"):
        if len(t) - len(suf) >= 5 and t.endswith(suf):
            return t[: -len(suf)]
    return t


def stems(ts):
    return {stem(t) for t in ts}


GENERIC = set(norm(w) for w in [
    "Thema", "Topic", "Business", "Person", "Entscheider", "Decision-Makers", "Medien", "Media", "Technologie", "Technology",
    "Deutschland", "DACH", "Kontext", "Context", "Wissen", "Knowledge", "Jahresauswahl", "Portal", "Unternehmen", "Company",
    "B2B", "Europa", "Europe", "Global", "Marketing", "Männer", "Men", "Frauen", "Women", "Premium-Medien", "Premium Media",
    "Energie", "Energy", "Versorger", "Utilities", "Telekommunikation", "Telecommunications", "Versicherung", "Insurance",
])


def suggest_nodes(title, nodes, branch_cfg, limit=4):
    global BRANCH_STOP
    BRANCH_STOP = {norm(k).replace("*", "") for k in branch_cfg.get("knoten_stop", [])}
    tt = stems(tokens(title) - BRANCH_STOP)
    tn = norm(title)
    tags = set(branch_cfg.get("knoten_tags") or [])
    aliases = branch_cfg.get("knoten_aliase", {})
    scored = []
    for n in nodes:
        ntags = set(n.get("tags") or [])
        title_tokens = stems(tokens(n.get("title", ""), 3) - BRANCH_STOP)
        overlap = tt & title_tokens
        score = 2.0 * len(overlap)
        # Titel oder Alias des Knotens vollständig in der Schlagzeile (auch kurze Namen wie O2, 5G, PKV)
        names = {norm(n.get("title", "")), re.sub(r"\s*\(.*?\)\s*", " ", norm(n.get("title", ""))).strip()}
        m = re.search(r"\((.*?)\)", n.get("title", ""))
        if m:
            names.add(norm(m.group(1)))
        names |= {norm(a) for a in aliases.get(n["id"], [])}
        if any(c and len(c) >= 2 and re.search(r"\b" + re.escape(c) + r"\b", tn) for c in names):
            score += 3.0
        for tag in ntags:
            tgn = norm(tag)
            if tgn and tgn not in GENERIC and len(tgn) >= 3 and re.search(r"\b" + re.escape(tgn) + r"\b", tn):
                score += 1.5
        if score <= 0:
            continue
        if ntags & tags:
            score += 1.0
        else:
            score -= 1.5  # Knoten außerhalb der Branche nur bei klarem Treffer
        if n.get("desc", "").startswith(("Ergänzender Knoten", "Supplementary node", "Thema aus")):
            continue  # dünne Kontextknoten nicht vorschlagen
        if "Person" in ntags and not (ntags & tags):
            continue
        if score > 0:
            scored.append((-score, n["title"].lower(), n["id"]))
    scored.sort()
    return [s_[2] for s_ in scored[:limit]]


def audience_scores(title, cfg):
    tn = norm(title)
    scores = {}
    for zg, z in cfg["zielgruppen"].items():
        kws = list(z["keywords"].get("de", [])) + list(z["keywords"].get("en", []))
        scores[zg] = hits(tn, kws)
    return scores


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--offline-dir", help="Ordner mit gespeicherten Feeds <branche>-<sprache>-<n>.xml statt Netzabruf")
    ap.add_argument("--save-feeds", help="Roh-Feeds zusätzlich in diesen Ordner speichern (nur für Tests)")
    args = ap.parse_args()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.date):
        sys.exit("--date muss JJJJ-MM-TT sein")
    day = dt.date.fromisoformat(args.date)
    cfg = load_json(CONFIG)
    nodes = load_json(os.path.join(ROOT, "data.json"), [])
    seen = load_json(SEEN, {"hashes": {}})
    hashes = seen.get("hashes", {})
    # Statusdatei bereinigen
    cutoff = (day - dt.timedelta(days=int(cfg.get("seen_tage", 30)))).isoformat()
    hashes = {h: d for h, d in hashes.items() if d >= cutoff}

    max_age = int(cfg.get("max_alter_tage", 4))
    limit = int(cfg.get("max_kandidaten", 8))
    inbox = {"date": args.date, "generated": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
             "hinweis": "Öffentliche Signale (Titel, Quelle, Zeit). Grundlage für je einen Modellaufruf pro Branche.",
             "branchen": {}}
    stats = {}
    errors = []
    for b, bc in cfg["branchen"].items():
        raw = []
        for lang, queries in bc["suchen"].items():
            sp = cfg["sprachen"][lang]
            for i, q in enumerate(queries):
                name = f"{b}-{lang}-{i}.xml"
                try:
                    if args.offline_dir:
                        with open(os.path.join(args.offline_dir, name), "rb") as f:
                            data = f.read()
                    else:
                        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
                            {"q": q, "hl": sp["hl"], "gl": sp["gl"], "ceid": sp["ceid"]})
                        data = fetch(url)
                        time.sleep(0.7)
                    if args.save_feeds:
                        os.makedirs(args.save_feeds, exist_ok=True)
                        with open(os.path.join(args.save_feeds, name), "wb") as f:
                            f.write(data)
                    raw.extend(feed_items(data, lang, q))
                except Exception as ex:  # Feed-Fehler nicht fatal
                    errors.append(f"{name}: {ex}")
        fetched = len(raw)
        kept = {}
        excl = [norm(x) for x in cfg.get("ausschluss", [])]
        quelle_bezug = {norm(k): v for k, v in (cfg.get("quelle_nur_mit_bezug") or {}).items()}
        rauschen = cfg.get("rauschen", [])
        bad_sources = {norm(x) for x in cfg.get("quellen_ausschluss", [])}
        for it in raw:
            tn = norm(it["title"])
            if not tn or any(x and x in tn for x in excl):
                continue
            if any(norm(x) in tn for x in bc.get("ausschluss", [])):
                continue
            if norm(it["source"]) in bad_sources:
                continue
            need = quelle_bezug.get(norm(it["source"]))
            if need and not any(norm(x) in tn for x in need):
                continue  # Portal-Quelle (z. B. "Vodafone live") mit themenfremder Meldung
            if hits(tn, bc["pflicht"]) == 0:
                continue
            if it["published"] is not None:
                age = (day - it["published"].date()).days
                if age > max_age or age < -1:
                    continue
            h = hashlib.sha1(tn.encode("utf-8")).hexdigest()[:16]
            prev = hashes.get(h)
            if prev and prev != args.date:
                continue  # an einem früheren Tag schon bearbeitet
            if h in kept:
                continue
            it["hash"] = h
            kept[h] = it
        # Dubletten über Sprachgrenzen: gleicher normalisierter Titel bereits erledigt; zusätzlich Titel-Ähnlichkeit
        items = list(kept.values())
        unique = []
        for it in items:
            ts = tokens(it["title"])
            dup = False
            for u in unique:
                us = tokens(u["title"])
                if ts and us and (len(ts & us) / max(1, len(ts | us)) >= 0.5 or len(ts & us) >= 3 or len({t for t in ts & us if len(t) >= 6}) >= 2):
                    dup = True
                    break
            if not dup:
                unique.append(it)
        for it in unique:
            tn = norm(it["title"])
            age = (day - it["published"].date()).days if it["published"] else max_age
            it["relevance"] = hits(tn, bc["pflicht"]) + 0.5 * sum(audience_scores(it["title"], cfg).values()) \
                - 1.5 * hits(tn, rauschen) - 0.4 * max(age, 0)
        unique.sort(key=lambda x: (-(x["relevance"]), -(x["published"].timestamp() if x["published"] else 0)))
        # Mischung DE/EN: höchstens die Hälfte aus einer Sprache, solange genug andere da sind
        def similar(a, b):
            ta, tb = tokens(a["title"]), tokens(b["title"])
            if not ta or not tb:
                return False
            shared = ta & tb
            return len(shared) / len(ta | tb) >= 0.34 or len(shared) >= 3 or len({t for t in shared if len(t) >= 6}) >= 2

        chosen = []
        per_lang = {"de": 0, "en": 0}
        skipped = []
        for it in unique:
            if len(chosen) >= limit:
                break
            if any(similar(it, c) for c in chosen):
                skipped.append(it)
                continue
            if per_lang[it["lang"]] >= max(2, (limit * 3) // 4):
                skipped.append(it)
                continue
            chosen.append(it)
            per_lang[it["lang"]] += 1
        for it in skipped + unique:
            if len(chosen) >= limit:
                break
            if it not in chosen and not any(similar(it, c) for c in chosen):
                chosen.append(it)
        out = []
        for it in chosen:
            sc = audience_scores(it["title"], cfg)
            best = max(sc.values())
            zg = [k for k, v in sc.items() if v > 0 and v >= best - 1] if best > 0 else list(sc)
            hashes[it["hash"]] = args.date
            out.append({
                "id": f"{b}-{it['hash'][:10]}",
                "title": it["title"],
                "lang": it["lang"],
                "source": it["source"],
                "published": it["published"].isoformat().replace("+00:00", "Z") if it["published"] else "",
                "url": it["source_url"],
                "branche": b,
                "zielgruppen": zg,
                "zielgruppen_scores": sc,
                "nodes": suggest_nodes(it["title"], nodes, bc) or list(bc.get("standard_knoten", [])),
            })
        inbox["branchen"][b] = out
        stats[b] = {"feeds_items": fetched, "nach_filter": len(kept), "ohne_aehnliche": len(unique), "kandidaten": len(out)}
    if errors:
        inbox["fehler"] = errors
    save_json(os.path.join(INBOX, f"{args.date}.json"), inbox)
    save_json(SEEN, {"hashes": dict(sorted(hashes.items(), key=lambda x: (x[1], x[0])))})
    for b, s in stats.items():
        print(f"{b}: {s}")
    for e in errors:
        print("Feed-Fehler:", e, file=sys.stderr)
    print(f"geschrieben: zeitung/inbox/{args.date}.json")


if __name__ == "__main__":
    main()
