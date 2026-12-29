#!/usr/bin/env python3
"""Generate a conservative, read-only duplicate-candidate report from data.json."""
import datetime
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[1]
nodes = json.loads((root / "data.json").read_text(encoding="utf-8"))
groups = defaultdict(list)

def key(title):
    value = unicodedata.normalize("NFKD", title.casefold().replace("ß", "ss"))
    value = "".join(c for c in value if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", value).strip()

for node in nodes:
    if node.get("title"):
        groups[key(node["title"])].append(node)
candidates = [v for _, v in sorted(groups.items()) if len(v) > 1]
lines = [
    "# Dubletten-Prüfbericht – Proxenos X",
    "",
    f"Stand: {datetime.date.today():%d.%m.%Y} · {len(nodes)} Knoten · {len(candidates)} Kandidatengruppen.",
    "",
    "Die Liste vergleicht normalisierte Titel (Groß-/Kleinschreibung, Akzente und Satzzeichen). "
    "Sie ist keine Identitätsprüfung und ist nicht vollständig. Gleiche Namen können verschiedene Personen bezeichnen.",
    "Keine Knoten wurden zusammengeführt oder gelöscht. Vor einer Entscheidung Quellen, URLs und Inhalte prüfen; "
    "bei Zusammenführung alte URLs dauerhaft weiterleiten und DE/EN, Verweise und Sitemap abgleichen.",
    "",
]
for group in candidates:
    lines.append("## " + group[0]["title"])
    lines.append("")
    for node in group:
        lines.append(f'- [{node["id"]}](https://x.interaktivierung.net/k/{node["id"]}) – {node.get("desc", "").replace(chr(10), " ")}')
    lines.append("")
output = root / "docs" / "DUBLETTEN-PRUEFBERICHT.md"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text("\n".join(lines), encoding="utf-8")
print(f"{len(candidates)} candidate groups; wrote {output.relative_to(root)}")
