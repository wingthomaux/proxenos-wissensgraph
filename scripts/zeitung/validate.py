#!/usr/bin/env python3
"""Prüft die Branchen-JSONs zeitung/branchen/<branche>/<datum>.json (Ausgabe des Modellaufrufs).

Geprüft werden: Schema und Pflichtfelder, Branche und Datum, Länge der Texte (neutraler Text
1–2 Sätze, Zielgruppenzeilen eine Zeile), keine Werbe-/Sponsored-Hinweise, keine Tracking-Links
oder Google-Redirects, Existenz aller Knoten-IDs in data.json und data-en.json, gültige
Zielgruppen, keine doppelten IDs.

Aufruf (Repo-Wurzel):
  python3 scripts/zeitung/validate.py --date JJJJ-MM-TT [--branche energie|telko|versicherung]
Rückgabewert 0 = alles gültig, 1 = Fehler.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BRANCHEN = ["energie", "telko", "versicherung"]
ZIELGRUPPEN = ["kunden", "mittler", "marken"]
REQUIRED = ["id", "title_de", "title_en", "text_de", "text_en", "kunden_de", "kunden_en", "mittler_de", "mittler_en",
            "marken_de", "marken_en", "source", "published", "url", "nodes", "zielgruppen"]
TRACKING = re.compile(r"^(utm_.*|oc|ocid|gclid|fbclid|mc_cid|mc_eid|igshid|ref_src|cmpid|ncid|yclid|msclkid|_ga|s_cid)$", re.I)
AD_WORDS = re.compile(r"\b(anzeige|sponsored|sponsoring|werbung|advertorial|rabattcode|gutscheincode|affiliate[- ]?link|"
                      r"jetzt kaufen|jetzt sichern|nur heute|deal)\b", re.I)
URL_IN_TEXT = re.compile(r"https?://|www\.", re.I)


def sentences(text):
    parts = [p for p in re.split(r"(?<=[.!?])\s+(?=[A-ZÄÖÜ0-9„\"])", text.strip()) if p]
    return len(parts)


def check_url(url, where, errors):
    if url in ("", None):
        return
    if not isinstance(url, str):
        errors.append(f"{where}: url muss Text sein")
        return
    p = urllib.parse.urlsplit(url)
    if p.scheme not in ("http", "https") or not p.netloc:
        errors.append(f"{where}: ungültige url {url!r}")
    host = p.netloc.lower()
    if "google." in host and ("news" in host or "/url" in p.path):
        errors.append(f"{where}: Google-Redirect/News-Link nicht erlaubt ({url})")
    for k, _ in urllib.parse.parse_qsl(p.query, keep_blank_values=True):
        if TRACKING.match(k):
            errors.append(f"{where}: Tracking-Parameter {k} in url")


def validate_file(path, branche, date, ids_de, ids_en):
    errors = []
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as ex:
        return [f"{path}: nicht lesbar oder kein gültiges JSON ({ex})"]
    if isinstance(data, list):
        entries = data
    elif isinstance(data, dict):
        entries = data.get("eintraege")
        if data.get("branche") not in (None, branche):
            errors.append(f"{path}: branche {data.get('branche')!r} passt nicht zu {branche}")
        if data.get("date") not in (None, date):
            errors.append(f"{path}: date {data.get('date')!r} passt nicht zu {date}")
    else:
        return [f"{path}: JSON muss Objekt oder Liste sein"]
    if not isinstance(entries, list):
        return errors + [f"{path}: Feld 'eintraege' fehlt oder ist keine Liste"]
    if len(entries) > 8:
        errors.append(f"{path}: mehr als 8 Einträge ({len(entries)})")
    seen = set()
    for i, e in enumerate(entries):
        w = f"{path}#{i}"
        if not isinstance(e, dict):
            errors.append(f"{w}: Eintrag ist kein Objekt")
            continue
        for k in REQUIRED:
            if k not in e:
                errors.append(f"{w}: Pflichtfeld {k} fehlt")
        extra = set(e) - set(REQUIRED)
        if extra:
            errors.append(f"{w}: unbekannte Felder {sorted(extra)}")
        eid = e.get("id")
        if not isinstance(eid, str) or not re.fullmatch(r"[a-z0-9-]+", eid or ""):
            errors.append(f"{w}: id ungültig ({eid!r})")
        elif eid in seen:
            errors.append(f"{w}: doppelte id {eid}")
        seen.add(eid)
        for k in ("title_de", "title_en", "source"):
            v = e.get(k)
            if not isinstance(v, str) or not v.strip():
                errors.append(f"{w}: {k} fehlt oder leer")
            elif len(v) > 200:
                errors.append(f"{w}: {k} zu lang ({len(v)})")
        for k in ("text_de", "text_en"):
            v = e.get(k)
            if not isinstance(v, str) or not v.strip():
                errors.append(f"{w}: {k} fehlt oder leer")
                continue
            if len(v) > 450:
                errors.append(f"{w}: {k} zu lang ({len(v)} Zeichen, max. 450)")
            if sentences(v) > 2:
                errors.append(f"{w}: {k} hat mehr als 2 Sätze")
        for zg in ZIELGRUPPEN:
            for lang in ("de", "en"):
                k = f"{zg}_{lang}"
                v = e.get(k)
                if not isinstance(v, str) or not v.strip():
                    errors.append(f"{w}: {k} fehlt oder leer")
                    continue
                if "\n" in v:
                    errors.append(f"{w}: {k} muss eine Zeile sein")
                if len(v) > 240:
                    errors.append(f"{w}: {k} zu lang ({len(v)} Zeichen, max. 240)")
        for k, v in e.items():
            if isinstance(v, str) and k not in ("url",):
                if AD_WORDS.search(v):
                    errors.append(f"{w}: Werbe-/Sponsored-Hinweis in {k}")
                if URL_IN_TEXT.search(v):
                    errors.append(f"{w}: URL im Textfeld {k} (Links nur im Feld url)")
        check_url(e.get("url"), w, errors)
        pub = e.get("published")
        if pub:
            try:
                dt.datetime.fromisoformat(str(pub).replace("Z", "+00:00"))
            except ValueError:
                errors.append(f"{w}: published ist kein ISO-Zeitstempel ({pub!r})")
        nodes = e.get("nodes")
        if not isinstance(nodes, list) or not nodes:
            errors.append(f"{w}: nodes muss eine nicht leere Liste sein")
        else:
            if len(nodes) > 5:
                errors.append(f"{w}: mehr als 5 Knoten")
            for n in nodes:
                if n not in ids_de:
                    errors.append(f"{w}: Knoten {n!r} fehlt in data.json")
                elif n not in ids_en:
                    errors.append(f"{w}: Knoten {n!r} fehlt in data-en.json")
        zg = e.get("zielgruppen")
        if not isinstance(zg, list) or not zg or any(z not in ZIELGRUPPEN for z in zg):
            errors.append(f"{w}: zielgruppen muss nicht leere Liste aus {ZIELGRUPPEN} sein")
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--date", required=True)
    ap.add_argument("--branche", choices=BRANCHEN)
    args = ap.parse_args()
    ids_de = {n["id"] for n in json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))}
    ids_en = {n["id"] for n in json.load(open(os.path.join(ROOT, "data-en.json"), encoding="utf-8"))}
    errors = []
    ok = 0
    for b in ([args.branche] if args.branche else BRANCHEN):
        path = os.path.join(ROOT, "zeitung", "branchen", b, f"{args.date}.json")
        if not os.path.exists(path):
            errors.append(f"zeitung/branchen/{b}/{args.date}.json fehlt")
            continue
        errs = validate_file(path, b, args.date, ids_de, ids_en)
        if errs:
            errors.extend(errs)
        else:
            n = json.load(open(path, encoding="utf-8"))
            n = n if isinstance(n, list) else n.get("eintraege", [])
            print(f"{b}: OK ({len(n)} Einträge)")
            ok += 1
    for e in errors:
        print("FEHLER:", e)
    if errors:
        sys.exit(1)
    print(f"validate: {ok} Datei(en) gültig")


if __name__ == "__main__":
    main()
