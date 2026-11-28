# Nextcloud Metrics – Entwicklungspaket

**Projekt:** Nextcloud Metrics · **Ziel:** App 1.0

**Konzeptquelle:** SRC-001, Konzept 1.0 vom 27.11.2026; SRC-002 Entscheidung E-01, SRC-003 Entscheidung E-07 und Abnahme TASK-001 vom 28.11.2026 · **Paket:** 1.2 · **Datum:** 28.11.2026

**Status:** vorläufig (`provisional`), prüfbereite Soll-Planung; kein Implementierungs- oder Freigabenachweis.

## Einstieg

Dieses Paket übernimmt ausschließlich das übergebene Nextcloud-Metrics-Konzept v1.0 (vollständige Kopie in `quellen/`). Ziel: eine Admin-only-App mit physischer Dateisystemübersicht, Benutzeranzahl und Quotas, 15-Minuten-Cache, parallelen HTTP-Modulen und AppData-Fallback. Keine externe Metriken-API, keine Hintergrundjobs, kein Object Storage in v1. Strikte vollständige Aktualisierung bleibt verbindlich. Die 19 Original-Muss-Anforderungen wurden übernommen; vier ergänzende Anforderungen konkretisieren Konzeptdetails und Vorschläge. Keine Codeänderung oder Produkt-/Releasefreigabe.

## Inhalt

| Datei | Inhalt |
|---|---|
| 01-entwicklungsplan.md | Ziele, alle Anforderungen, Architektur, Daten-/Schnittstellenmodell, Sicherheit und Entscheidungen |
| 02-implementierungsplan.md | 29 Aufgaben, konkrete Umsetzung, 21 Testentwürfe, Betrieb und Done |
| 03-vorgehensplan.md | Entwicklungsmodell, Rollen, Review, Änderungs- und Qualitätsverfahren |
| 04-projektplan.md | 8 Meilensteine, Risiken, Ressourcen und Gates |
| 05-ablaufplan.md | Task-DAG, Wellen, Vorgänger/Nachfolger und Freigaben |
| 06-programmablaufplan.md | 9 PAP-Flows mit Entscheidungen, Fehler-/Abbruchpfaden |
| plan.json / plan.schema.json | Strukturierter Datenvertrag und Validierungsschema |
| traceability.csv / task-order.json | REQ→TASK/TEST/MS/FLOW/BLOCK, topologische Wellen |
| pap/ | Mermaid/DOT und SVG (Rendererstatus siehe validation.json) |
| AGENT_README.md | Anbieterneutrale Arbeitsanweisung |
| qualitaetsbericht.md / validation.json | Fachliche Prüfung und automatisierte Strukturprüfung |
| manifest.json | SHA-256 und Größe aller enthaltenen Dateien außer Manifest |
| quellen/nextcloud-metrics-konzept-v1.md | Vollständiger autorisierter Ausgangstext |
| nachweise/ | Statusbericht, Dossiers TASK-001–004/006, Testprotokoll, Entscheidungsbedarf E-01–E-07 |
| prototypes/ | Wegwerf-Prototypen, Docker-Labor und Rohdaten der Nachweise (nicht im Manifest) |

## Planungsreife und Start

Paket 1.1: Machbarkeitsnachweise TASK-001–004 in `nachweise/` (Prototypen in `prototypes/`); Entscheidung E-01 als DEC-031 eingearbeitet (nie initialisierte Konten erhalten einen eigenen Status statt eines Verbrauchswerts). Vorläufig: BLOCK-001 (Quota-Verbrauch ohne Initialisierung; fachlich geklärt, Gate-Abnahme offen), BLOCK-002 (atomare gemeinsame Koordination trotz AppData/Cacheverlust) und BLOCK-003 (vollständige Enumeration) sind offen. Keine stillschweigende Lockerung. Paket 1.2: Entscheidung E-07 als DEC-032 eingearbeitet (App-ID `metrics`, Name „Metrics“, AGPL-3.0-or-later, Englisch/Deutsch, GitHub Releases) und TASK-001 abgenommen (SRC-003); App-Grundgerüst TASK-007 unter `metrics/`. O-04/O-05: Freigabematrix (E-06), Zeit-/Last-/Retentionprofil und Layout noch zu entscheiden. Beginne nach Auftrag mit TASK-001 und TASK-006; danach TASK-002/003/004 als Machbarkeits-Gates. Unabhängige Arbeiten nur beauftragt, blockierte Tasks nicht umsetzen. Lese zuerst dieses README, dann `AGENT_README.md`, `plan.json`, Entwicklungs-/Implementierungsplan, die relevanten Tests/Flows und die Reihenfolge. Strukturprüfung ist kein Laufzeittest. Keine externen Quellen in diesem Planungslauf neu verifiziert; die Konzept-Referenzen sind Ausgangshinweise, vor Implementierung an stabilen Tags prüfen.
