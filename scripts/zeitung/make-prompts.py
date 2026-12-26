#!/usr/bin/env python3
"""Gibt für jede Branche den fertigen Prompt (zeitung/config/prompt-branche.md) mit den
Kandidaten aus zeitung/inbox/<datum>.json aus. So muss der tägliche Lauf den Prompt nicht
selbst zusammensetzen. Schreibt zeitung/inbox/prompt-<branche>-<datum>.md.

Aufruf: python3 scripts/zeitung/make-prompts.py --date JJJJ-MM-TT
"""
import argparse
import datetime as dt
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=dt.date.today().isoformat())
    args = ap.parse_args()
    cfg = json.load(open(os.path.join(ROOT, "zeitung/config/branchen.json"), encoding="utf-8"))
    tpl = open(os.path.join(ROOT, "zeitung/config/prompt-branche.md"), encoding="utf-8").read()
    inbox = json.load(open(os.path.join(ROOT, f"zeitung/inbox/{args.date}.json"), encoding="utf-8"))
    nodes = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
    for b, bc in cfg["branchen"].items():
        tags = set(bc.get("knoten_tags") or [])
        allowed = sorted({n["id"] for n in nodes if tags & set(n.get("tags") or [])}
                         | {i for lst in (bc.get("einordnung") or {}).values() for i in lst}
                         | set(bc.get("standard_knoten") or []))
        cands = inbox.get("branchen", {}).get(b, [])
        slim = [{k: c.get(k) for k in ("id", "title", "lang", "source", "published", "url", "zielgruppen", "nodes")} for c in cands]
        text = (tpl.replace("{BRANCHE}", b).replace("{DATUM}", args.date)
                .replace("{ERLAUBTE_KNOTEN}", ", ".join(allowed))
                .replace("{KANDIDATEN_JSON}", json.dumps(slim, ensure_ascii=False, indent=1)))
        out = os.path.join(ROOT, f"zeitung/inbox/prompt-{b}-{args.date}.md")
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"{b}: {len(cands)} Kandidaten -> zeitung/inbox/prompt-{b}-{args.date}.md")


if __name__ == "__main__":
    main()
