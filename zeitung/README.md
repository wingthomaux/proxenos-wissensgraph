# Branchenzeitungen Energie, Telekommunikation, Versicherung

Tägliche Branchenzeitungen auf x.interaktivierung.net, Start **1.1.2027**. Drei Branchen × drei Zielgruppen × zwei Sprachen = 18 Ausgabenseiten, dazu je Branche eine Übersicht und Tagesarchive.

| Branche | DE | EN | Zielgruppen DE | Zielgruppen EN |
|---|---|---|---|---|
| Energie | /zeitung/energie | /en/zeitung/energy | kunden, mittler, marken | customers, advisors, brands |
| Telekommunikation | /zeitung/telko | /en/zeitung/telecom | kunden, mittler, marken | customers, advisors, brands |
| Versicherung | /zeitung/versicherung | /en/zeitung/insurance | kunden, mittler, marken | customers, advisors, brands |

Archive: `/zeitung/<branche>/archiv/<JJJJ-MM-TT>` und `/en/zeitung/<branche-en>/archiv/<JJJJ-MM-TT>`.

## Prinzip: token-sparend

Python erledigt Sammeln, Filtern, Deduplizieren, Zuordnung und Rendern ohne Modell. Das Modell schreibt nur die Kurztexte, **ein Aufruf pro Branche und Tag** (3 pro Tag). Die sechs Ansichten je Branche entstehen daraus per Vorlage.

## Dateien

- `zeitung/config/branchen.json` – Suchen, Stichwortlisten, Zielgruppen-Stichworte, Ausschlüsse, Einordnungskästen, Startdatum.
- `zeitung/config/prompt-branche.md` – kompakter Prompt für den einen Modellaufruf je Branche.
- `scripts/zeitung/collect.py` – Google-News-RSS (DE/EN) → `zeitung/inbox/<datum>.json`.
- `scripts/zeitung/make-prompts.py` – setzt die drei fertigen Prompts zusammen → `zeitung/inbox/prompt-<branche>-<datum>.md`.
- `scripts/zeitung/validate.py` – prüft `zeitung/branchen/<branche>/<datum>.json`.
- `scripts/zeitung/render.py` – erzeugt HTML und pflegt die Sitemap.
- `scripts/zeitung/run-daily.sh` – Einstieg: `collect`, `prompt`, `build`.
- `zeitung/state/seen.json` – Hashes bereits verwendeter Schlagzeilen (Bereinigung nach 30 Tagen).
- `zeitung/branchen/<branche>/<datum>.json` – Tagesinhalt je Branche (Quelle für Rendering und Archiv).
- `zeitung/aktueller-kontext.json` – bestehender Kontext (Google News, X-Kontext); passende Einträge erscheinen in der Seitenleiste.
- `zeitung/archiv.json` – dauerhaftes Archiv aller veröffentlichten Kontext-Einträge. Die Seiten `/archiv` und `/en/archiv` werden daraus erzeugt.

`zeitung/inbox/` und `zeitung/_preview/` sind per `.gitignore` ausgeschlossen.

## Tagesablauf ab 1.1.2027

1. `bash scripts/zeitung/run-daily.sh collect <datum>`
   Holt die RSS-Suchen, behält nur Titel, kurzen Quellennamen, Zeit und bereinigten Link (Startseite der Quelle; Google-Redirects werden nicht übernommen), filtert per Stichwortliste, entfernt Dubletten und bereits verwendete Meldungen, ordnet Zielgruppen und Knoten zu und schreibt höchstens 8 Kandidaten je Branche.
2. `bash scripts/zeitung/run-daily.sh prompt <datum>`
   Danach für jede Branche **einen** Modellaufruf mit dem Inhalt von `zeitung/inbox/prompt-<branche>-<datum>.md`. Die JSON-Antwort unverändert speichern als `zeitung/branchen/<branche>/<datum>.json`. Ist eine Kandidatenliste leer, `{"date":"<datum>","branche":"<branche>","eintraege":[]}` speichern.
3. `bash scripts/zeitung/run-daily.sh build <datum>`
   Validiert die drei Dateien, rendert alle Seiten und aktualisiert die Sitemap. Bei Validierungsfehlern die genannte Datei korrigieren und Schritt 3 wiederholen.
4. Committen und pushen: `zeitung/branchen/`, `zeitung/state/seen.json`, `zeitung/`, `en/zeitung/`, `sitemap.xml` sowie die Startseiten `index.html`, `en.html` und `en/index.html`. Der Push auf `main` löst das Vercel-Deployment aus. Vor dem 1.1.2027 entstehen nur Vorschauseiten in `zeitung/_preview/` (noindex, nicht in der Sitemap, nicht committen).

## Regeln

- Nur öffentliche Signale: Titel, Quellenname, Zeit. Keine Volltexte.
- Eigene kurze Sätze, keine kopierten Artikeltexte.
- Keine Werbung, kein Sponsored Content, keine Tracking-Links.
- Nur öffentliche thematische Inhalte.

## Startseiten-Block „Branchenzeitungen“

Die Startseiten DE (`/`) und EN (`/en`) zeigen im Nachrichtenbereich einen kompakten Block mit Links auf die drei Übersichten:

| Block | DE | EN |
|---|---|---|
| Titel | Branchenzeitungen | Industry newspapers |
| Energie / Energy | `/zeitung/energie` | `/en/zeitung/energy` |
| Telekommunikation / Telecommunications | `/zeitung/telko` | `/en/zeitung/telecom` |
| Versicherungen / Insurance | `/zeitung/versicherung` | `/en/zeitung/insurance` |

Der Block wird zur Build-Zeit gesetzt (`scripts/build-nodes.py`, Ausgabe in den Nachrichtenboxen). Er steht direkt unter der Überschrift „News des Tages“ bzw. „News of the Day“, vor der ersten Meldung. Er erscheint nur, wenn alle sechs Übersichtsseiten vorhanden sind **und** das Datum in Europe/Berlin mindestens dem Starttag `2027-01-01` entspricht. Fehlt eine Seite oder liegt das Datum davor, bleiben die Startseiten ohne diese Links. So kann der Stand vor dem 1.1.2027 veröffentlicht werden, ohne tote Links zu erzeugen.

`scripts/zeitung/run-daily.sh build` schreibt ab dem Starttag die Zeitungsseiten und aktualisiert danach die Startseiten mit `python3 scripts/build-nodes.py --news-only`. Der erste Lauf am 1.1.2027 (Routine gegen 06:30) muss die genannten Dateien committen und pushen. Vercel baut die Site neu; der Build ruft `scripts/zeitung/vercel-build.py` auf und setzt den Block erneut anhand der vorhandenen Übersichtsseiten. Ohne diesen Push bleiben die Startseiten unverändert, weil die Zeitungs-HTML-Dateien sonst nicht im Deployment liegen.

Manuell nur die Boxen aktualisieren: `python3 scripts/build-nodes.py --news-only`. `ZEITUNG_HOME_LINKS=0` blendet den Block aus, `ZEITUNG_HOME_LINKS=1` blendet ihn ein, sofern die Übersichtsseiten existieren.

## Branchenlinks auf Knoten-, Übersichts- und Archivseiten

`scripts/build-nodes.py` setzt auf passenden Knotenseiten (DE/EN) einen kleinen Link zur jeweiligen Branchenzeitung. Grundlage sind die Tags `Energie`/`Energy`, `Versorger`/`Utilities`, `Telekommunikation`/`Telecommunications` und `Versicherung`/`Insurance` sowie die expliziten Ergänzungen und Ausnahmen in `PAPER_EXTRA` und `PAPER_EXCLUDE`. Die Stack-Seiten bleiben ohne Zeitungslinks. `/k`, `/en/k`, `/archiv` und `/en/archiv` verlinken alle drei Branchen. Es gilt dieselbe Freigabe wie für den Startseiten-Block; die Zeitungsseiten selbst verlinken sich bereits gegenseitig.

## Vorschau vor dem Start

Vercel-Preview-Deployments (`VERCEL_ENV=preview`) führen `scripts/zeitung/vercel-build.py` aus. Das Skript erzeugt mit `python3 scripts/zeitung/render.py --date 2027-01-01 --preview-publish` Beispielseiten unter den späteren URLs (noindex, ohne Sitemap, ohne Einträge in `zeitung/branchen/`) und setzt `ZEITUNG_HOME_LINKS=1`, damit der Block auf den Preview-Startseiten sichtbar ist. Diese HTML-Dateien entstehen nur im Preview-Build und werden nicht committed. Produktion und `main` bleiben davon unberührt.

Lokal denselben Stand erzeugen, ohne zu committen:

```
python3 scripts/zeitung/render.py --date 2027-01-01 --preview-publish
ZEITUNG_HOME_LINKS=1 python3 scripts/build-nodes.py --news-only
```

Die erzeugten Ordner `zeitung/energie/`, `zeitung/telko/`, `zeitung/versicherung/` und `en/zeitung/` danach wieder entfernen, solange der Starttag nicht erreicht ist. `zeitung/branchen/` und `zeitung/state/seen.json` dabei nicht anfassen.

## Darstellung

- Zielgruppenseiten sortieren nach Zielgruppen-Zuordnung und Zielgruppen-Score, zeigen den passenden Kasten („Was heißt das für Sie“, „Für Berater“, „Für Marken“) und einen festen Einordnungskasten mit Graph-Knoten.
- Hat eine Kombination aus Branche und Zielgruppe in den letzten 7 Tagen weniger als 2 passende Meldungen, zeigt die Seite den Wochenüberblick der Branche.
- `scripts/build-nodes.py` erzeugt die Sitemap neu; danach `python3 scripts/zeitung/render.py --sitemap-only` ausführen, damit die Zeitungs-URLs erhalten bleiben.

## Nachrichtenarchiv der Startseite

Die Nachrichtenbox zeigt nur die neuesten Einträge. Ältere Einträge bleiben unter `/archiv` und `/en/archiv` erreichbar, gruppiert nach Datum.

Nach jeder Aktualisierung von `zeitung/aktueller-kontext.json`:

1. `python3 scripts/build_archive.py`
   Übernimmt neue und korrigierte Einträge nach `zeitung/archiv.json` und schreibt die Archivseiten neu. Einträge, die nicht mehr in der Kontext-Datei stehen, bleiben im Archiv.
2. `python3 scripts/build-nodes.py --lastmod JJJJ-MM-TT`
   Aktualisiert die Nachrichtenboxen, ruft das Archivskript erneut auf und schreibt die Sitemap.

Einträge nicht aus `zeitung/archiv.json` löschen, nur weil sie aus der Startseiten-Box oder aus `aktueller-kontext.json` fallen. `python3 scripts/build_archive.py --from-history` ergänzt Fassungen aus der Git-Historie, falls eine ältere Meldung fehlt.

Gespeichert werden Titel, eigene Kurzfassung, kurzer Quellenname, Zeit, veröffentlichter Link ohne Tracking-Parameter und die zugehörigen Knoten. `zeitung/state/seen.json` und `zeitung/branchen/` gehören nicht zu diesem Archiv.
