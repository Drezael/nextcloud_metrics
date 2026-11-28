# 05 – Ablaufplan

**Projekt:** Nextcloud Metrics · **Ziel:** App 1.0

**Konzeptquelle:** SRC-001, Konzept 1.0 vom 27.11.2026; SRC-002 Entscheidung E-01, SRC-003 Entscheidung E-07 und Abnahme TASK-001 vom 28.11.2026 · **Paket:** 1.2 · **Datum:** 28.11.2026

**Status:** vorläufig (`provisional`), prüfbereite Soll-Planung; kein Implementierungs- oder Freigabenachweis.

## Startbedingungen und Ablaufübersicht

Start: Konzept 1.0 als bestätigte Fachgrundlage, Paket 1.0 vorläufig. Erforderlich sind Auftrag, Rollen/Repository-Zugang und isolierte Testumgebungen. Keine Codebasis vorgefunden oder getestet. Erst TASK-001 (Versionsmatrix) und TASK-006 (Identität/Lizenz/UI) beauftragen; TASK-002/003/004 folgen auf die Matrix. Nach unabhängigen Nachweisen Grundgerüst und Module; dann Integration und UI, Qualitätssicherung, Release/Pilot. Ende: vollständiger freigegebener Nachweis und sicherer Betrieb, nicht bloß erzeugtes ZIP. Bei nicht auflösbarem Gate nur unabhängige Aufgaben weiterführen; Produktverantwortung entscheidet explizit.

## Reihenfolge und Abhängigkeiten

Topologische Abhängigkeitswellen (entsprechen `task-order.json`, keine Kalender-/Ressourcenplanung). Jede Welle setzt die tatsächlich benötigten Vorgänger voraus, nicht notwendigerweise alle Aufgaben der vorherigen Welle. `blocked` bedeutet keine Freigabe zur Umsetzung; nach Klärung Modell und Plan aktualisieren.

| Welle | Potentiell parallele Aufgaben |
|---|---|
| 1 | TASK-001, TASK-006 |
| 2 | TASK-002, TASK-003, TASK-004, TASK-007 |
| 3 | TASK-005, TASK-008, TASK-009 |
| 4 | TASK-010, TASK-011, TASK-012, TASK-013, TASK-020 |
| 5 | TASK-014, TASK-015, TASK-021 |
| 6 | TASK-016, TASK-017 |
| 7 | TASK-018 |
| 8 | TASK-019 |
| 9 | TASK-022 |
| 10 | TASK-023, TASK-024, TASK-025, TASK-026 |
| 11 | TASK-027 |
| 12 | TASK-028 |
| 13 | TASK-029 |

| Task / Status | Direkte Vorgänger (Eintritt) | Ergebnis / Austritt | Direkte Nachfolger |
|---|---|---|---|
| TASK-001 Release- und API-Kompatibilitätsmatrix erstellen (planned) | –; Auftrag + aufgelöste Blocker | Versionsmatrix mit Quellen/Datum/Tags; Testumgebungsbeschreibung und API-Inventar; Jede offiziell gepflegte Hauptversion besitzt reproduzierbares Profil; keine ungeprüfte API-Zusage. | TASK-002, TASK-003, TASK-004, TASK-005, TASK-007 |
| TASK-006 App-Identität, Lizenz und UI-Referenz entscheiden (planned) | –; Auftrag + aufgelöste Blocker | Freigegebene Identitäts-/Lizenzentscheidung; Eigenständiges UI-Briefing; Keine ungeklärten Assets oder Lizenzübernahmen; Name und Releasekanal dokumentiert. | TASK-007 |
| TASK-002 Vollständiges Benutzerinventar prototypisch verifizieren (planned) | TASK-001; Auftrag + aufgelöste Blocker | BLOCK-003-Nachweisdossier; Empfohlener Inventarvertrag und Testfixtures; Erwartete UID-Menge und erfasste UID-Menge identisch je geprüftem Backend; keine stillen Auslassungen; sonst Blocker bleibt offen. | TASK-011 |
| TASK-003 Nebenwirkungsfreien Quota-Leseweg nachweisen (planned) | TASK-001; Auftrag + aufgelöste Blocker | BLOCK-001-Nachweisdossier pro Version und Backend; Quota-Vertragsmatrix und negative Fixtures; Alle geforderten Werte ohne verbotene Seiteneffekte belegt; sonst keine Freigabe und keine Ersetzung durch 0. | TASK-012 |
| TASK-004 Instanzweite Koordination und AppData atomar prototypisieren (planned) | TASK-001; Auftrag + aufgelöste Blocker | BLOCK-002-Prototyp und Race-/Crash-Nachweis; Entscheidungsprotokoll Koordination, Fallback und sichere Übernahme; Genau eine aktive Generation, keine doppelten Claims, kein alter Commit; ohne gemeinsame sichere Sperre verweigert App den Start. | TASK-005, TASK-013, TASK-015 |
| TASK-007 Entwicklungs-App und Build-Gerüst aufsetzen (planned) | TASK-001, TASK-006; Auftrag + aufgelöste Blocker | App-Gerüst und Build-Konfiguration; Installations-Smoke-Test; App installiert auf geprüften Entwicklungsprofilen; keine Produktivfreigabe; kein Erfassungsjob. | TASK-008, TASK-009 |
| TASK-005 Zeit- und Cache-Lebenszyklusprofile entwerfen (blocked) | TASK-001, TASK-004; Auftrag + aufgelöste Blocker | Vorläufiges Betriebsprofil und Messplan; offene Grenzwerte gekennzeichnet; Kein Timeout erlaubt Doppelarbeit; Frischegrenze bleibt 900 s; Retention und Löschung nachvollziehbar. | TASK-014, TASK-017, TASK-026 |
| TASK-008 Berechtigungen und geschützte UI-Routen umsetzen (planned) | TASK-007; Auftrag + aufgelöste Blocker | PageController, geschützte Controller-Routen und Security-Tests; Jede Route verweigert Nicht-Admin; Browsernavigation allein ist kein Schutz. Keine öffentliche Cache-Adresse. | TASK-019, TASK-020, TASK-025 |
| TASK-009 Typisierte Ergebnis- und UI-Verträge definieren (planned) | TASK-007; Auftrag + aufgelöste Blocker | Vertragsspezifikation, DTO-Unit-Tests und Schnittstellenbeispiele; Null/0/unlimited unterscheidbar; Fehlercode und Datenalter verfügbar; keine widersprüchlichen DTOs. | TASK-010, TASK-011, TASK-012, TASK-013, TASK-020, TASK-021 |
| TASK-010 Lokalen Storage-Provider implementieren (planned) | TASK-009; Auftrag + aufgelöste Blocker | LocalStorageProvider, Provider-Vertrag und Fixture-Tests; Lokale/NFS/SMB/Volume-Fälle entsprechen Prozesssicht; fehlerhafte Pfade und Object Storage liefern nicht verfügbar statt falscher Werte. | TASK-018, TASK-019 |
| TASK-011 Benutzerinventar und Benutzerzahl implementieren (blocked) | TASK-002, TASK-009; Auftrag + aufgelöste Blocker | UserBackendAdapter, UserMetrics und Inventarvertrag; Alle erwarteten UID enthalten, keine Doppelzählung; unvollständiger Backend-Lauf kann keinen Gesamterfolg erzeugen. | TASK-016, TASK-018 |
| TASK-012 Quota-Adapter und fachliche Normalisierung implementieren (blocked) | TASK-003, TASK-009; Auftrag + aufgelöste Blocker | QuotaAdapter und typisierte QuotaRow-Resultate; Semantik stimmt mit Nextcloud überein; Fehler pro UID isoliert; keinerlei Konto-/Ordneränderung. | TASK-016, TASK-018 |
| TASK-013 Cache-Backend-Vertrag und Nextcloud-Cache umsetzen (blocked) | TASK-004, TASK-009; Auftrag + aufgelöste Blocker | CacheBackendInterface, NextcloudCacheBackend und Blocktests; Eviction/Schemafehler invalidieren Frische; Instanz- und App-Isolation nachgewiesen. | TASK-014, TASK-015 |
| TASK-020 Dashboard-Shell und Storage-/User-Karten entwickeln (planned) | TASK-008, TASK-009; Auftrag + aufgelöste Blocker | Dashboard-Shell, Metrikkarten und UI-Tests; Keine Kopie von ownCloud; Cache-Daten sind ohne Refresh sichtbar; Zustände unterscheidbar. | TASK-021, TASK-022 |
| TASK-014 AppData-Fallback und Cache-Gültigkeit implementieren (blocked) | TASK-005, TASK-013; Auftrag + aufgelöste Blocker | AppDataCacheBackend, CacheManager und FreshnessEvaluator; Ohne verteilten Cache funktioniert Fallback nur mit sicherer Koordination; alter Erfolgstimestamp wird bei Fehler nicht erneuert; Cacheverlust wird erkannt. | TASK-016, TASK-017, TASK-018 |
| TASK-015 Refresh-Start und instanzweite Arbeitsclaims implementieren (blocked) | TASK-004, TASK-013; Auftrag + aufgelöste Blocker | RefreshCoordinator Start/Claim und Race-Tests; Parallele Klicks liefern gleiche Generation; keine doppelten Modul-/Batchclaims; keine ungesicherte Erfassung. | TASK-016, TASK-017, TASK-018, TASK-019 |
| TASK-021 Quota-Tabelle und Cache-basierte Navigation umsetzen (planned) | TASK-009, TASK-020; Auftrag + aufgelöste Blocker | QuotaTable-Komponente, Such-/Sortier-/Paging-Tests; Alle bestätigten Felder sichtbar, unbegrenzt korrekt; Filter/Seitenwechsel nur Cache-Lesen. | TASK-022 |
| TASK-016 Quota-Stapelverarbeitung und Ergebnis-Commit implementieren (blocked) | TASK-011, TASK-012, TASK-014, TASK-015; Auftrag + aufgelöste Blocker | QuotaMetrics, BatchScheduler und Commit-Mechanismus; Teilergebnisse sofort sichtbar; pro UID genau ein terminaler Status; alte Generation schreibt nicht; keine doppelte Arbeit. | TASK-018, TASK-019 |
| TASK-017 Abbruch, Lease und sichere Wiederaufnahme umsetzen (blocked) | TASK-005, TASK-014, TASK-015; Auftrag + aufgelöste Blocker | Timeout-/Recovery-Logik und Fault-Injection-Tests; Abbruch wird nach definierter Grenze erkannt; Button nach terminaler Antwort frei; neue Arbeit nicht vor Drain; alte Generation unveröffentlichbar. | TASK-018, TASK-019 |
| TASK-018 Strikte Abschlussprüfung und Publikation umsetzen (blocked) | TASK-010, TASK-011, TASK-012, TASK-014, TASK-015, TASK-016, TASK-017; Auftrag + aufgelöste Blocker | FinalizeService, Konsistenz-/Vollständigkeitstests; Nur vollständiger Erfolg erneuert Timestamp; dauerhaft fehlender oder unbekannter Benutzerwert führt zu ungültigem Cache, keine Retry-Schleife; „nicht initialisiert“ (DEC-031) verhindert Erfolg nicht. | TASK-019 |
| TASK-019 HTTP-Orchestrierung und Status-Endpunkte integrieren (blocked) | TASK-008, TASK-010, TASK-015, TASK-016, TASK-017, TASK-018; Auftrag + aufgelöste Blocker | Controller-Integration mit parallelen HTTP-Tests; Kein Modul wartet auf andere lange Session-Requests; kein Hintergrundjob, kein externer Endpoint. | TASK-022, TASK-023, TASK-024, TASK-025, TASK-026 |
| TASK-022 Progressive Aktualisierung und Multi-Admin-UI integrieren (blocked) | TASK-019, TASK-020, TASK-021; Auftrag + aufgelöste Blocker | RefreshClient, UI-Zustandsmaschine und E2E-Fixtures; Schnelle Module erscheinen vor langsamen; mehrere Admins teilen Lauf; Schließen startet keine Hintergrundarbeit. | TASK-023, TASK-024, TASK-025, TASK-026 |
| TASK-023 Funktions- und Integrationsregression ausführen (blocked) | TASK-019, TASK-022; Auftrag + aufgelöste Blocker | Reproduzierbares Testprotokoll mit Version/Fixture/Ergebnis; Alle Muss-Fälle bestehen; Abweichungen als Defekt oder offene Entscheidung, nicht als Erfolg. | TASK-027 |
| TASK-024 Race-, Recovery- und Fallback-Tests ausführen (blocked) | TASK-019, TASK-022; Auftrag + aufgelöste Blocker | Race-/Crash-/Recovery-Bericht und Nachweisdaten; Keine doppelten Claims, kein alter Commit, keine falsche Frische; bei unsicherer Sperre fail closed. | TASK-027 |
| TASK-025 Security-, Datenschutz- und Lizenzprüfung durchführen (blocked) | TASK-008, TASK-019, TASK-022; Auftrag + aufgelöste Blocker | Security-/Privacy-/Lizenzbericht mit Befunden und Retests; Keine ungeklärte kritische/hohe Sicherheitslücke; keine Metriken für Nicht-Admins; keine unerlaubte Datenübermittlung. | TASK-027 |
| TASK-026 Last- und Skalierungsprofil messen (blocked) | TASK-005, TASK-019, TASK-022; Auftrag + aufgelöste Blocker | Lasttestbericht, genehmigtes Betriebsprofil und offene Kapazitätsgrenzen; Keine unbeschränkten Requests oder Retry-Schleifen; sichere Koordination auch an Grenzen; konkrete Grenzwerte dokumentiert. | TASK-027 |
| TASK-027 Versionsmatrix und Freigabe-Gate zusammenführen (blocked) | TASK-023, TASK-024, TASK-025, TASK-026; Auftrag + aufgelöste Blocker | Freigabe-Dossier mit unterstützten Tags, Testmatrix und Entscheidungsliste; Alle bestätigten Muss-Anforderungen nachgewiesen; keine offenen BLOCK-001/002/003; fehlende Nachweise verhindern Release. | TASK-028 |
| TASK-028 Reproduzierbares Release-Artefakt vorbereiten (blocked) | TASK-027; Auftrag + aufgelöste Blocker | Release-Kandidat, Hash, Build-/Installnachweise; Reproduzierbare Version; nur geprüfte Hauptversionen; Install/Upgrade/Disable/Rückfall erfolgreich. | TASK-029 |
| TASK-029 Betriebsrunbook, Pilot und Rückfall abnehmen (blocked) | TASK-028; Auftrag + aufgelöste Blocker | Runbook, Pilot-/Rollbackprotokoll, Übergabecheckliste; Betreiber kann Fehler erkennen und sicher zurückfallen; keine Freigabe ohne dokumentierte Abnahme. | – |

## Parallelisierung und Engpässe

TASK-001/006 unabhängig. TASK-002/003/004 nach Matrix parallel, falls isolierte Fixtures und Rollen verfügbar sind; 004 erfordert Mehrprozess-/Mehrknoten-Test. TASK-007–009 nach Matrix/Identitätsentscheidung unabhängig von Backendnachweisen. Storage TASK-010 und UI-Shell/Tabelle TASK-020/021 dürfen gegen Verträge entwickelt werden. Keine Quota-Implementierung ohne BLOCK-001, keine Inventarimplementierung ohne BLOCK-003, keine Cache-/Koordinationsimplementierung ohne BLOCK-002. Ein gemeinsamer Merge-Punkt ist TASK-018 (alle Module/Cache/Claims/Recovery), dann 019 und 022. Tests 023–026 nach Integration potenziell parallel, Last-/Race-Tests bei gemeinsamem Testserver zeitlich isolieren. TASK-027 sammelt alle Nachweise; 028/029 danach. Engpass wahrscheinlich in API-/Locking-Nachweisen und Versions-/Backend-Matrix, aber nicht quantifiziert. Kein kritischer Pfad in Tagen ohne belastbare Dauer. Schleifen aus Defektbehebung werden als neue Review-/Testiterationen geplant, keine zyklischen Task-Abhängigkeiten.

## Prüf-, Freigabe- und Entscheidungspunkte

| Gate | Eintritt / Prüfung | Bei Erfolg | Bei Fehler |
|---|---|---|---|
| MS-001 | Unterstützte Release-Tags und Backendfälle dokumentiert; BLOCK-001 und BLOCK-003 mit reproduzierbaren Belegen aufgelöst oder Anforderungsänderung genehmigt | Meilenstein nach Review abnehmen, abhängige Aufgaben freigeben soweit andere Bedingungen erfüllt. | Befund/Defekt dokumentieren, betroffenen Task nacharbeiten oder explizite Konzeptentscheidung; kein Release. |
| MS-002 | Race-, Eviction-, Absturz- und Mehrknotentests bestanden; BLOCK-002 aufgelöst; sichere Abbruchgrenze nachgewiesen | Meilenstein nach Review abnehmen, abhängige Aufgaben freigeben soweit andere Bedingungen erfüllt. | Befund/Defekt dokumentieren, betroffenen Task nacharbeiten oder explizite Konzeptentscheidung; kein Release. |
| MS-003 | App-ID/Lizenz/Versionsmatrix festgelegt; Admin-Gate, CSRF, No-Store, Routenverträge geprüft | Meilenstein nach Review abnehmen, abhängige Aufgaben freigeben soweit andere Bedingungen erfüllt. | Befund/Defekt dokumentieren, betroffenen Task nacharbeiten oder explizite Konzeptentscheidung; kein Release. |
| MS-004 | Datensicht geprüft; keine Seiteneffekte; Fehlerfälle und alle vereinbarten Backends abgedeckt | Meilenstein nach Review abnehmen, abhängige Aufgaben freigeben soweit andere Bedingungen erfüllt. | Befund/Defekt dokumentieren, betroffenen Task nacharbeiten oder explizite Konzeptentscheidung; kein Release. |
| MS-005 | Atomare Zustandsübergänge und Abbruch belegt; 15-Minuten-Regel und strikte Vollständigkeit getestet | Meilenstein nach Review abnehmen, abhängige Aufgaben freigeben soweit andere Bedingungen erfüllt. | Befund/Defekt dokumentieren, betroffenen Task nacharbeiten oder explizite Konzeptentscheidung; kein Release. |
| MS-006 | Cache zuerst; Teilergebnisse sichtbar; kein Erfassungsaufruf beim Filtern; Admin-Sitzung, Bedienbarkeit und Fehlerzustände geprüft | Meilenstein nach Review abnehmen, abhängige Aufgaben freigeben soweit andere Bedingungen erfüllt. | Befund/Defekt dokumentieren, betroffenen Task nacharbeiten oder explizite Konzeptentscheidung; kein Release. |
| MS-007 | Alle Muss-Tests bestanden; keine offenen Release-Blocker; Ressourcen-/Timeoutprofil und Sicherheitsreview freigegeben | Meilenstein nach Review abnehmen, abhängige Aufgaben freigeben soweit andere Bedingungen erfüllt. | Befund/Defekt dokumentieren, betroffenen Task nacharbeiten oder explizite Konzeptentscheidung; kein Release. |
| MS-008 | Unterstützte Versionen erneut geprüft, Lizenz und Paket geprüft; Pilotabnahme, Rückfall und menschliche Release-Freigabe | Meilenstein nach Review abnehmen, abhängige Aufgaben freigeben soweit andere Bedingungen erfüllt. | Befund/Defekt dokumentieren, betroffenen Task nacharbeiten oder explizite Konzeptentscheidung; kein Release. |

**BLOCK-001 – offen:** O-01: Nebenwirkungsfreier Verbrauchs-Leseweg für alle geforderten Benutzer je Version/Backend. Fachlich durch DEC-031 geklärt (nie initialisierte Konten = eigener Status); technischer Nachweis TASK-003 (Leseweg C1, Database/LDAP, 33/34/35) liegt vor; Gate-Abnahme MS-001 ausstehend. Quota-Implementierung, Abschluss und Freigabe bis zur Gate-Abnahme blockiert; unbekannte/fehlerhafte Werte verhindern weiterhin strikten Erfolg. Klärung: TASK-003; betroffene Anforderungen: REQ-004, REQ-005, REQ-012, REQ-016, REQ-017, REQ-019; blockierte Aufgaben: TASK-012, TASK-016, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

**BLOCK-002 – offen:** O-02: Instanzweite Atomarität und sichere AppData-Koordination trotz Eviction und Ausfall nicht belegt. Cache/Refresh-Implementierung und Integration blockiert; ohne sicheren Mechanismus kein Refresh. Klärung: TASK-004; betroffene Anforderungen: REQ-007, REQ-010, REQ-011, REQ-012, REQ-013, REQ-014, REQ-015, REQ-023; blockierte Aufgaben: TASK-005, TASK-013, TASK-014, TASK-015, TASK-016, TASK-017, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

**BLOCK-003 – offen:** O-03: Vollständige Enumeration für alle verfügbaren Backends nicht belegt. Inventar, Count und Quota-Abschluss nicht freigabefähig; keine Abdeckung durch Count allein. Klärung: TASK-002; betroffene Anforderungen: REQ-003, REQ-004, REQ-012, REQ-016, REQ-019; blockierte Aufgaben: TASK-011, TASK-016, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

Relevante Test- und Entscheidungsbezüge stehen pro Task im Implementierungsplan. Beispiel: TEST-004/006/007/013 vor Koordinationsfreigabe (Prototypfälle, später vollständig wiederholen), TEST-009/010/019 vor Quota-/Inventarfreigabe. TEST-012/018 vor Produktfreigabe. O-04/O-05 über DEC-026/027 vor Release schließen. Freigabeverantwortung: jeweilige MS-Rolle plus Produktverantwortung und bei Betrieb/Security zuständige Rolle.

## Einführung, Rückfall und Abschluss

Nach MS-007: geprüfte Version, App-Metadaten, Lizenz und Build-Artefakt; TASK-028 installiert ausschließlich in freigegebenen isolierten Zielprofilen. TASK-029 Pilot mit Betreiber, Backup/Restore- und Deaktivierungsprobe, Störfälle dokumentieren. Kein Migrationsfenster festgelegt, keine Core-Datenmigration. Bei Störung Start weiterer Refreshes unterbinden, alte Arbeit sicher drainen, App deaktivieren und letzten geprüften Build bzw. Deinstallation nach Freigabe; Cache kontrolliert neu aufbauen. Kein Rückschreiben in Benutzerdateien. Abschlusscheck: REQ-/TEST-Nachweis vollständig, Blocker geschlossen oder genehmigte Planrevision, Versionsmatrix/Hash/Runbook übergeben, Pilot und Rückfall akzeptiert, bekannte Grenzen festgehalten. Bei neuem Versionsrelease erneute Matrixprüfung.
