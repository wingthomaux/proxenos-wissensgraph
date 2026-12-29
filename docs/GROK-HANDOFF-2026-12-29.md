# Übergabe an Grok – Proxenos X, Sprint 1

## Projekt und Veröffentlichung

- Repository: `wingthomaux/proxenos-wissensgraph`; Produktionsdomain: https://x.interaktivierung.net/.
- DE: `index.html`, `data.json`, `k/<id>.html`; EN: `en/index.html`, `en.html`, `data-en.json`, `en/k/<id>.html`.
- Statische Website auf Vercel. Änderungen an `main` können automatisch die Produktion veröffentlichen. Vor Git-Änderungen Branch, aktuellen Stand und mögliche parallele Grok-Arbeit prüfen; Deployments nur im autorisierten Umfang.
- Dieses Dokument beschreibt den Stand des ersten Sprints vom 29.12.2026. Aktuellen Repository- und Live-Stand vor weiterer Arbeit neu prüfen.

## Sprint 1

### Suche

Die drei Startseiten enthalten dieselbe Suchlogik. Suche und Filter laufen lokal im Browser, ohne Modell oder Backend. Die Suche vergleicht Titel, Beschreibung und Tags; Akzente sowie ü/ue, ö/oe, ä/ae und ß/ss werden beim Vergleich berücksichtigt. Filter sind überschneidend: etwa kann ein Knoten sowohl Unternehmen als auch Medien sein.

Trefferzahl, wörtliche Trefferhervorhebung, Filter und Zurücksetzen sind vorhanden. Bei alternativen Schreibweisen kann ein Treffer erscheinen, ohne dass seine Schreibweise im Text markiert wird. Während Suche oder Filter aktiv ist, sind die Nachrichten ausgeblendet. Nach Zurücksetzen erscheinen sie wieder; die Suche erhält den Fokus.

`node scripts/test_search.cjs` prüft alle drei Einstiege auf Normalisierung, Filter, Anzahl, sichere HTML-Ausgabe und Zurücksetzen. Bei Änderungen zusätzlich auf schmalem Mobilbildschirm und Desktop sowie bei langsamer Datenladung prüfen.

### Dubletten

`python3 scripts/duplicate_report.py` erzeugt `docs/DUBLETTEN-PRUEFBERICHT.md`. Er gruppiert normalisierte identische Titel; das Ergebnis sind **Kandidaten**, keine gesicherten Dubletten. Der Bericht erhält das Datum der Ausführung.

Vor Zusammenführung Quellen, Personenidentität, Inhalte und eingehende Links prüfen. Alte URLs durch Weiterleitungen erhalten; DE/EN, Suche, Verbindungen und Sitemap gemeinsam aktualisieren. Nicht automatisch löschen oder Namen ohne Prüfung gleichsetzen.

### Beziehungsbeschriftungen

Bestehende `related`-IDs priorisieren redaktionelle Verbindungen. Optional enthält `relationship_labels` ein Objekt von Ziel-ID auf sprachspezifische Beschriftung. Die Zuordnung wird in `data.json` und `data-en.json` jeweils in der passenden Sprache gepflegt. Beschriftungen sind derzeit für Benioff, Musk, Salesforce und den X-Beziehungsknoten angelegt.

Auf diesen Seiten heißen nicht näher beschriftete explizite Verbindungen „Redaktionell verknüpft“; automatisch über gemeinsame Tags gefundene Vorschläge heißen „Thematisch ähnlich · Vorschlag“. Eine solche Nähe belegt keine formale Beziehung. Weitere Seiten bleiben bis zur redaktionellen Bearbeitung beim bisherigen Layout. Aussagen zu tatsächlichen Beziehungen müssen durch passende Quellen belegbar und, soweit veränderlich, zeitlich eingeordnet sein.

## Bauen und prüfen

1. Vollständigen, sauberen Repository-Checkout verwenden; `scripts/build-nodes.py` kann veraltete generierte Knotendateien entfernen. Nie auf einem unvollständigen Produktionsspiegel ausführen.
2. DE- und EN-Daten gemeinsam ändern, IDs und `related`-/`relationship_labels`-Ziele prüfen. IDs und öffentliche URLs erhalten.
3. `python3 scripts/duplicate_report.py` für den Prüfkandidatenbericht ausführen.
4. `python3 scripts/build-nodes.py --lastmod JJJJ-MM-TT` erzeugt Knotenseiten, Verzeichnisse, Sitemap und ggf. Nachrichtenboxen. Änderungen an Sitemap und Nachrichten sorgfältig prüfen; keine fremden oder späteren Inhalte überschreiben.
5. `node scripts/test_search.cjs` ausführen und generierte Seiten sowie Links auf DE und EN kontrollieren. Git-Diff, CI/Vercel-Vorschau und nach autorisiertem Deploy die Produktionsdomain prüfen.

## Offen

- Der Bericht ist eine Priorisierungshilfe, keine Freigabe zur Zusammenführung.
- Beziehungsbeschriftungen schrittweise um weitere quellengestützte Knoten ergänzen.
- Der tägliche Abgleich von Benioffs vollständiger X-Following-Liste ist nicht eingerichtet: Der direkte Zugriff lieferte HTTP 403. Vor einem verlässlichen Monitoring ist ein autorisierter, geeigneter Datenzugang nötig; keine vollständige Liste aus einzelnen Suchtreffern ableiten.
