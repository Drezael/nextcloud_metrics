# TASK-006 – App-Identität, Lizenz und UI-Referenz

**Status:** **Identität, Lizenz, Sprachen und Release-Kanal am 28.11.2026 freigegeben** (E-07 → DEC-032, SRC-003): ID `metrics`, Name „Metrics“, AGPL-3.0-or-later, EN + DE, GitHub Releases. UI-Briefing (Abschnitt 5) bleibt Entwurf (DEC-027 offen für UI-Details/Referenzvergleich). Kein Upload, keine Veröffentlichung.
**Bezug:** REQ-020, REQ-021, REQ-017 · DEC-027 (open) · RISK-010, RISK-007 · TEST-017 (nicht ausgeführt) · MS-003

## 1. Referenz-App „ownCloud Metrics“ (Schritt 1, nur lesend)

Geprüft am 27.11.2026:

| Quelle | Ergebnis |
|---|---|
| `https://github.com/owncloud/metrics` (HTML und REST-API) | **404 – nicht öffentlich auffindbar** |
| `https://marketplace.owncloud.com/apps/metrics` | **404** |
| Suche in der Organisation `owncloud` | wegen GitHub-API-Ratelimit (anonym) nicht abschließend |

**Befund:** Die Referenz konnte weder visuell noch lizenzrechtlich geprüft werden. Möglich ist, dass es sich um eine nicht öffentliche (Enterprise-)App handelt – **nicht verifiziert**. Es wurde kein Code, kein Icon und kein Layout übernommen; es liegt auch nichts davon vor. Konsequenz: Das UI wird vollständig eigenständig aus Konzept 7.6 abgeleitet; ein Referenzvergleich (TEST-017) ist nur möglich, wenn die Produktverantwortung legalen Zugang (Screenshots/Lizenztext) bereitstellt.

## 2. App-ID und Name (Vorschlag)

Kollisionsprüfung 27.11.2026 gegen den Nextcloud-App-Store-Katalog (`apps.nextcloud.com/api/v1/apps.json`) und die mitgelieferten Core-Apps der Tags 33.0.11/34.0.6/35.0.3: frei sind u. a. `metrics`, `nextcloud_metrics`, `storage_metrics`, `quota_metrics`, `instance_metrics`, `admin_metrics`. Keine App mit „metric“ im Namen im Store.

| Option | Bewertung |
|---|---|
| ID `instance_metrics`, Anzeigename „Metrics“ (Navigation/Titel laut Konzept 7.6) | **Vorschlag**: beschreibend, kein Markenbestandteil, kollisionsfrei |
| ID `metrics` | kurz, aber sehr generisch (Kollisionsrisiko künftig) |
| Name „Nextcloud Metrics“ | **Markenrisiko**: Nutzung von „Nextcloud“ im Produktnamen ist durch die Markenrichtlinien von Nextcloud beschränkt – vor Verwendung prüfen lassen (RISK-010) |

## 3. Lizenz (Vorschlag)

**AGPL-3.0-or-later** (SPDX-Header, REUSE-konform), wie für Nextcloud-Server und die meisten Nextcloud-Apps üblich; eine abweichende Lizenz (z. B. MIT/Apache-2.0) ist möglich, muss aber mit den genutzten Abhängigkeiten (u. a. `@nextcloud/vue`, AGPL) verträglich sein – rechtliche Prüfung durch zuständige Rolle (TASK-025). Keine Drittassets ohne geklärte Lizenz.

## 4. Sprachen, Release-Kanal, Rechte (Vorschlag)

- Quelltexte Englisch, Übersetzung Deutsch in v1; weitere Sprachen nach Bedarf (l10n-Struktur von Beginn an).
- Release-Kanal – Optionen: (a) nur interne Auslieferung als signiertes Tarball an Betreiber, (b) Nextcloud App Store (erfordert Store-Konto und App-Signaturzertifikat), (c) GitHub Releases. Vorschlag: (a) für Pilot, (b) erst nach Pilotabnahme entscheiden.
- Repository: Remote `github.com/Drezael/nextcloud_metrics` vorhanden; Build-/Release-Berechtigungen, Branch-/CI-Politik **ungeklärt**.

## 5. Eigenständiges UI-Briefing (Entwurf, keine Referenzübernahme)

Grundlage ausschließlich Konzept 7.6 und Nextcloud-Komponenten (`@nextcloud/vue`, Version laut Matrix):

1. **Kopfzeile:** Titel „Metrics“, „Letzte vollständige Aktualisierung: <Zeit>“, Frische-Badge mit Text (Aktuell / Veraltet / Unvollständig / Nicht verfügbar – nie nur Farbe), Schaltfläche „Aktualisieren“ (während Lauf deaktiviert mit Fortschrittstext).
2. **Übersicht:** Karte „Dateisystem des Datenverzeichnisses“ mit Gesamt / Belegt / Frei und Balken (Prozent als Text); Karte „Benutzer“ mit Anzahl und Vollständigkeitskennzeichen („vorläufig“).
3. **Benutzertabelle:** Suche, Spalten UID, Anzeigename, Status, Gesamtquota, Belegt, Frei, Auslastung (Balken bis 100 % gedeckelt, Zahl > 100 % sichtbar), Paginierung; „Unbegrenzt“ und „Nicht verfügbar“ als Text; Sortierung nach Rohwerten (DEC-030).
4. **Zustände:** Modulweise Ladeanzeigen, Fehlermeldung mit Zeitpunkt der letzten erfolgreichen Erfassung, Tabelle „unvollständig“ markiert.
5. **Qualität:** Nextcloud-Theme, Hell/Dunkel, responsiv, Tastaturfokus, lokalisierte Zahlen/Einheiten.

Nie initialisierte Konten zeigen gemäß DEC-031 (E-01, Option B) den Text „Nicht initialisiert – kein Speicher angelegt“ in den Spalten Belegt/Frei/Auslastung (kein Zahlenwert, kein Balken); Gesamtquota wird angezeigt.

## 6. Abnahmekriterium

„Keine ungeklärten Assets oder Lizenzübernahmen; Name und Releasekanal dokumentiert“ → Assets: keine übernommen (erfüllt); Name, Lizenz und Releasekanal: **freigegeben und dokumentiert (DEC-032)** ⇒ Abnahmekriterium erfüllt. Offen bleiben die Repository-/Release-Berechtigungen (Schritt 3) und die Freigabe des UI-Briefings vor TASK-020/021. TASK-007 wurde danach umgesetzt ([TASK-007](TASK-007-grundgeruest.md)).
