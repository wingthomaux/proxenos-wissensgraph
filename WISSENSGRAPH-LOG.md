# Wissensgraph-Log – x.interaktivierung.net

Fortschrittslog der täglichen Erweiterung des öffentlichen Wissensgraphs x.interaktivierung.net und der verknüpften Portale. Neueste Einträge oben.

## 2026-12-25 – Erster Erweiterungsschub

### Bestand vorher
- data.json: 216 Knoten (DE), data-en.json: 204 Knoten (EN).

### Hinzugefügt (DE und EN, gleiche IDs)
- Medien: **CNBC** (`cnbc`) – eigener Knoten für den US-Wirtschaftssender und CNBC.com. CNBC DACH bleibt als eigener Knoten bestehen.
- Themen: **Daniel Kahneman** (`daniel-kahneman`, Schnelles Denken, langsames Denken), **Nassim Nicholas Taleb** (`nassim-nicholas-taleb`, Der Schwarze Schwan / Antifragilität), **Peter F. Drucker** (`peter-drucker`), **Systemdenken (Peter Senge)** (`systemdenken-peter-senge`, Die fünfte Disziplin). Links auf Wikipedia (DE bzw. EN).
- Bereits vorhanden und daher nicht neu angelegt: Handelsblatt, WirtschaftsWoche, Capital, Manager Magazin, Börsen-Zeitung, FAZ Wirtschaft. Ihre Beschreibungen sind ausreichend, keine Änderung.

### Reparaturen
- data-en.json: die 12 fehlenden Knoten ergänzt (interaktivierung-welt, b2b-adgen-framework, smarttech-katalog, soofi, denny-vrandecic, jordanbad, lucius-pablo-france, zukunft-medien-werbung, marc-laplante, ajay-subherwal, devon-wellbrock, jenny-gustafson).
- data-en.json: 5 CNBC-Themenknoten ohne Tags getaggt (premium-business-medien, daten-tools-entscheider, events-executive-netzwerke, branded-content-b2b, cnbc-alpha-tools); deren leere `url` auf die Ziele der DE-Fassung gesetzt.
- data-en.json: deutsche Tags in die englischen Entsprechungen übersetzt (Thema→Topic, Wissen→Knowledge, Jahresauswahl→YearSelection, Medien→Media, Männer→Men, Frauen→Women, Energie→Energy, Technologie→Technology, Versorger→Utilities, Politik→Politics, Wissenschaft→Science, Klima→Climate, Gesundheit→Health, Natur→Nature, Biodiversität→Biodiversity, Unternehmen→Company, Mobilität→Mobility, Akademie→Academy). Eigennamen/Regionsbezeichnungen (DACH, Deutschland, Bayern, Nürnberg, Interaktivierung) und KI bleiben unverändert.
- data-en.json in die Reihenfolge von data.json gebracht. Stand danach: 221 Knoten in beiden Dateien, identische IDs.
- sitemap.xml (x): Ziel-URLs auf die finalen Adressen umgestellt (/, /en, /stack, /en/stack statt Weiterleitungen), lastmod 2026-12-25 ergänzt.
- maenner-leseraum dist/sitemap.xml: 11 fehlende Profil-URLs ergänzt (marc-laplante, ajay-subherwal, chris-modzelewski, rusmir-nefic, alexander-schuetz, benjamin-lakatos, martin-fleischhacker, michael-radner, tim-hoefinghoff, filip-komnenovic, horst-von-buttlar).

### Bewusst nicht geändert
- 25 Knoten ohne Gruppe auf der Startseite (23 Personen sowie skydance-corp und oracle-cloud): Die Personengruppe filtert nur auf den Tag „Jahresauswahl“ bzw. „YearSelection“. Diesen Tag zu setzen würde Knoten, die nicht zur Jahresauswahl gehören, unter „Personen · Jahresauswahl“ einordnen. Sauberer ist eine Anpassung der Gruppierung im Seitencode (Filter auf „Person“), die hier nicht vorgenommen wurde.
- Dubletten nicht zusammengeführt. frauen-welten-leseraum nicht angefasst. Keine eigenen Knotenseiten auf x angelegt.

### Als Nächstes geplant
1. Profile ohne x-Knoten aufnehmen: Chris Modzelewski (live auf maenner) und Robyn Tas (frauen-Repo).
2. Fehlende Profilseite Denny Vrandečić (Knoten verlinkt nur auf die maenner-Startseite).
3. Internationale Premium-Medien: The Economist, Financial Times, Wall Street Journal, Forbes, Harvard Business Review.
4. Entscheider-/Redaktionsprofile der Business-Medien (Manager Magazin, Börsen-Zeitung, Capital, FAZ, Spiegel, Zeit).
5. Lean vertiefen: Kaizen, Kanban, Just-in-time, Ohno/Deming als eigene Knoten.
6. Systemdenken vertiefen: Donella Meadows, Kybernetik.
7. Thematische Knoten, die nur auf Portal-Startseiten zeigen, mit konkretem Ziel versehen; Länder/Städte auf vorhandene Länderseiten des Europa-Portals.
8. Energie-Knoten untereinander thematisch verbinden (Beschreibungen), Link Bundesnetzagentur korrigieren.
9. Generische Beschreibungen („Ergänzender Knoten aus Projekt- und Weltwissen.“ usw.) konkretisieren.
10. Dubletten bereinigen (nur nach Freigabe).

### Offene Fragen
- Sollen auf x eigene Knotenseiten entstehen (z. B. /k/<id>/ nach dem Vorbild von wissen.b2badgen.com), damit Knoten indexierbar werden und in die Sitemap kommen? stack.html beschreibt x bisher als reinen Einstiegspunkt.
- frauen.interaktivierung.net liefert seit dem 23.12. committete Profile nicht aus (mehrere Profil-Links aus x und aus maenner-Profilen laufen auf 404). Ursache prüfen.
- Sollen die 25 gruppenlosen Knoten über eine Code-Anpassung der Gruppierung (Filter „Person“ statt nur „Jahresauswahl“) sichtbar werden?
