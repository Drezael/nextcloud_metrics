# 04 – Projektplan

**Projekt:** Nextcloud Metrics · **Ziel:** App 1.0

**Konzeptquelle:** SRC-001, Konzept 1.0 vom 27.11.2026; SRC-002 Entscheidung E-01, SRC-003 Entscheidung E-07 und Abnahme TASK-001 vom 28.11.2026 · **Paket:** 1.2 · **Datum:** 28.11.2026

**Status:** vorläufig (`provisional`), prüfbereite Soll-Planung; kein Implementierungs- oder Freigabenachweis.

## Projektauftrag und Erfolgskriterien

Die App soll ausschließlich globalen Nextcloud-Administratoren eine übersichtliche, schnelle und transparent aktualisierte Ansicht der physischen Kapazität des Dateisystems des Datenverzeichnisses, der Anzahl aller Benutzer sowie ihrer logischen Quotas bieten. Physische Auslastung und Quota-Verbrauch werden bewusst getrennt. Auch deaktivierte und nie angemeldete Konten aller über Nextcloud verfügbaren Backends gehören in die Erfassung. Globale Admins lesen und lösen Aktualisierungen aus; Betreiber installieren/konfigurieren Nextcloud, aber keine gesonderten Erfassungsdienste. Gruppenadministratoren, delegierte Admins ohne globale Rechte und normale Benutzer haben keinen Zugriff. Die App verändert keine Benutzer- oder Core-Daten.

Der MVP ist der volle bestätigte v1-Umfang, nicht eine reduzierte Demonstration: Cache zuerst, 15 Minuten, parallele unabhängige HTTP-Module, begrenzte Quota-Stapel, sofortige Teilergebnisse, gemeinsamer Erfolgstimestamp, Single-Flight und AppData-Fallback. Object Storage bleibt eine mögliche v2-Erweiterung über Provider-Vertrag. Nicht-Ziele:

- Object Storage in v1 (Provider-Vertrag vorbereitet)
- Historie, Export, externe Monitoring-/OCS-API, periodische Erfassung, Hintergrundjobs
- Externe Datenerfassungsdienste, Shell, rekursive Scans, direkte Core-Tabellenabfragen, eigene Cache-Datenbanktabellen
- Änderung oder Initialisierung von Benutzerkonten/Verzeichnissen, Quotas, Dateien oder Instanzkonfiguration

Projektlieferung: geprüfte App v1 mit vollständigem Quota-Dashboard, reproduzierbarem Paket, Freigabe-/Testnachweisen und Betriebsrunbook. Planungsauftrag ist nicht Implementierungsauftrag. Keine Releaseentscheidung ohne positive Machbarkeit und menschliche Abnahme.

## Phasen, Arbeitspakete und Meilensteine

Die acht Meilensteine folgen M-01–M-08 des Konzepts. Die Phasen sind logische Gates, keine kalendarischen Termine. Jeder MS gilt erst nach allen eigenen Aufgaben, positiven Gate-Kriterien und den abhängigen Vorleistungen als erreicht.

### MS-001 – API- und Versions-Gate

**Phase:** Machbarkeit API. **Ergebnis:** Nachweis Matrix, vollständige Enumeration und nebenwirkungsfreie Quota-Abfrage. **Rolle:** Architektur / QA. **Zeitrahmen:** Offen – relative Phase; keine Kalenderzusage, abhängig von Nachweisen und Kapazität.

Aufgaben: TASK-001, TASK-002, TASK-003.

Eintritt: relevante Vorgänger aus `task-order.json` abgeschlossen, beauftragt, Blocker soweit für die Aufgaben relevant aufgelöst. Austritt:
- Unterstützte Release-Tags und Backendfälle dokumentiert
- BLOCK-001 und BLOCK-003 mit reproduzierbaren Belegen aufgelöst oder Anforderungsänderung genehmigt

### MS-002 – Cache- und Locking-Gate

**Phase:** Machbarkeit Koordination. **Ergebnis:** Prototyp mit Cache und AppData, abgesicherte Zustandsablage. **Rolle:** Architektur / Betrieb. **Zeitrahmen:** Offen – relative Phase; keine Kalenderzusage, abhängig von Nachweisen und Kapazität.

Aufgaben: TASK-004, TASK-005.

Eintritt: relevante Vorgänger aus `task-order.json` abgeschlossen, beauftragt, Blocker soweit für die Aufgaben relevant aufgelöst. Austritt:
- Race-, Eviction-, Absturz- und Mehrknotentests bestanden
- BLOCK-002 aufgelöst; sichere Abbruchgrenze nachgewiesen

### MS-003 – Geschütztes App-Grundgerüst

**Phase:** Grundgerüst. **Ergebnis:** Installierbare Entwicklungs-App mit Admin-Gate und Verträgen. **Rolle:** Backend / Security. **Zeitrahmen:** Offen – relative Phase; keine Kalenderzusage, abhängig von Nachweisen und Kapazität.

Aufgaben: TASK-006, TASK-007, TASK-008, TASK-009.

Eintritt: relevante Vorgänger aus `task-order.json` abgeschlossen, beauftragt, Blocker soweit für die Aufgaben relevant aufgelöst. Austritt:
- App-ID/Lizenz/Versionsmatrix festgelegt
- Admin-Gate, CSRF, No-Store, Routenverträge geprüft

### MS-004 – Metrikmodule

**Phase:** Metrikmodule. **Ergebnis:** Storage-, Benutzer- und Quota-Adapter mit unabhängigen Ergebnisobjekten. **Rolle:** Backend / QA. **Zeitrahmen:** Offen – relative Phase; keine Kalenderzusage, abhängig von Nachweisen und Kapazität.

Aufgaben: TASK-010, TASK-011, TASK-012.

Eintritt: relevante Vorgänger aus `task-order.json` abgeschlossen, beauftragt, Blocker soweit für die Aufgaben relevant aufgelöst. Austritt:
- Datensicht geprüft; keine Seiteneffekte
- Fehlerfälle und alle vereinbarten Backends abgedeckt

### MS-005 – Cache und Refresh-Koordinator

**Phase:** Koordination. **Ergebnis:** Instanzweiter Cache, Fallback, Claims, Commit und Abschluss. **Rolle:** Backend / QA. **Zeitrahmen:** Offen – relative Phase; keine Kalenderzusage, abhängig von Nachweisen und Kapazität.

Aufgaben: TASK-013, TASK-014, TASK-015, TASK-016, TASK-017, TASK-018, TASK-019.

Eintritt: relevante Vorgänger aus `task-order.json` abgeschlossen, beauftragt, Blocker soweit für die Aufgaben relevant aufgelöst. Austritt:
- Atomare Zustandsübergänge und Abbruch belegt
- 15-Minuten-Regel und strikte Vollständigkeit getestet

### MS-006 – Dashboard

**Phase:** Frontend. **Ergebnis:** Progressives UI, Tabelle und Bedienungszustände. **Rolle:** Frontend / Produktverantwortung. **Zeitrahmen:** Offen – relative Phase; keine Kalenderzusage, abhängig von Nachweisen und Kapazität.

Aufgaben: TASK-020, TASK-021, TASK-022.

Eintritt: relevante Vorgänger aus `task-order.json` abgeschlossen, beauftragt, Blocker soweit für die Aufgaben relevant aufgelöst. Austritt:
- Cache zuerst; Teilergebnisse sichtbar; kein Erfassungsaufruf beim Filtern
- Admin-Sitzung, Bedienbarkeit und Fehlerzustände geprüft

### MS-007 – Qualitätssicherung

**Phase:** Integration und Tests. **Ergebnis:** Nachweismatrix aus Integration, Security, Last und Regression. **Rolle:** QA / Security. **Zeitrahmen:** Offen – relative Phase; keine Kalenderzusage, abhängig von Nachweisen und Kapazität.

Aufgaben: TASK-023, TASK-024, TASK-025, TASK-026, TASK-027.

Eintritt: relevante Vorgänger aus `task-order.json` abgeschlossen, beauftragt, Blocker soweit für die Aufgaben relevant aufgelöst. Austritt:
- Alle Muss-Tests bestanden; keine offenen Release-Blocker
- Ressourcen-/Timeoutprofil und Sicherheitsreview freigegeben

### MS-008 – Release und Pilot

**Phase:** Release und Betrieb. **Ergebnis:** Reproduzierbares App-Paket, Runbook, Pilot-/Rollbacknachweis. **Rolle:** Release / Betrieb. **Zeitrahmen:** Offen – relative Phase; keine Kalenderzusage, abhängig von Nachweisen und Kapazität.

Aufgaben: TASK-028, TASK-029.

Eintritt: relevante Vorgänger aus `task-order.json` abgeschlossen, beauftragt, Blocker soweit für die Aufgaben relevant aufgelöst. Austritt:
- Unterstützte Versionen erneut geprüft, Lizenz und Paket geprüft
- Pilotabnahme, Rückfall und menschliche Release-Freigabe

## Ressourcen, Rollen und Zuständigkeiten

Alle Rollen sind unbesetzt; keine Personen oder Kapazität zugesagt. Benötigte Kompetenzen und Ressourcen:

| Rolle | Verantwortet | Ressource |
|---|---|---|
| Produktverantwortung | Scope, UI/Lizenz, Änderungs- und Abnahmeentscheidungen | Freigabeberechtigung, Fachfeedback |
| Architektur/Backend | M-01/M-02, AppFramework, Cache, Quota-Lesepfad | PHP/Nextcloud, API-Quellcode pro Tag, isolierte Testserver |
| Frontend | Dashboard und UI-Vertrag | Vue/Nextcloud UI, Browser-Tests |
| QA/Security | Nachweise, Race-/Last-/Security-Tests | Mehrere Sitzungen/Prozesse, Backend- und Cache-Profile, Fault-Injection, synthetische Daten |
| Betrieb/Build/Release | Matrix, Pilot, CI/Paket/Rollback | Build-Umgebung, zugelassene Repositories, Test-Volumes, Betreiberfreigabe |

Entwicklungs-/Testinstanzen müssen lokale und externe Benutzer-Backends sowie Cache mit/ohne verteilt, AppData und repräsentative Mounts abdecken. Exakte Kombinationen in TASK-001 festlegen. Kein Kauf neuer Ressourcen oder Produktionszugriff vorgesehen. Parallelisierung nur bei tatsächlich verfügbarer Rolle.

## Aufwand, Termine und Budget

Kein Starttermin, keine Entwicklerkapazität, kein Budget und keine belastbare Aufwandshistorie vorgegeben. Deshalb Schätzungen pro Task offen, nicht null. Nach TASK-001–004 Prototypergebnisse und tatsächliche Testmatrix als Basis für Aufwandsschätzung in Personentagen erfassen. Je Arbeitspaket Best-/wahrscheinlichen-/Worst-Case diskutieren, Review/Test/Fehlerkorrektur berücksichtigen; zusätzlich explizite Risikoreserve für externe Backends, Locking und Versionsunterschiede. Personentage aufsummieren erst wenn Werte vorliegen; Kalenderdauer aus verfügbaren Kapazitäten und Abhängigkeitswellen ableiten, inklusive Gate-/Review-Wartezeiten. Kein quantitativer kritischer Pfad ohne Dauer/Kapazität. O-04: Lastprofil und Testaufwand TASK-005/026 konkretisieren; O-05: Release-/Lizenzaufwand nach TASK-006. Betriebliche Kosten unbekannt, Nutzung vorhandener Nextcloud-Infrastruktur beabsichtigt, mögliche Testressourcen vorab abstimmen.

## Risiken, Abhängigkeiten und Blocker

| Risiko | Ursache / Auswirkung | Wahrscheinlichkeit / Schwere (qualitative Planung) | Maßnahme / Frühindikator | Rolle |
|---|---|---|---|---|
| RISK-001 | Quota-Leseweg erzeugt Ordner oder ist nicht verfügbar; Konten verändert oder dauerhaft kein vollständiger Cache | high / high | Versions-/Backend-Probe, vorher/nachher Zustand; kein ungeprüftes getUserFolder(), null statt erfundener Null; Trigger: Nicht initialisiertes Konto oder nicht belegbarer Leseweg | Backend / QA |
| RISK-002 | Backend-Enumeration unvollständig oder veränderlich; Zähler und Quota-Liste widersprechen sich; Konten fehlen | high / high | Vollständiger Seitenlauf, eindeutige UID, Abdeckungsnachweis, Abgleich; Trigger: Doppelte Seiten, fehlende Backends, UID-Mengendifferenz | Backend / QA |
| RISK-003 | Eviction, AppData-Teilwrite, Größenlimit; Verlorene Ergebnisse oder falsche Frische | medium / high | Immutable Blöcke, Integrität, Manifest-Veröffentlichung, Erkennung von Datenverlust; kontrollierter Neuaufbau; Trigger: Fehlender Block oder CRC/Schema-Fehler | Backend / Betrieb |
| RISK-004 | Rennen bei Sperren, Timeout und alten Antworten; Doppelarbeit oder Überschreiben neuer Generation | high / high | Koordinationsprototyp mit Fault-Injection, atomare Claims, Fencing, sichere Ablaufgrenzen; Trigger: Zwei aktive Generationen oder verspäteter Commit | Architektur / QA |
| RISK-005 | PHP-/Proxy-Timeout oder LDAP-Last; UI hängt, Daten unvollständig, Serverlast | medium / high | Session-Lock prüfen, begrenzte Stapel und Polling, Profilmessungen, kontrollierte Fehler; Trigger: p95/Memory/Timeout über vereinbartem Profil | Backend / Betrieb |
| RISK-006 | Mount- oder Quota-Semantik verfälscht Kapazität; Irreführende Instanzmetriken | medium / medium | Prozesssicht kennzeichnen, Mountfälle testen, kein Ersatzpfad; Trigger: Unplausible Werte oder Object Storage erkannt | Backend / Betrieb |
| RISK-007 | Metriken durch ungeschützte Routen/Logs offengelegt; Datenschutzverletzung | medium / high | Adminprüfung, Sitzung/CSRF, No-Store, Escape, keine öffentliche Ablage, minimale Logs; Trigger: Normalbenutzer erhält Cache oder UID im Log | Security / QA |
| RISK-008 | Versionsbruch oder unzulässige interne API; Release inkompatibel | medium / high | Offizielle Wartungsmatrix, Tags statt master, Adapter, automatisierte Tests; Trigger: API-Signatur oder Middleware verändert | Architektur / QA |
| RISK-009 | Dauerhaft fehlender Quota-Wert bei striktem Erfolg; Cache bleibt ungültig, Last bei wiederholtem Öffnen | medium / high | Fehler sichtbar, kein Retry-Loop, Änderungsentscheidung falls nicht lösbar; DEC-031: nie initialisierte Konten sind kein fehlender Wert mehr – verbleibend bei Backend-Ausfall, ungescannten Werten oder nicht unterstützter Quota-Semantik; Trigger: Erneuter unvollständiger Durchlauf trotz erreichbarer Backends | Produktverantwortung / Backend |
| RISK-010 | Referenz-App unzulässig kopiert oder Lizenz nicht festgelegt; Release-/Lizenzrisiko | low / high | Eigenständige UI und Lizenz-/Assetprüfung vor Freigabe; seit Paket 1.2 Identität und Lizenz festgelegt (DEC-032), keine Fremdassets übernommen; Abhängigkeitslizenzen in TASK-025 prüfen.; Trigger: Unklare Herkunft von Code, Assets oder Name | Produktverantwortung / Review |

**BLOCK-001 – offen:** O-01: Nebenwirkungsfreier Verbrauchs-Leseweg für alle geforderten Benutzer je Version/Backend. Fachlich durch DEC-031 geklärt (nie initialisierte Konten = eigener Status); technischer Nachweis TASK-003 (Leseweg C1, Database/LDAP, 33/34/35) liegt vor; Gate-Abnahme MS-001 ausstehend. Quota-Implementierung, Abschluss und Freigabe bis zur Gate-Abnahme blockiert; unbekannte/fehlerhafte Werte verhindern weiterhin strikten Erfolg. Klärung: TASK-003; betroffene Anforderungen: REQ-004, REQ-005, REQ-012, REQ-016, REQ-017, REQ-019; blockierte Aufgaben: TASK-012, TASK-016, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

**BLOCK-002 – offen:** O-02: Instanzweite Atomarität und sichere AppData-Koordination trotz Eviction und Ausfall nicht belegt. Cache/Refresh-Implementierung und Integration blockiert; ohne sicheren Mechanismus kein Refresh. Klärung: TASK-004; betroffene Anforderungen: REQ-007, REQ-010, REQ-011, REQ-012, REQ-013, REQ-014, REQ-015, REQ-023; blockierte Aufgaben: TASK-005, TASK-013, TASK-014, TASK-015, TASK-016, TASK-017, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

**BLOCK-003 – offen:** O-03: Vollständige Enumeration für alle verfügbaren Backends nicht belegt. Inventar, Count und Quota-Abschluss nicht freigabefähig; keine Abdeckung durch Count allein. Klärung: TASK-002; betroffene Anforderungen: REQ-003, REQ-004, REQ-012, REQ-016, REQ-019; blockierte Aufgaben: TASK-011, TASK-016, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

Externe Abhängigkeiten: gepflegte Nextcloud-Release-Tags, zugängliche und zulässige Benutzer-/Quota-Schnittstellen, kompatible PHP-/DB-/Cache-/UI-Kombinationen und Locking-/AppData-Eigenschaften. O-04 und O-05 sind offene Festlegungen mit TASK-001/005/006/026 als Ermittlungsaufgaben; der Identitäts-/Lizenzteil von O-05 ist seit Paket 1.2 durch DEC-032 entschieden. Ohne positive Release-Gate-Kriterien keine Auslieferung.

## Steuerung, Freigaben und Übergabe

Status pro Meilenstein anhand konkreter Lieferobjekte, keine Prozentangabe ohne belastbare Basis. MS-001/002 erfordern dokumentierte positive Prototypergebnisse oder explizit geändertes Konzept; negative Ergebnisse verhindern abhängige Umsetzung. MS-003–006: Modul-/Vertragsreviews, MS-007: vollständiger Test- und Security-Nachweis, MS-008: Pilot/Rückfall und menschliche Abnahme. Produktverantwortung bestätigt Scope/Design; Architektur/QA bestätigen technische Nachweise; Security und Betrieb bestätigen Schutz/Einführung. Bei Konflikten Entscheidung dokumentieren und alle Pläne aktualisieren; keine stille Freigabe. Release-Artefakt, Hash, Versionsmatrix, Runbook, Testprotokoll und bekannte Grenzen an Betrieb übergeben. Projektabschluss erst nach Abnahme. Paket 1.0: Erstplanung aus SRC-001; keine Tests der Anwendung durchgeführt.
