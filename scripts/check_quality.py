#!/usr/bin/env python3
"""Offline publication checks for data, generated pages, sitemap and campaign links."""
import datetime
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://x.interaktivierung.net"
errors = []
warnings = []

def fail(message):
    errors.append(message)

class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = []
        self.alternates = {}
        self.ld = []
        self.reading_ld = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href"))
        if tag == "link" and a.get("rel") == "alternate" and a.get("hreflang"):
            self.alternates[a["hreflang"]] = a.get("href")
        if tag == "script" and a.get("type") == "application/ld+json":
            self.reading_ld = True
    def handle_data(self, data):
        if self.reading_ld:
            self.ld.append(data)
    def handle_endtag(self, tag):
        if tag == "script":
            self.reading_ld = False

datasets = {}
for lang, filename in (("de","data.json"),("en","data-en.json")):
    data = json.loads((ROOT / filename).read_text(encoding="utf-8"))
    ids = [n.get("id") for n in data]
    if len(ids) != len(set(ids)) or any(not isinstance(i,str) or not re.fullmatch(r"[A-Za-z0-9._-]+",i) for i in ids):
        fail(f"{filename}: duplicate or unsafe ID")
    datasets[lang] = {n["id"]:n for n in data}
if set(datasets["de"]) != set(datasets["en"]):
    fail("DE and EN IDs differ")
ids = set(datasets["de"])

for lang, data in datasets.items():
    for nid, node in data.items():
        if not node.get("title") or not node.get("desc"):
            fail(f"{lang}/{nid}: title or description missing")
        for field in ("related","relationship_labels"):
            if not set(node.get(field, [])) <= ids:
                fail(f"{lang}/{nid}: unknown {field} target")
        if not set(node.get("relationship_labels", {})) <= set(node.get("related", [])):
            fail(f"{lang}/{nid}: label without explicit relationship")
        for field in ("url","x","same_as"):
            if node.get(field) and urlparse(node[field]).scheme not in ("http","https"):
                fail(f"{lang}/{nid}: invalid {field} URL")
        checked = node.get("source_checked_at")
        if checked:
            try:
                if datetime.date.fromisoformat(checked) > datetime.date.today():
                    fail(f"{lang}/{nid}: source check date is in the future")
            except ValueError:
                fail(f"{lang}/{nid}: invalid source check date")
            if not (node.get("url") or node.get("x")):
                fail(f"{lang}/{nid}: check date without source")
        path = ROOT / ("k" if lang == "de" else "en/k") / (nid + ".html")
        if not path.exists():
            fail(f"{path.relative_to(ROOT)}: missing")
            continue
        parser = Head()
        parser.feed(path.read_text(encoding="utf-8"))
        url = f"{BASE}/{'k' if lang == 'de' else 'en/k'}/{nid}"
        if parser.canonical != [url] or parser.alternates.get("de") != f"{BASE}/k/{nid}" or parser.alternates.get("en") != f"{BASE}/en/k/{nid}":
            fail(f"{lang}/{nid}: canonical/hreflang mismatch")
        try:
            ld = json.loads("".join(parser.ld))
            entity = ld.get("mainEntity", {})
            if "sameAs" in entity and entity["sameAs"] != node.get("same_as"):
                fail(f"{lang}/{nid}: unverified sameAs")
        except (ValueError, AttributeError):
            fail(f"{lang}/{nid}: invalid JSON-LD")

sitemap = ET.parse(ROOT / "sitemap.xml").getroot()
ns = {"s":"http://www.sitemaps.org/schemas/sitemap/0.9"}
locs = [x.text for x in sitemap.findall("s:url/s:loc", ns)]
if len(locs) != len(set(locs)):
    fail("sitemap: duplicate URLs")
for path in ["/archiv","/en/archiv"] + [f"/{prefix}/{nid}" for prefix in ("k","en/k") for nid in ids]:
    if BASE + path not in locs:
        fail(f"sitemap missing {path}")
for lang, path in (("de",ROOT/"archiv/index.html"),("en",ROOT/"en/archiv/index.html")):
    p = Head()
    html_text = path.read_text(encoding="utf-8")
    p.feed(html_text)
    expected = BASE + ("/archiv" if lang == "de" else "/en/archiv")
    if p.canonical != [expected] or p.alternates.get("de") != BASE+"/archiv" or p.alternates.get("en") != BASE+"/en/archiv":
        fail(f"{lang} archive: canonical/hreflang mismatch")
    if 'class="archive-day"' not in html_text:
        fail(f"{lang} archive: entries are not grouped by date")

archive_path = ROOT/"zeitung/archiv.json"
if not archive_path.exists():
    fail("zeitung/archiv.json: missing")
else:
    archive = json.loads(archive_path.read_text(encoding="utf-8"))
    if not isinstance(archive, list) or not archive:
        fail("zeitung/archiv.json: expected a non-empty list")
    else:
        seen = set()
        for item in archive:
            key = ((item.get("title_de") or "").strip(), (item.get("source") or "").strip(), (item.get("date") or "")[:10])
            if key in seen:
                fail(f"zeitung/archiv.json: duplicate {key[0]}")
            seen.add(key)
            for field in ("url", "post_url"):
                url = item.get(field) or ""
                if url and any(key.lower().startswith("utm_") for key in parse_qs(urlparse(url).query)):
                    fail(f"zeitung/archiv.json: tracking parameter in {item.get('id')}")

for lang, path, href, label in (
    ("de", "index.html", "/archiv", "Ältere Nachrichten / Archiv"),
    ("en", "en.html", "/en/archiv", "Older news / Archive"),
    ("en", "en/index.html", "/en/archiv", "Older news / Archive"),
):
    content = (ROOT/path).read_text(encoding="utf-8")
    box = content.split("<!-- news-des-tages:start -->", 1)[-1].split("<!-- news-des-tages:end -->", 1)[0]
    if f'href="{href}"' not in box or label not in box:
        fail(f"{path}: news box missing archive link")

paper_indexes = [
    ROOT/"zeitung/energie/index.html",
    ROOT/"zeitung/telko/index.html",
    ROOT/"zeitung/versicherung/index.html",
    ROOT/"en/zeitung/energy/index.html",
    ROOT/"en/zeitung/telecom/index.html",
    ROOT/"en/zeitung/insurance/index.html",
]
papers_present = all(p.exists() for p in paper_indexes)
start = "2027-01-01"
try:
    start = json.loads((ROOT/"zeitung/config/branchen.json").read_text(encoding="utf-8")).get("start") or start
except (OSError, ValueError):
    pass
today = datetime.date.today().isoformat()
try:
    from zoneinfo import ZoneInfo
    today = datetime.datetime.now(ZoneInfo("Europe/Berlin")).date().isoformat()
except Exception:
    pass
papers_live = papers_present and today >= start
paper_links = {
    "de": [("Branchenzeitungen", "/zeitung/energie", "/zeitung/telko", "/zeitung/versicherung")],
    "en": [("Industry newspapers", "/en/zeitung/energy", "/en/zeitung/telecom", "/en/zeitung/insurance")],
}
for lang, path in (("de", "index.html"), ("en", "en.html"), ("en", "en/index.html")):
    content = (ROOT/path).read_text(encoding="utf-8")
    box = content.split("<!-- news-des-tages:start -->", 1)[-1].split("<!-- news-des-tages:end -->", 1)[0]
    title, *hrefs = paper_links[lang][0]
    has_block = title in box and all(f'href="{h}"' in box for h in hrefs)
    if papers_live and not has_block:
        fail(f"{path}: news box missing industry newspaper links")
    if not papers_live and (title in box or any(f'href="{h}"' in box for h in hrefs)):
        fail(f"{path}: industry newspaper links must stay hidden until the newspapers are live")

for path in ("index.html","en.html","en/index.html","k/marc-benioff.html","en/k/marc-benioff.html","archiv/index.html","en/archiv/index.html"):
    content = (ROOT/path).read_text(encoding="utf-8")
    links = re.findall(r'href="(https://www\.proxenos\.com/berater\?[^"]+)"', content)
    if len(links) != 1:
        fail(f"{path}: missing or duplicate advisor campaign link")
    else:
        from html import unescape
        params = parse_qs(urlparse(unescape(links[0])).query)
        for key in ("utm_source","utm_medium","utm_campaign","utm_content"):
            if not params.get(key):
                fail(f"{path}: missing {key}")
        if "archiv/index.html" in path and params.get("utm_content") != ["archiv"]:
            fail(f"{path}: archive campaign content value incorrect")

context = json.loads((ROOT/"zeitung/aktueller-kontext.json").read_text(encoding="utf-8"))
missing = sum(not (n.get("url") or n.get("post_url")) for n in context)
if missing:
    warnings.append(f"{missing} historical context records lack a direct source; archive marks them for review")
unchecked = sum(not n.get("source_checked_at") for n in datasets["de"].values())
if unchecked:
    warnings.append(f"{unchecked} nodes have no documented source-check date")
print(f"Checked {len(ids)} bilingual nodes, sitemap, archive and campaign links.")
for message in warnings:
    print("WARNING:", message)
for message in errors:
    print("ERROR:", message)
sys.exit(1 if errors else 0)
