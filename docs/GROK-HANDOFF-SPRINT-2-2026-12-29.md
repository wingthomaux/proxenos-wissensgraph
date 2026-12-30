# Übergabe an Grok – Proxenos X, Sprint 2

## Status und Scope

Sprint 2 baut auf `docs/GROK-HANDOFF-2026-12-29.md` auf. Produktion ist https://x.interaktivierung.net/, Repository `wingthomaux/proxenos-wissensgraph`. Vor Änderungen aktuellen Branch, GitHub-Stand und parallele Arbeiten prüfen. Push auf `main` kann automatisch Vercel-Deployments auslösen.

## Quellenstand und SEO

- `source_checked_at` ist ein optionales ISO-Datum `YYYY-MM-DD` pro Knoten. Es dokumentiert eine tatsächlich durchgeführte Quellenprüfung, nicht automatisch die Wahrheit jeder historischen Aussage oder ein Änderungsdatum. DE und EN erhalten das gleiche Datum, wenn derselbe Sachverhalt geprüft wurde.
- Quellen ohne dokumentiertes Prüfdatum sind auf den Knotenseiten entsprechend markiert. Nicht nachträglich aus Dateidatum, Commitdatum oder Veröffentlichungsdatum erfinden.
- JSON-LD verwendet eine allgemeine Quellen-URL als `citation`. `sameAs` wird nur aus einem ausdrücklich gepflegten `same_as`-Feld erzeugt, dessen URL tatsächlich dieselbe Entität identifizieren muss; eine beliebige Berichtsquelle genügt nicht.
- Canonical, hreflang, Sitemap, eindeutige IDs und UTM-Parameter sind durch `python3 scripts/check_quality.py` lokal prüfbar. Die Prüfung kontrolliert Syntax und interne Konsistenz, keine Live-Erreichbarkeit externer Quellen und keine Suchmaschinenplatzierung.

## Startseite und Archiv

- Startseitengruppen sind aufklappbar, Suche und Filter bleiben in DE und EN verfügbar. Die Karten werden weiterhin im Browser anhand der JSON-Daten erzeugt; das Ein- und Ausklappen verbraucht keine Modell-Token.
- Das statische Nachrichtenarchiv liegt unter `/archiv` und `/en/archiv`. Die Datenquelle ist `zeitung/archiv.json`. `scripts/build_archive.py` übernimmt neue Einträge aus `zeitung/aktueller-kontext.json`, behält ältere Einträge und erzeugt beide Seiten, gruppiert nach Datum. Das Skript wird beim vollständigen Lauf von `scripts/build-nodes.py` aufgerufen. Die sieben neuesten Einträge stehen weiterhin in der Nachrichtenbox der Startseite; darunter verweist „Ältere Nachrichten / Archiv“ auf das Archiv. Einträge, die aus der Kontext-Datei fallen, dürfen nicht aus `zeitung/archiv.json` entfernt werden.
- Historische Einträge ohne direkten Quellenlink werden im Archiv sichtbar als ungeprüft gekennzeichnet; ihre Inhaltszusammenfassung wird dort nicht als belegter Text ausgegeben. Quelle und Text erst nach tatsächlicher Prüfung ergänzen. X-Beiträge bleiben in einem eigenen Abschnitt.
- Der Beraterlink im Archiv verwendet `utm_content=archiv`; Startseiten und Knotenseiten behalten ihre eigenen Werte. UTM-Parameter erfassen eine Herkunft, sie belegen keinen Vertragsabschluss.

## Prüfung und Veröffentlichung

`python3 scripts/check_quality.py` prüft DE-/EN-IDs und Beziehungen, Daten, generierte Knotenseiten mit Canonical/hreflang und JSON-LD, Sitemap, Archive und ausgewählte UTM-Links. Fehlende Quellenprüfdaten und ältere Kontexte ohne Quellenlink erscheinen als Warnung, nicht als fälschlich erfolgreiche Recherche. `node scripts/test_search.cjs` prüft die Suche. `.github/workflows/quality.yml` führt beide Prüfungen bei Pull Requests und Push auf `main` aus. Läufe benötigen GitHub-Ausführungszeit, aber keine KI-Tokens.

Beim vollständigen Neuaufbau nur einen vollständigen Checkout verwenden: `python3 scripts/build-nodes.py --lastmod JJJJ-MM-TT`. Das Skript kann veraltete generierte Knotendateien entfernen und Sitemap sowie Nachrichtenboxen aktualisieren. Anschließend Diff, News, Archiv, Sitemap und ggf. Branchenzeitungs-Sitemap auf Erhalt bestehender Inhalte prüfen. Vor Merge CI/Vorschau und nach autorisiertem Deploy Live-Seiten DE/EN prüfen.

## Offene redaktionelle Aufgaben

- Stand Sprint 2: 454 Knoten ohne dokumentiertes Quellenprüfdatum; 14 ältere Kontexte ohne direkte Originalquelle. Das sind Prüflisten, keine Aufforderung zur Erfindung von Daten.
- Die im ersten Sprint ausgewiesenen Dubletten bleiben Prüfkandidaten; URLs nicht ohne Weiterleitungen zusammenlegen.
- Der tägliche Abgleich von Benioffs vollständiger X-Following-Liste ist weiterhin nicht eingerichtet. Ein autorisierter, verlässlicher Datenzugang ist vor Automatisierung erforderlich.
