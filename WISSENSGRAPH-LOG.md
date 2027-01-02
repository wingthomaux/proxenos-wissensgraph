# Wissensgraph-Log – x.interaktivierung.net

Fortschrittslog der täglichen Erweiterung des öffentlichen Wissensgraphs x.interaktivierung.net und der verknüpften Portale. Neueste Einträge oben.

## 2027-01-02 – Tagesaktualisierung und Sprachparität

- Drei neue Tagesausgaben: Energie, Telekommunikation und Versicherung mit jeweils vier selbst formulierten, quellenverlinkten Meldungen; sechs Übersichtsseiten, 18 Zielgruppenseiten und sechs neue Tagesarchive (DE/EN). Der Google-News-RSS-Abruf war nicht erreichbar (HTTP 503, weiterer Sammellauf ohne rechtzeitiges Ergebnis); daher einmaliger redaktioneller Ersatzlauf aus öffentlich datierten Quellen. Keine RSS-Kandidaten oder Veröffentlichungsuhrzeiten erfunden.
- Sieben aktuelle Kontextmeldungen ergänzt, u. a. zur digitalen Brieftasche, Los 2 der EU-KI-Gigafactories, Stromsteuer und Pflege. Alle 52 vorherigen Archiveinträge und die Original-JSONs der Erstausgaben vom 1. Januar erhalten; Kontextarchiv jetzt 59 Einträge.
- Der vorherige Quellstand enthielt zwölf nur auf DE vorhandene Personenknoten aus dem Frauen-Leseraum. Die fehlenden EN-Gegenstücke wurden anhand ihrer vorhandenen Beschreibungen ergänzt, mit unverändertem ID-, Quellen- und Prüfstand. Alle Knoten-IDs bleiben bestehen; mögliche historische Namensdubletten werden nicht zusammengeführt.
- Date-only-Quellenangaben werden ohne erfundene Uhrzeit gerendert. Knotenseiten, Übersichten, Archive und Sitemap mit den vorhandenen Generatoren neu gebaut; 523 Knoten je Sprache, 1.090 Sitemap-URLs. Qualitätsprüfung und Suchtests bestanden. Neun bestehende Kontextmeldungen ohne Direktlink und 27 Knoten ohne Prüfdaten bleiben als historische Prüfhinweise erhalten.

## 2026-12-31 – Letzter Routinentag: Chefredaktionen, Sokrates, Systemdynamik, Lean & konkretere Ortsknoten

Nachgeholt am 31.12.2026, da der geplante Morgenlauf wegen fehlendem Kontingent ausgefallen war.

### Hinzugefügt (DE und EN, gleiche IDs)
- 7 neue Knoten: `helge-fuhst` (Chefredakteur der WELT-Gruppe seit 2026), `georg-meck` und `franziska-reich` (Chefredaktion Focus, seit Herbst 2026 Teil der vierköpfigen Gesamtleitung „Focus One“), `emma-tucker` (Chefredakteurin des Wall Street Journal seit Februar 2023), `sokrates`, `bestaende-und-fluesse` (Systemdynamik) und `just-in-time`. Funktionen der Redaktionsleitungen per Websuche (Wikipedia, Verlagsmitteilungen, Medienberichte) auf den Stand Dezember 2026 geprüft. Jan Philipp Burgard wurde bewusst nicht als WELT-Chefredakteur aufgenommen, da er die Funktion Anfang 2026 abgegeben hat.
- Rückverweise (`related`) von `welt`, `axel-springer`, `focus`, `wall-street-journal`, `platon`, `aristoteles`, `donella-meadows`, `hebelpunkte-meadows`, `jidoka`, `lean-kaizen-ohno` und `toyota-prinzip` auf die neuen Knoten.

### Qualitätsverbesserungen
- Dünne Ortsknoten konkretisiert: `place-schweinfurt`, `place-sines`, `place-mora-la-nova`, `place-maritsa`, `place-berlin`, `place-luxembourg`.
- `topic-eurohpc` konkretisiert.
- Dünne Personenprofile des Männer-Portals konkretisiert (Angaben aus den öffentlichen Profilseiten): `person-tim-latimer`, `person-lucas-chancel`, `person-antonio-guterres`, `person-benedict-cumberbatch`, `person-michael-osterholm`.
- Generische Beschreibungen ersetzt: `extra-9` (Schwarz-Gruppe), `extra-10` (Ionos), `extra-11` (Hochtief), `extra-15` (Start Campus).
- Keine Knoten gelöscht. Dubletten aus `docs/DUBLETTEN-PRUEFBERICHT.md` nicht zusammengeführt, da dafür dauerhafte Weiterleitungen für DE und EN nötig wären.
- Männer-Portal, Frauen-Portal und wissen-b2badgen-archiv unverändert.
- Knotenseiten, Übersichten, Nachrichtenboxen, Archiv und Sitemap mit `python3 scripts/build-nodes.py --lastmod 2026-12-31` neu erzeugt.
- Bestand vorher: 504 Knoten. Bestand nachher: 511 Knoten (DE und EN). Sitemap: 1.030 URLs.

### Aktueller Kontext (`zeitung/aktueller-kontext.json`, getrennt vom Graph)
- **Google News („Aktueller Kontext“):** 8 neue Einträge (n-tv, NDR, Süddeutsche Zeitung, WirtschaftsWoche, stern, The Hill, CNBC) zu Börse, Zinsen, Energiepreisen 2027, Inflation, Firmenpleiten, Elektroautos und Chinas Industrie. Ohne Direktlink, da die Google-News-Weiterleitungen nicht auf Verlags-URLs aufgelöst wurden.
- **X-Kontext (`@erloesung`):** 2 neue Einträge vom 30.12.2026 (Medienunabhängigkeit und Anzeigenmarkt; EU-Haushalt bis Ende 2027). Seit dem letzten Lauf gab es 12 Posts, überwiegend Antworten und Reposts; politische Schlagabtäusche wurden nicht übernommen.
- Gesamtbestand Kontext-Datei: 52 Einträge.

### Abschlussstand & verbleibende Lücken
- Offen bleiben die Dubletten-Zusammenführung mit Weiterleitungen, weitere generische Knoten („Ergänzender Knoten aus Projekt- und Weltwissen.“, `topic-truth-seeking`, `portal-apac`, `portal-americas`) sowie Direktlinks für Kontext-Einträge ohne Quelle.
- Vor dem Zeitungsstart am 1.1.2027: DE/EN-Synchronität, Sitemap und Live-Seiten prüfen.

## 2026-12-30 – Wirtschaftsmedien, Redaktionen, Systeme & konkretere Portalziele

### Hinzugefügt (DE und EN, gleiche IDs)
- 8 neue Knoten: `fortune`, `associated-press`, `john-micklethwait`, `amy-bernstein`, `jidoka`, `hebelpunkte-meadows`, `prospect-theory`, `platon`. Fortune und Associated Press ergänzen die internationalen Medien; John Micklethwait (Bloomberg News) und Amy Bernstein (Harvard Business Review) wurden per Websuche auf ihre aktuellen Funktionen geprüft.
- Thematische Vertiefung: Jidoka, Hebelpunkte nach Donella Meadows, Prospect Theory und Platon.

### Qualitätsverbesserungen
- Dünne Beschreibungen konkretisiert: `person-luis-von-ahn`, `person-greg-jackson`, `person-chris-lintott`, `harley-finkelstein`, `topic-gender-roles`, `topic-postmoderne`.
- Auf konkrete Ziele im Männer-Portal umgestellt: `harley-finkelstein`, `topic-gender-roles`, `topic-postmoderne`, `denny-vrandecic`.
- Rückverweise von bestehenden Knoten zu den neuen Knoten ergänzt. Keine Knoten gelöscht und keine Dubletten zusammengeführt; die Dublettenkandidaten benötigen vor einer Zusammenführung Weiterleitungen.
- Männer-Portal unverändert, da bestehende Profile und Kapitel ausreichen; Harley Finkelsteins dortiges Profil verweist bereits auf den Graph zurück. Frauen-Portal und wissen-b2badgen-archiv unverändert.
- Knotenseiten, Übersichten, Nachrichtenboxen, Archiv und Sitemap mit `python3 scripts/build-nodes.py --lastmod 2026-12-30` neu erzeugt.
- Bestand vorher: 496 Knoten. Bestand nachher: 504 Knoten (DE und EN). Sitemap: 1.016 URLs.

### Aktueller Kontext (`zeitung/aktueller-kontext.json`, getrennt vom Graph)
- **Google News („Aktueller Kontext“):** 8 neue Einträge, davon 7 mit direktem Verlagslink; der Bloomberg-Eintrag ohne Link, da keine direkte Verlags-URL aufgelöst wurde.
- **X-Kontext (`@erloesung`):** 2 neue Einträge vom 29.12.2026 (Sales Engineering und Coaching; Marc Benioffs vereinfachter X-Feed). Seit dem letzten Lauf gab es nur drei Posts, davon ein nicht übernommener Repost.
- Gesamtbestand Kontext-Datei: 42 Einträge.

### Plan für morgen (31.12.2026, letzter Routinentag) & verbleibende Lücken
- Letzte gezielte Ergänzungen, z. B. weitere aktuelle Chefredaktionen (WELT, FOCUS, WSJ) nach erneuter Verifikation, sowie Themen wie Bestände und Flüsse in der Systemdynamik oder weitere Philosophen.
- Dubletten aus `docs/DUBLETTEN-PRUEFBERICHT.md` prüfen und nur mit dauerhaften Weiterleitungen für DE und EN zusammenführen; weitere dünne Personen- und Ortsknoten sowie generische Portal-Links verbessern.
- Vor dem Zeitungsstart am 1.1.2027 Abschlusskontrolle: DE/EN-Synchronität, Sitemap, Live-Seiten und Kontextarchiv.
- Frauen-Portal weiterhin nachrangig behandeln und im Zweifel nicht ändern.

## 2026-12-29 – Nachgeholte Erweiterung für 28. und 29. Dezember

### Hinzugefügt (DE und EN, gleiche IDs)
- 19 neue Knoten zu redaktioneller Leitung, Wirtschaftsmedien, Entscheidern, Philosophie, Systemen, Lean Management und Finanzen: carsten-knop, dirk-kurbjuweit, judith-wittwer, roula-khalaf, zanny-minton-beddoes, reuters, neue-zuercher-zeitung, nikkei, michael-bloomberg, aristoteles, hannah-arendt, niklas-luhmann, rueckkopplung, wertstromanalyse, theory-of-constraints, poka-yoke, europaeische-zentralbank, inflation, diversifikation.

### Qualitätsverbesserungen
- Englischen Titel von x-tech-stack auf „X: Tech Stack for AI Projects“ korrigiert.
- Redaktionelle Profile mit ihren Medienknoten verbunden; den bestehenden Knoten horst-von-buttlar mit wirtschaftswoche verknüpft. Die F.A.Z. wird von Herausgebern geleitet; Carsten Knop wurde als Mitglied dieses Gremiums aufgenommen.
- bloomberg und bloomberg-business gegenseitig verbunden und auf gemeinsame verwandte Themen ausgerichtet; beide IDs und URLs bleiben erhalten.
- topic-lead-gen, x-sales, portal-academy und place-augsburg thematisch vernetzt; martin-sinner ↔ idealo und grundversorgung-energie ↔ stadtwerke ergänzt.
- extra-8 (Deutsche Telekom) und extra-14 (Telefónica) inhaltlich ergänzt, mit Quellen versehen und mit den bestehenden Telekommunikationsknoten verbunden.

### Bestand
- Vorher: 477 Knoten. Nachher: 496 Knoten (DE und EN). Sitemap: 1.000 URLs.

## 2026-12-27 – Behavioral Finance, Kybernetik, Kanban, Philosophie, Chefredaktionen & Aktueller Kontext

### Hinzugefügt (DE und EN, gleiche IDs)
- Thematische Vertiefung (6): **Behavioral Finance (Richard Thaler & Robert Shiller)** (`behavioral-finance`), **Kybernetik (Norbert Wiener & Stafford Beer)** (`kybernetik-wiener-beer`), **Kanban & Flow-Management** (`kanban-flow`), **Karl Popper (Kritischer Rationalismus)** (`karl-popper`), **Stoizismus & Marc Aurel** (`stoizismus-marc-aurel`), **Immanuel Kant (Aufklärung & Ethik)** (`immanuel-kant`).
- Redaktions- & Entscheiderprofile (2): **Sebastian Matthes (Handelsblatt)** (`sebastian-matthes`), **Giovanni di Lorenzo (Die Zeit)** (`giovanni-di-lorenzo`).

### Qualitätsverbesserungen
- 8 knappe Portal-Beschreibungen (`portal-maenner`, `portal-euaigf`, `portal-europa`, `portal-wissen`, `portal-academy`, `portal-smarttech`, `portal-atlas`, `portal-boomer`) in DE und EN inhaltlich konkretisiert.
- Knotenseiten, Übersichten und `sitemap.xml` mit `python3 scripts/build-nodes.py --lastmod 2026-12-27` neu erzeugt.
- Bestand vorher: 446 Knoten. Bestand nachher: 454 Knoten (DE und EN, strikt synchron).

### Aktueller Kontext (`zeitung/aktueller-kontext.json`, getrennt vom Graph)
- **Google News („Aktueller Kontext“):** 7 neue Einträge (WELT/Deutschlandfunk, FAZ ×2, Financial Times ×3, DIE ZEIT/n-tv.de), jeweils mit 2–3 Graph-Knoten verknüpft, ohne Tracking-Links.
- **X-Kontext (`@erloesung`):** 5 neue Einträge vom 26.12.2026 (Europas Wettbewerbsfähigkeit, Access Industries/Versant, Skydance/Oracle-SmartTech, Hidden Champions/Europa-Portal, Sales Engineering in der KI-Ökonomie), mit Permalink und bereinigten Direktlinks.
- Gesamtbestand Kontext-Datei: 26 Einträge.

### Nächster Plan & verbleibende Lücken
- Weitere öffentlich bekannte Chefredaktionen/Herausgeber großer Business-Medien (z. B. FAZ, WirtschaftsWoche, Spiegel, SZ, Financial Times, The Economist) sowie Prüfung und saubere Zusammenführung möglicher Dubletten (u. a. `bloomberg` / `bloomberg-business`, `person-*`-Profile).
- Weitere Konkretisierung dünner Personen- und Themenbeschreibungen sowie ggf. ergänzende Porträt-Verknüpfung mit `maenner-leseraum` (inkl. Standard-Header/-Footer).
- Frauen-Portal (`frauen-welten-leseraum`) bleibt pausiert, solange die Live-Auslieferung nicht wieder mit 200 antwortet.

## 2026-12-26 – Vorbereitung Branchenzeitungen Energie, Telekommunikation und Versicherung (Start 1.1.2027)

### Hinzugefügt (DE und EN, gleiche IDs)
- Energie (5): **Netzentgelte** (`netzentgelte`), **Strompreis** (`strompreis`), **Gaspreis** (`gaspreis`), **Erneuerbare-Energien-Gesetz (EEG)** (`eeg-erneuerbare-energien-gesetz`), **Power Purchase Agreement (PPA)** (`ppa-stromliefervertrag`).
- Telekommunikation (10): **Deutsche Telekom** (`deutsche-telekom`), **Vodafone Deutschland** (`vodafone-deutschland`), **Telefónica Deutschland (O2)** (`telefonica-deutschland`), **1&1** (`1und1`), **Glasfaser und FTTH** (`glasfaser-ftth`), **5G-Mobilfunk** (`5g-mobilfunk`), **Breitbandausbau** (`breitbandausbau`), **Telekommunikationsgesetz (TKG)** (`telekommunikationsgesetz`), **BREKO** (`breko`), **VATM** (`vatm`).
- Versicherung (14): **BaFin** (`bafin`), **GDV** (`gdv`), **Allianz** (`allianz`), **Munich Re** (`munich-re`), **AXA Deutschland** (`axa-deutschland`), **HUK-Coburg** (`huk-coburg`), **Debeka** (`debeka`), **BVK** (`bvk-vermittlerverband`), **AfW** (`afw-bundesverband`), **Versicherungsvertriebsrichtlinie (IDD)** (`idd-versicherungsvertrieb`), **Versicherungsvermittler und Versicherungsmakler** (`versicherungsvermittler`), **Private Krankenversicherung (PKV)** (`private-krankenversicherung`), **Betriebliche Altersversorgung (bAV)** (`betriebliche-altersversorgung`), **Kfz-Versicherung** (`kfz-versicherung`).
- **Bundesnetzagentur** (`bundesnetzagentur`): Beschreibung um die Regulierung von Telekommunikation und Post ergänzt, Tag Telekommunikation hinzugefügt.
- Bestand vorher: 391 Knoten. Bestand nachher: 420 Knoten (DE und EN). Sitemap: 846 URLs.

### Branchenzeitungen (Generator vorbereitet, Seiten erst ab 1.1.2027)
- Pipeline unter `scripts/zeitung/`: `collect.py` (Google-News-RSS je Branche, Filter, Deduplizierung über `zeitung/state/seen.json`, höchstens 8 Kandidaten je Branche), `make-prompts.py`, `validate.py`, `render.py`, `run-daily.sh`; Konfiguration und Prompt unter `zeitung/config/`; Anleitung in `zeitung/README.md`.
- Geplante Pfade: `/zeitung/<branche>/<zielgruppe>` und `/en/zeitung/<branche>/<zielgruppe>` für Kunden, Berater/Mittler und Marken, dazu Übersichten und Tagesarchive.
- Das Modell schreibt nur die Kurztexte, ein Aufruf je Branche und Tag. Nur öffentliche Signale, eigene Sätze, keine Werbung, keine Tracking-Links.
- Trockenlauf am 26.12.2026 mit echten RSS-Daten; die Vorschauseiten wurden nicht committet.

## 2026-12-26 – Internationale Premium-Business-Medien, Systemdynamik/Lean/Deming, Europa-Deeplinks & Aktueller Kontext

### Hinzugefügt (DE und EN, gleiche IDs)
- Internationale Premium-Business-Medien: **The Economist** (`the-economist`), **Financial Times** (`financial-times`), **The Wall Street Journal (WSJ)** (`wall-street-journal`), **Forbes** (`forbes`), **Harvard Business Review (HBR)** (`harvard-business-review`).
- Systemdenken, Management & Qualität: **Donella Meadows (Systemdynamik)** (`donella-meadows`), **Lean Management & Kaizen (Taiichi Ohno)** (`lean-kaizen-ohno`), **W. Edwards Deming (PDCA & Qualität)** (`w-edwards-deming`).

### Qualitätsverbesserungen
- Alle 15 Länderknoten (`country-*`) sowie `place-berlin` und `place-luxembourg` von der Startseite `europa.interaktivierung.net/` auf ihre konkreten Länder- bzw. Hauptstadtseiten (DE `/laender/…` bzw. `/hauptstaedte/…`, EN `/en/countries/…` bzw. `/en/capitals/…`) umgestellt.
- Knotenseiten, Übersichten und `sitemap.xml` mit `python3 scripts/build-nodes.py --lastmod 2026-12-26` neu erzeugt.
- Bestand vorher: 383 Knoten. Bestand nachher: 391 Knoten (DE und EN, strikt synchron).

### Aktueller Kontext (`zeitung/aktueller-kontext.json`, getrennt vom Graph)
- Neu angelegt zur Vorbereitung der Online-Zeitung (Start 1.1.2027), strikt getrennt von Graph, Generator und Sitemap.
- **Google News („Aktueller Kontext“):** 8 Einträge (CNBC, WELT/Business Insider, Bloomberg, Computer Weekly/Business Insider, DIE ZEIT/FAZ, OpenAI/tagesschau.de, ZDFheute/Spiegel, Handelsblatt), jeweils mit 1–3 Graph-Knoten verknüpft, ohne Tracking-Links.
- **X-Kontext (`@erloesung`):** 5 Einträge aus den letzten 7 Tagen (Skydance/Oracle, Tech Stack, KI-Medienwandel, EU AI Gigafactories, Go-To-Market Academy), mit Permalink und bereinigten Direktlinks.

### Nächster Plan & verbleibende Lücken
- Thematische Vertiefung: Behavioral Finance (Richard Thaler, Robert Shiller), Kybernetik (Norbert Wiener, Stafford Beer), Kanban/Lean-Vertiefung sowie Philosophie-Vertiefung (Karl Popper, Stoizismus/Marc Aurel, Immanuel Kant).
- Ausgewählte öffentlich bekannte Chefredaktionen/Herausgeber der Business-Medien (nur öffentlich belegbare Fakten) sowie Konkretisierung dünner Beschreibungen und Verknüpfung mit `maenner-leseraum` bei Bedarf.
- Frauen-Portal (`frauen-welten-leseraum`) bleibt pausiert, solange die Live-Auslieferung nicht wieder mit 200 antwortet.

## 2026-12-25 – B2B-Unternehmen, Datenanbieter, Events und Medien

### Hinzugefügt (DE und EN, gleiche IDs)
- B2B-Marketing, Leadgenerierung und Daten: **TechDogs** (`techdogs`), **databyte GmbH** (`databyte`), **Capaneo GmbH** (`capaneo`, bis November 2025 Schober Information Group Deutschland GmbH), **Leads Lab** (`leads-lab`), **Scalantec (GTM World Tour)** (`scalantec`, ein gemeinsamer Knoten für Scalantec und die Eventreihe GTM World Tour), **IDR (Insights Driven Research)** (`idr`), **Data Demand** (`data-demand`).
- Events und Netzwerke: **data:unplugged (Datenbusiness GmbH)** (`data-unplugged`), **project networks GmbH** (`project-networks`), **B2B Marketing Exchange (B2BMX)** (`b2b-marketing-exchange`, ausgerichtet von Advertising Week, Teil von Emerald), **POSSIBLE Europe** (`possible-europe`, europäische Ausgabe ab Oktober 2027 in Lissabon), **Pavilion** (`pavilion`).
- Medien und Mediaagenturen: **Curated.Media** (`curated-media`), **Omnicom Media Group Germany / OMD** (`omnicom-media-germany`, ein gemeinsamer Knoten für die Gruppe und OMD Germany), **Vogel Communications Group** (`vogel-communications-group`).
- Infrastruktur: **nLighten** (`nlighten`, Edge-Rechenzentren in Europa).
- Alle 16 sind als öffentliche Organisationen mit neutraler enzyklopädischer Beschreibung und offizieller Website angelegt. Keine Führungspersonen ergänzt.
- Bereits vorhanden und nicht verändert: `extra-23` (B2B Media Group).

### Verknüpfungen
- Verbindungen entstehen über gemeinsame Tags; bestehende Tags wurden nicht verändert.
- Events (`events-executive-netzwerke`): sichtbar bei `scalantec`, `project-networks`, `b2b-marketing-exchange`, `possible-europe`, `pavilion`, `data-unplugged`.
- Daten (`daten-tools-entscheider`): sichtbar bei `databyte`, `capaneo`, `idr`, `data-unplugged`.
- Rechenzentren (`topic-data-centers`): sichtbar bei `nlighten`.
- Mediaagenturen und programmatische Werbung: `curated-media` und `omnicom-media-germany` sind mit `mediaplus` verbunden; `vogel-communications-group` mit `axel-springer`, `cnbc-dach` und `regionalverlage-lokalmedien`.
- `topic-lead-gen` trägt nur den allgemeinen Tag Thema und erscheint daher nicht unter den Verbindungen; Leadgenerierungs-Anbieter sind stattdessen mit verwandten Marketing- und Datenknoten verbunden.
- Knotenseiten und Sitemap mit `python3 scripts/build-nodes.py --lastmod 2026-12-25` neu erzeugt.
- Bestand vorher: 367 Knoten. Bestand nachher: 383 Knoten (DE und EN). Sitemap: 772 URLs.

## 2026-12-25 – Stack-Unternehmen mit C-Level

### Quellen
- Stack-Seite `/stack`: Vercel (Hosting), Cloudflare (Domain), GitHub (Quellcode); Impressum und Datenschutz verweisen auf atlas.b2badgen.com, kein eigener Anbieter.
- Atlas-Artikel „Tech Stack für KI-Projekte (Stand Dezember 2026)“: Shopify, Windows 11 (Microsoft), Codex (OpenAI), Grok (SpaceX), Claude (Anthropic), Meta AI, Gemini (Google AI Studio), GitHub, Cloudflare, MCP, Zapier, ADOPS.online, AlthallerAssist (Althaller Communication), Confluence und Jira (Atlassian), ElevenLabs, Figma, Logto, n8n, OneSignal sowie der EU Frontier Anbieter-Index.

### Hinzugefügt (DE und EN, gleiche IDs)
- Unternehmen (19): **Vercel** (`vercel`), **Cloudflare** (`cloudflare`), **GitHub** (`github`), **Microsoft** (`microsoft`, Eigentümer von GitHub, Windows 11), **OpenAI** (`openai`), **Anthropic** (`anthropic`), **SpaceX** (`spacex`, seit Februar 2026 Eigentümer von xAI/Grok, heute SpaceXSI), **Google (Alphabet)** (`google`), **Meta Platforms** (`meta`), **Zapier** (`zapier`), **Shopify** (`shopify`), **Atlassian** (`atlassian`), **Figma** (`figma`), **ElevenLabs** (`elevenlabs`), **n8n** (`n8n`), **OneSignal** (`onesignal`), **Logto** (`logto`), **ADOPS.online** (`adops-online`), **Althaller Communication** (`althaller-communication`).
- Thema: **EU Frontier Anbieter-Index** (`eu-frontier-anbieter-index`). Die 1403 Einzelprofile des Index wurden nicht übernommen.
- Führung (47), Tags Person, Entscheider, Business (EN Person, Decision-Makers, Business):
  - Vercel: Guillermo Rauch (Gründer, CEO), Jeanne DeWitt Grosser (COO).
  - Cloudflare: Matthew Prince (Mitgründer, CEO), Michelle Zatlyn (Mitgründerin, President), Thomas Seifert (CFO), Dane Knecht (CTO).
  - GitHub: Kyle Daigle (COO und CMO), Vladimir Fedorov (CTO), Richard Paik (CFO). GitHub führt seit dem Ausscheiden von Thomas Dohmke Ende 2025 keinen CEO.
  - Microsoft: Satya Nadella (Vorsitzender und CEO), Amy Hood (CFO), Brad Smith (Vice Chair und President).
  - OpenAI: Sam Altman (Mitgründer, CEO), Greg Brockman (Mitgründer, President), Sarah Friar (CFO).
  - Anthropic: Dario Amodei (Mitgründer, CEO), Daniela Amodei (Mitgründerin, President und Verwaltungsratsvorsitzende), Krishna Rao (CFO).
  - SpaceX: Elon Musk (CEO, CTO, Verwaltungsratsvorsitzender), Gwynne Shotwell (President und COO), Bret Johnsen (CFO).
  - Google/Alphabet: Sundar Pichai (CEO), Anat Ashkenazi (CFO), Ruth Porat (President und CIO).
  - Meta: Mark Zuckerberg (Gründer, CEO), Susan Li (CFO), Javier Oliván (COO), Andrew Bosworth (CTO), Dina Powell McCormick (President und Vice Chairman).
  - Zapier: Wade Foster (Mitgründer, CEO), Bryan Helmig (Mitgründer, CTO).
  - Shopify: Tobias Lütke (Mitgründer, CEO), Harley Finkelstein (President), Jeff Hoffmeister (CFO), Jessica Hertz (COO).
  - Atlassian: Mike Cannon-Brookes (Mitgründer, CEO), James Chuong (CFO).
  - Figma: Dylan Field (Mitgründer, CEO und President), Praveer Melwani (CFO), Kris Rasmussen (CTO).
  - ElevenLabs: Mati Staniszewski (Mitgründer, CEO), Piotr Dąbkowski (Mitgründer, CTO), Ethan Tandowsky (CFO).
  - n8n: Jan Oberhauser (Gründer, CEO und Geschäftsführer).
  - OneSignal: George Deglin (Gründer, CEO), Jonathan Tillotson (CFO).
  - Althaller Communication: Jacqueline Althaller (geschäftsführende Gesellschafterin).
- Bewusst nicht aufgenommen: Jay Parikh (Microsoft EVP CoreAI, auf der GitHub-Führungsseite, aber kein GitHub-C-Level), Mike Knoop (Zapier-Mitgründer, aktuelle Rolle nicht belegt), Vercel-CTO und -CFO (aktuelle Besetzung nicht sicher belegt), Microsoft-CTO, Anthropic-CTO, OpenAI-CTO (nicht ausreichend belegt), die beiden Bereichs-CTOs von Atlassian, Führung von Logto und ADOPS.online (keine belastbare öffentliche Quelle), Oracle, Skydance und Xbox aus der Seitenleiste des Atlas-Blogs (nicht Teil des Stacks; Oracle und Skydance sind bereits erfasst), Markus Schell (nur als Zitat genannt).
- Bereits vorhanden und nicht verändert: `model-context-protocol`, `tech-stack-ki`, `stack-page`, `oracle-cloud`, `twilio`.
- Rollen geprüft gegen Führungsseiten (GitHub, Atlassian, OneSignal), SEC-Unterlagen 2026 (Cloudflare, Shopify, Figma, Microsoft, Alphabet, Meta, SpaceX, Anthropic), Impressen (n8n, Althaller Communication) und Wikipedia, Stand Dezember 2026.
- Knotenseiten und Sitemap mit `python3 scripts/build-nodes.py --lastmod 2026-12-25` neu erzeugt.
- Bestand vorher: 300 Knoten. Bestand nachher: 367 Knoten (DE und EN). Sitemap: 740 URLs.

## 2026-12-25 – Vertrieb, Marketing, Energieversorger und Medienunternehmen

### Hinzugefügt (DE und EN, gleiche IDs)
- Themen: **Sales Engineering (Vertriebsingenieur)** (`sales-engineering`), **Model Context Protocol (MCP)** (`model-context-protocol`), **KI-Sprachagenten** (`ki-sprachagenten`), **Direktvertrieb** (`direktvertrieb`), **Grundversorgung und Grundversorger** (`grundversorgung-energie`, § 36 EnWG), **Vergleichsportale** (`vergleichsportale`), **Affiliate-Marketing** (`affiliate-marketing`), **Location-based Marketing** (`location-based-marketing`).
- Unternehmen und Organisationen: **Vattenfall** (`vattenfall`), **CHECK24** (`check24`), **idealo** (`idealo`), **Axel Springer SE** (`axel-springer`), **Statista** (`statista`), **Ranger Marketing & Vertriebs GmbH** (`ranger`), **Sovendus** (`sovendus`), **Mediaplus Group** (`mediaplus`), **E-world energy & water** (`eworld`), **M-net** (`m-net`), **Lechwerke (LEW)** (`lechwerke`), **Stadtwerke München (SWM)** (`swm`), **Tradedoubler** (`tradedoubler`), **Twilio** (`twilio`), **Omterra** (`omterra`), **Location Based Marketing Association (LBMA)** (`lbma`).
- Personen: **Martin Sinner (idealo)** (`martin-sinner`, Quelle Wikipedia „Idealo“, da der gleichnamige Wikipedia-Artikel einen Tennisspieler beschreibt), **Edgar K. Geffroy** (`edgar-geffroy`), **Reinhard K. Sprenger** (`reinhard-k-sprenger`).
- `omterra` aufgenommen, nachdem offizielle Quellen den Markenwechsel bestätigt haben: omterra.com („Siemens Energy and Siemens Gamesa are now Omterra“) und die Pressemitteilung von Siemens Energy vom 14. Juli 2026. Die Beschreibung hält fest, dass die börsennotierte Gesellschaft vorerst Siemens Energy AG heißt.
- Alle Beschreibungen sind allgemeine, neutrale enzyklopädische Texte mit öffentlicher Quelle (offizielle Website oder Wikipedia), ohne interne Angaben.

### Verknüpfungen
- Verbindungen entstehen über gemeinsame Tags; bestehende Tags wurden wiederverwendet, Tags bestehender Knoten wurden nicht verändert.
- `omterra` trägt die Tags Energie/Energy und Technologie und ist dadurch mit `energie-smarttech` und weiteren Energie-Knoten verbunden.
- Lücken: `topic-lead-gen`, `x-sales`, `portal-academy` und `place-augsburg` haben nur einen sehr allgemeinen bzw. eigenen Tag und erscheinen daher nicht unter den Verbindungen der neuen Knoten. `martin-sinner` ist als Person nicht direkt mit `idealo` verbunden. `grundversorgung-energie` wird auf der Seite `stadtwerke` angezeigt, zeigt `stadtwerke` selbst aber nicht unter seinen acht Verbindungen.
- Knotenseiten und Sitemap mit `python3 scripts/build-nodes.py --lastmod 2026-12-25` neu erzeugt.
- Bestand vorher: 273 Knoten. Bestand nachher: 300 Knoten (DE und EN). Sitemap: 606 URLs.

## 2026-12-25 – Solarpotenzialkataster, DOOH, Regionalverlage und Ströer

### Hinzugefügt (DE und EN, gleiche IDs)
- **Solarpotenzialkataster** (`solarpotenzialkataster`): digitale Solarkataster von Städten und Ländern, Quelle Wikipedia „Solarkataster“.
- **Digital Out of Home (DOOH)** (`dooh`): digitale Außenwerbung, Quelle Wikipedia „Außenwerbung“ (EN „Out-of-home advertising“).
- **Regionalverlage und Lokalmedien** (`regionalverlage-lokalmedien`), Quelle BDZV.
- **Ströer SE & Co. KGaA** (`stroeer`): Außenwerbe- und DOOH-Vermarkter mit Sitz in Köln, Quelle https://www.stroeer.de/.
- Alle Beschreibungen neutral und öffentlich, ohne Partner-, Preis- oder Angebotsdetails.

### Verknüpfungen
- Verbindungen entstehen über gemeinsame Tags. `zukunft-medien-werbung` und `trade-desk-koa` haben den Tag „Marketing“ erhalten, damit `dooh` und `stroeer` mit ihnen verbunden sind. `dooh` und `stroeer` sind über „Marketing“ miteinander verbunden.
- `regionalverlage-lokalmedien` hat den Tag „Wissen“ (EN „Knowledge“) erhalten und ist dadurch mit `premium-business-medien` und `zukunft-medien-werbung` verbunden.
- `solarpotenzialkataster` ist über „Energie“, „Technologie“ und „Deutschland“ mit `photovoltaik` verbunden. `kommunale-waermeplanung` und `stadtwerke` werden in der Beschreibung genannt, erscheinen aber nicht unter den acht angezeigten Verbindungen.
- Knotenseiten und Sitemap mit `python3 scripts/build-nodes.py --lastmod 2026-12-25` neu erzeugt.
- Bestand vorher: 269 Knoten. Bestand nachher: 273 Knoten (DE und EN). Sitemap: 552 URLs.

## 2026-12-25 – Energie-Cluster

### Hinzugefügt (DE und EN, gleiche IDs)
- Hub: **Energie und SmartTech** (`energie-smarttech`), verweist auf die Branchenseite Energie des SmartTech-Katalogs (DE `/branchen/energie`, EN `/en/industries/energy`).
- Themen: **Kommunale Wärmeplanung** (`kommunale-waermeplanung`, Wärmeplanungsgesetz, Fristen 30. Juni 2026 bzw. 30. Juni 2028), **Gebäudeenergiegesetz und Gebäudemodernisierungsgesetz** (`gebaeudemodernisierungsgesetz`, GModG seit 29. Juli 2026 in Kraft), **Wärmepumpe** (`waermepumpe`), **Photovoltaik** (`photovoltaik`), **Mieterstrom** (`mieterstrom`), **Smart-Meter-Rollout** (`smart-meter-rollout`, GNDEW), **Dynamische Stromtarife** (`dynamische-stromtarife`), **Fernwärme und Netzverdichtung** (`fernwaerme-netzverdichtung`), **Ladeinfrastruktur** (`ladeinfrastruktur`), **Batteriespeicher und Großspeicher** (`batterie-grossspeicher`), **Energiemanagement und Lastspitzen** (`energiemanagement-lastspitzen`, Quelle: SmartTech-Funktion Energiewirtschaftliche IT), **Stadtwerke** (`stadtwerke`).
- Organisationen: **Bundesnetzagentur** (`bundesnetzagentur`), **Deutsche Energie-Agentur (dena)** (`dena`), **BDEW** (`bdew`).
- Alle Beschreibungen neutral und öffentlich, ohne Preise, Pakete oder Angebotsdetails. Tags nach bestehender Konvention (Energie, Thema, Technologie, Versorger, Politik, Deutschland; EN Energy, Topic, Technology, Utilities, Politics).

### Verknüpfungen und Reparaturen
- Verbindungen entstehen über gemeinsame Tags. `smarttech-katalog` hat den Tag „Energie“ (EN „Energy“) erhalten und ist dadurch mit dem Hub und `energiemanagement-lastspitzen` verbunden.
- `topic-data-centers` hat den Tag „Energie“ (EN „Energy“) erhalten und ist dadurch mit dem Energie-Cluster verbunden.
- `energiewende-deutschland`: Quelle von `https://www.bundesnetzagentur.de/` auf `https://www.bundesnetzagentur.de/DE/Home/home_node.html` umgestellt (DE und EN). Die Startadresse antwortet inzwischen mit einer Weiterleitung (302) auf diese Seite.
- Knotenseiten und Sitemap mit `python3 scripts/build-nodes.py --lastmod 2026-12-25` neu erzeugt.
- Bestand vorher: 253 Knoten. Bestand nachher: 269 Knoten (DE und EN). Sitemap: 544 URLs.

## 2026-12-25 – Bending Spoons mit Führung und Produkten

### Hinzugefügt (DE und EN, gleiche IDs)
- Unternehmen: **Bending Spoons** (`bending-spoons`), italienisches Technologieunternehmen aus Mailand, seit 1. Juli 2026 an der Nasdaq (BSP).
- Führung: **Luca Ferrari** (`luca-ferrari`, Mitgründer, CEO und Vorstandsvorsitzender), **Francesco Patarnello** (`francesco-patarnello`, Mitgründer, stellvertretender Vorstandsvorsitzender, Head of Business Acquisitions), **Matteo Danieli** (`matteo-danieli`, Mitgründer, Verwaltungsrat, VP of Product), **Francesco Mancone** (`francesco-mancone`, CTO), **Davide Giorgio Andrea Scarpazza** (`davide-scarpazza`, Co-CFO), **Enrico Martinelli** (`enrico-martinelli`, Co-CFO), **Ignacio José Pereira** (`ignacio-jose-pereira`, General Counsel). Alle mit den Tags Person und Entscheider.
- Produkte und Marken (24): `evernote`, `remini`, `splice`, `filmic-pro`, `alight-motion`, `humamy`, `meetup`, `clime`, `itranslate`, `robokiller`, `streamyard`, `issuu`, `wetransfer`, `loomly`, `brightcove`, `komoot`, `harvest`, `mileiq`, `vimeo`, `aol`, `eventbrite`, `tractive`, `airtable`, `miro`.
- Bewusst nicht aufgenommen: Mailchimp (Übernahme im November 2026 vereinbart, Abschluss für Anfang 2027 erwartet), Luca Querella (Mitgründer und Aktionär, keine operative Führungsrolle belegt), Tomasz Greber (Mitgründer, keine aktuelle Führungsrolle belegt), Playond und Immuni (eingestellt), DoubleTake und Firstlight (als FiLMiC-Apps im Knoten `filmic-pro` erwähnt).
- Bestand vorher: 221 Knoten. Bestand nachher: 253 Knoten (DE und EN).

## 2026-12-25 – Eigene Knotenseiten auf x

### Neu
- Generator `scripts/build-nodes.py` (Python-Standardbibliothek, keine Abhängigkeiten).
- Statische Knotenseiten: DE `k/<id>.html` (erreichbar unter `/k/<id>`), EN `en/k/<id>.html` (erreichbar unter `/en/k/<id>`). Jede Seite enthält Titel, Beschreibung, Tags als Chips (Link auf den Tag-Abschnitt der Knotenübersicht), Quelle/X-Post, Abschnitt „Verbindungen“/„Connections“ (6–8 verwandte Knoten über gemeinsame Tags, seltenere Tags gewichtet), Canonical, hreflang DE/EN, Meta-Description und JSON-LD (WebPage mit Person, Organization oder DefinedTerm, sameAs/citation = Quelle, isPartOf Proxenos X).
- Übersichtsseiten `/k` (`k/index.html`) und `/en/k` (`en/k/index.html`): alle Knoten als statisches HTML, gruppiert nach Tags, ohne JavaScript lesbar.
- `sitemap.xml` wird vom Generator erzeugt: /, /en, /stack, /en/stack, /k, /en/k und alle Knotenseiten DE+EN (448 URLs), mit hreflang-Alternates und lastmod.
- Startseite `index.html` und EN-Seiten `en.html` sowie `en/index.html`: Karten verlinken auf die interne Knotenseite (Titel und „Zum Knoten →“), die externe Quelle bleibt als zweiter Link. Gruppe „Personen“ (EN „People“) zeigt jetzt alle Knoten mit Tag „Person“ (vorher nur „Jahresauswahl“), damit sind die bisher unsichtbaren Personen sichtbar. `<noscript>`-Hinweis und Fußzeilen-Link auf /k bzw. /en/k, Meta-Description, Canonical und hreflang ergänzt. Sprachumschalter zeigt direkt auf /en statt auf die Weiterleitung /en/.
- `skydance-corp` und `oracle-cloud` haben den Tag „Thema“ (EN „Topic“) erhalten und erscheinen damit unter „Themen“.

### Neu erzeugen
Nach jeder Änderung an `data.json` oder `data-en.json` im Repo-Wurzelverzeichnis:

    python3 scripts/build-nodes.py

Optional mit festem Datum: `python3 scripts/build-nodes.py --lastmod JJJJ-MM-TT`. Der Generator schreibt alle Knotenseiten und Übersichten neu, entfernt Seiten gelöschter IDs und erzeugt `sitemap.xml` neu. Die erzeugten Dateien immer mit committen.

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
