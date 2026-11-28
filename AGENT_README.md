# Übergabe für Menschen und Entwicklungsagenten

**Projekt:** Nextcloud Metrics · **Ziel:** App 1.0

**Konzeptquelle:** SRC-001, Konzept 1.0 vom 27.11.2026; SRC-002 Entscheidung E-01, SRC-003 Entscheidung E-07 und Abnahme TASK-001 vom 28.11.2026 · **Paket:** 1.2 · **Datum:** 28.11.2026

**Status:** vorläufig (`provisional`), prüfbereite Soll-Planung; kein Implementierungs- oder Freigabenachweis.

## Verbindlicher Arbeitskontext

Lies README, SRC-001 (`quellen/nextcloud-metrics-konzept-v1.md`), `plan.json` und Schema. A-01–A-19 sowie Q00–Q17 sind bestätigte Grundlage; `proposed` ist keine Freigabe; `open` und offene BLOCKs nicht stillschweigend entscheiden. Kein Zugriff auf Erinnerungen oder weitere Chats erforderlich. Plan ist Greenfield-Sollzustand, keine Behauptung vorhandenen Codes. Prüfe tatsächlichen Ist-Stand und Auftrag, bevor du Änderungen vornimmst.

## Auswahl eines Auftrags

1. Wähle nur explizit beauftragte TASK-ID. Prüfe `task-order.json` (DAG, keine Zeit-/Ressourcenfreigabe), Vorgänger, `blocked` und REQ-/DEC-/RISK-Referenzen. Ein geplanter Vorgänger ist nicht fertig.
2. Erste unabhängige Aufgaben: TASK-001 (Matrix) und TASK-006 (Identität/Design/Lizenz). TASK-002/003/004 sind die kritischen Nachweise, nicht die Produktionserfassung. TASK-005 erst nach positiver Koordinationsprüfung.
3. Lies `02-implementierungsplan.md` zum konkreten Task, relevante Tests und PAP-Detailflüsse. Prüfe Versionen, erlaubte API, Testumgebung und Acceptance. Mache kleine isolierte Änderungen; keine Produktivkonten, keine ungefragte Ausführung anderer Agenten, Installation/Release/Upload oder Änderungen außerhalb des Auftrags.
4. Beachte zwingend: keine direkte Core-DB-Abfrage, keine Shell-/Scans als Erfassungsweg, keine externen Dienste/API, keine Backgroundjobs, keine Konten-/Ordnerinitialisierung. Q17 erlaubt keinen Gesamterfolg bei dauerhaft fehlendem Benutzerwert; nie initialisierte Konten (kein Home-Mount) erhalten nach DEC-031 den eigenen Status „nicht initialisiert“ und gelten als erfasst – niemals als 0 und nie durch Initialisierung ermittelt. Nachweise und offene Entscheidungen: `nachweise/`. Fencing allein ist kein Nachweis exklusiver Arbeit.
5. Teste nur autorisierte isolierte Umgebungen. Notiere tatsächliche Testdaten/Tag/Build/Ergebnis. Fehlende Tests als nicht ausgeführt markieren. Bei inkompatiblem Nextcloud-API, fehlender UID-Abdeckung oder unsicherer Koordination: Blocker bleibt offen, unabhängige Arbeiten nach Auftrag, Entscheidung anfordern.

## Änderungen und Rückmeldung

Nicht in Eigenregie bestätigte Muss-Anforderungen abschwächen (z. B. „nur initialisierte Nutzer“, Cron, eigene Cache-DB, Mehrfachrefresh). Neue technische Vorschläge als solche mit REQ-/DEC-/RISK-/FLOW-/TEST-Auswirkungen dokumentieren und menschlich freigeben lassen. Nach Entscheidung IDs erhalten, Plan und alle abgeleiteten Dateien synchronisieren, neue Paketversion erstellen und formale Prüfungen wiederholen. Keine geheimen Daten in Artefakten.

Rückmeldung je Task: TASK-ID und tatsächlicher Status; Auftrag/Scope; geänderte Artefakte und Diff/Commit (falls vorhanden); eingehaltene Verträge und Abweichungen; tatsächlich ausgeführte Tests mit Ergebnis, Version und Reproduktion; nicht ausgeführte Tests; offene Risiken/Blocker und nötige menschliche Entscheidung; nächste zulässige Aufgaben. Produkt-/Releasefreigabe erfordert MS-007/008 Nachweise, Security-/Betriebsreview und menschliche Abnahme.
