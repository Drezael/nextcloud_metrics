# 01 – Entwicklungsplan

**Projekt:** Nextcloud Metrics · **Ziel:** App 1.0

**Konzeptquelle:** SRC-001, Konzept 1.0 vom 27.11.2026; SRC-002 Entscheidung E-01, SRC-003 Entscheidung E-07 und Abnahme TASK-001 vom 28.11.2026 · **Paket:** 1.2 · **Datum:** 28.11.2026

**Status:** vorläufig (`provisional`), prüfbereite Soll-Planung; kein Implementierungs- oder Freigabenachweis.

## Ziele und Geltungsbereich

Die App soll ausschließlich globalen Nextcloud-Administratoren eine übersichtliche, schnelle und transparent aktualisierte Ansicht der physischen Kapazität des Dateisystems des Datenverzeichnisses, der Anzahl aller Benutzer sowie ihrer logischen Quotas bieten. Physische Auslastung und Quota-Verbrauch werden bewusst getrennt. Auch deaktivierte und nie angemeldete Konten aller über Nextcloud verfügbaren Backends gehören in die Erfassung. Globale Admins lesen und lösen Aktualisierungen aus; Betreiber installieren/konfigurieren Nextcloud, aber keine gesonderten Erfassungsdienste. Gruppenadministratoren, delegierte Admins ohne globale Rechte und normale Benutzer haben keinen Zugriff. Die App verändert keine Benutzer- oder Core-Daten.

Der MVP ist der volle bestätigte v1-Umfang, nicht eine reduzierte Demonstration: Cache zuerst, 15 Minuten, parallele unabhängige HTTP-Module, begrenzte Quota-Stapel, sofortige Teilergebnisse, gemeinsamer Erfolgstimestamp, Single-Flight und AppData-Fallback. Object Storage bleibt eine mögliche v2-Erweiterung über Provider-Vertrag. Nicht-Ziele:

- Object Storage in v1 (Provider-Vertrag vorbereitet)
- Historie, Export, externe Monitoring-/OCS-API, periodische Erfassung, Hintergrundjobs
- Externe Datenerfassungsdienste, Shell, rekursive Scans, direkte Core-Tabellenabfragen, eigene Cache-Datenbanktabellen
- Änderung oder Initialisierung von Benutzerkonten/Verzeichnissen, Quotas, Dateien oder Instanzkonfiguration

Erfolg: alle bestätigten Anforderungen und Tests nachgewiesen; keine falsche Frische, keine Doppelarbeit, keine unberechtigte Sicht. Kein Produktivcode wurde geprüft oder geändert.

## Anforderungen und Randbedingungen

| REQ / Quelle | Priorität / Status | Anforderung | Abnahme |
|---|---|---|---|
| REQ-001 / A-01 | must / confirmed | Eigenständige App, eigener Navigationspunkt, nur globale Administratoren. Normalbenutzer und Gruppenadmins sehen die App nicht; direkte Requests werden verweigert. | Normalbenutzer und Gruppenadmins sehen die App nicht; direkte Requests werden verweigert |
| REQ-002 / A-02 | must / confirmed | Gesamtkapazität, belegter und verfügbarer physischer Speicher. Werte entsprechen der definierten Dateisystemsicht. | Werte entsprechen der definierten Dateisystemsicht |
| REQ-003 / A-03 | must / confirmed | Anzahl aller Benutzer der Instanz. Eindeutige Benutzerkennungen aller verfügbaren Backends werden berücksichtigt. | Eindeutige Benutzerkennungen aller verfügbaren Backends werden berücksichtigt |
| REQ-004 / A-04 | must / confirmed | Benutzerübersicht mit ID, Anzeigename, Status, Gesamtquota, Belegung und Restquota. Alle Felder je Benutzer sichtbar; unbekannte Werte nicht als Null dargestellt. | Alle Felder je Benutzer sichtbar; unbekannte Werte nicht als Null dargestellt; nachweislich nicht initialisierte Konten zeigen den Status „Nicht initialisiert“ statt eines Verbrauchswerts (DEC-031) |
| REQ-005 / A-05 | must / confirmed | Unbegrenztes Quota korrekt anzeigen. Gesamtquota und Restquota: Unbegrenzt; Belegung separat. | Gesamtquota und Restquota: Unbegrenzt; Belegung separat |
| REQ-006 / A-06 | must / confirmed | Suche, Sortierung, Paginierung, grafische Auslastung. Bedienung arbeitet ausschließlich auf Cache-Daten. | Bedienung arbeitet ausschließlich auf Cache-Daten |
| REQ-007 / A-07 | must / confirmed | Instanzweiter Cache, gemeinsame Gültigkeit von 900 Sekunden. Gültige Daten werden beim Öffnen ohne neue Erfassung geladen. | Gültige Daten werden beim Öffnen ohne neue Erfassung geladen |
| REQ-008 / A-08 | must / confirmed | Automatische Aktualisierung beim Öffnen bei fehlendem/ungültigem Cache. Alle drei Module werden gestartet. | Alle drei Module werden gestartet |
| REQ-009 / A-09 | must / confirmed | Manuelle Aktualisierung unabhängig vom Cache-Alter. Ein Klick startet einen gemeinsamen Durchlauf; Button bleibt bis zum Endzustand gesperrt. | Ein Klick startet einen gemeinsamen Durchlauf; Button bleibt bis zum Endzustand gesperrt |
| REQ-010 / A-10 | must / confirmed | Parallele HTTP-Abfragen und Stapelverarbeitung. Fertige Module und Stapel sind vor dem Gesamtabschluss sichtbar. | Fertige Module und Stapel sind vor dem Gesamtabschluss sichtbar |
| REQ-011 / A-11 | must / confirmed | Erfolgreiche Teilergebnisse speichern; alte Werte bei Fehler behalten. Fehler eines Moduls löscht keine erfolgreichen Daten. | Fehler eines Moduls löscht keine erfolgreichen Daten |
| REQ-012 / A-12 | must / confirmed | Strikte Vollständigkeit. Gemeinsamer Erfolgszeitstempel ändert sich nur bei vollständiger erfolgreicher Erfassung aller Metriken und Benutzer. | Gemeinsamer Erfolgszeitstempel ändert sich nur bei vollständiger erfolgreicher Erfassung aller Metriken und Benutzer; der Status „nicht initialisiert“ (DEC-031) gilt als erfolgreich erfasst, unbekannte oder fehlerhafte Werte nicht |
| REQ-013 / A-13 | must / confirmed | Instanzweit eine Aktualisierung. Konkurrierende Administratoren starten keine separaten Durchläufe. | Konkurrierende Administratoren starten keine separaten Durchläufe |
| REQ-014 / A-14 | must / confirmed | Abbruch und Neustart. Unterbrochene Durchläufe werden nicht fortgesetzt; bereits gespeicherte Werte bleiben erhalten. | Unterbrochene Durchläufe werden nicht fortgesetzt; bereits gespeicherte Werte bleiben erhalten |
| REQ-015 / A-15 | must / confirmed | Nextcloud-Cache mit AppData-Fallback. Ohne geeignetes Cache-Backend werden Metriken über AppData gespeichert, sofern die Koordination sicher möglich ist. | Ohne geeignetes Cache-Backend werden Metriken über AppData gespeichert, sofern die Koordination sicher möglich ist |
| REQ-016 / A-16 | must / confirmed | Nextcloud-eigene Datenquellen; PHP-Ausnahme für physische Speicherwerte. Keine externe Metrikenquelle, kein Shell-Aufruf, keine direkte Abfrage von Core-Datenbanktabellen. | Keine externe Metrikenquelle, kein Shell-Aufruf, keine direkte Abfrage von Core-Datenbanktabellen |
| REQ-017 / A-17 | must / confirmed | Unterstützte Nextcloud-Versionen und erweiterbare Storage-Provider. Freigabetests pro unterstützter Hauptversion; Storage-Provider austauschbar. | Freigabetests pro unterstützter Hauptversion; Storage-Provider austauschbar |
| REQ-018 / A-18 | must / confirmed | Keine externe Metriken-API und keine Hintergrundjobs. Ausschließlich geschützte UI-Endpunkte, keine registrierten Erfassungsjobs. | Ausschließlich geschützte UI-Endpunkte, keine registrierten Erfassungsjobs |
| REQ-019 / A-19 | must / confirmed | Keine Initialisierung oder Veränderung von Benutzerkonten/-verzeichnissen. Auch Abfragen nicht initialisierter Benutzer bleiben frei von solchen Seiteneffekten. | Auch Abfragen nicht initialisierter Benutzer bleiben frei von solchen Seiteneffekten |
| REQ-020 / Kapitel 1, 7.6, O-05 | must / confirmed | Optisch und funktional an ownCloud Metrics orientieren, nicht kopieren. Responsive Gestaltung, Hell-/Dunkelmodus, Tastaturbedienung und Lokalisierung sind ergänzende vorgeschlagene Qualitätsdetails (DEC-027/030). | Eigenständiges UI; Referenz- und Lizenzprüfung dokumentiert. Theme, Tastatur und Lokalisierung im UI-Test. |
| REQ-021 / Kapitel 7.7, 9 | must / confirmed | Keine Telemetrie, keine öffentlichen Cache-Dateien, kein Browser-LocalStorage; Schutz, Bereinigung und Deinstallation. | Keine Daten an Dritte; keine öffentliche Cache-Datei; app-eigene alte Blöcke bereinigt; Deinstallationsprüfung. |
| REQ-022 / Kapitel 11, O-04 | should / proposed | Lasttests mit 100/1.000/10.000 Testkonten und initial 50er-Stapeln als Vorschlag, ein Quota-Stapel gleichzeitig; Grenzen nach Messung festlegen. | Messwerte für Requestdauer, Spitzen-RAM, Backendlast, UI-Reaktion und Cachegröße; freigegebene Grenzwerte pro Profil. |
| REQ-023 / Kapitel 7.5, 12 | should / proposed | Vorgeschlagene Präzisierung: selbst innerhalb der 900 Sekunden nach letztem Erfolg bleibt ein gemischter Stand nach Fehler/Abbruch nicht frisch. | Fehler nach frischem Cache: alter Erfolgstimestamp bleibt, Frische false, keine Endlosschleife. |

Alle 19 Original-Muss-Anforderungen erhalten ihre A-ID; REQ-020/021 konkretisieren bestätigten Konzepttext, REQ-022/023 sind Vorschläge. REQ-004/012 sind seit Paket 1.1 durch DEC-031 (Entscheidung E-01) präzisiert. `traceability.csv` ordnet Aufgaben, Tests, Flows und Gates zu.

## Architektur und Bausteine

### Systemgrenze und Laufzeit

Die App läuft im Nextcloud-Webprozess, nutzt vorhandene Nextcloud-Authentifizierung, DI und öffentliche APIs sowie die explizit erlaubten PHP-Funktionen für den Datenträger. Ein Browser eines globalen Administrators treibt die Arbeit über interne HTTP-Routen an. Andere Administratoren schließen sich derselben Generation an. Es gibt keine Worker, Cronjobs, öffentliche OCS-API, zusätzliche Infrastruktur, direkte Redis-Verbindungen oder eigenen Cache-Datenbanktabellen. Ein vorhandenes gemeinsames Cache-Backend darf über Nextcloud-API verwendet werden. Bei fehlender Eignung AppData; ohne nachgewiesene sichere Koordination fail closed. Mehrknotenbetrieb ist nur nach positivem Nachweis je Profil freigabefähig. Keine Aussage über bestehende Repository-Dateien.

```text
Admin-Browser -> Admin-/CSRF-Gate -> MetricsController
                                    |-> StorageMetrics -> LocalStorageProvider -> NC config + PHP disk functions
                                    |-> UserMetrics -> UserBackendAdapter -> NC user management
                                    |-> QuotaMetrics -> QuotaAdapter -> geprüfter NC read path
                                    +-> RefreshCoordinator -> Claim/Lease/Finalize
                                              |-> atomarer Kontrollzustand (Gate BLOCK-002)
                                              +-> CacheManager -> ICacheFactory / IAppData
```

Alle genannten Klassen sind Arbeitsnamen. RefreshCoordinator besitzt die Kontrollzustandsmaschine; Module berechnen typisierte Ergebnisse und schreiben nicht selbst unkoordiniert Cache-Metadaten. CacheManager trennt Payload und Kontrollzustand. Ein Fehler im Quota-Modul darf Speicher- und Count-Ergebnisse nicht löschen. Die Controller transportieren Ergebnisse, entscheiden aber nicht über Vollständigkeit. Der Cache ist für eine Instanz global, nicht benutzerspezifisch. Der Client ist niemals Autorität über Uhrzeit, Berechtigung, Claim oder UID-Liste.

| Baustein | Verantwortung / Schnittstelle | Arbeit |
|---|---|---|
| PageController + MetricsController | App-Seite und interne geschützte UI-Routen; keine externen Integrationsverträge | TASK-008/009/019 |
| StorageProviderInterface / LocalStorageProvider | StorageResult, Capability und Dateisystem-Definition; zukünftiger Object-Storage-Provider ohne Umbau der UI | TASK-010 |
| UserBackendAdapter / UserMetrics | Paginierte eindeutige UID-Enumeration, Abdeckung, vorläufiger/validierter Count | TASK-002/011 |
| QuotaAdapter / QuotaMetrics | Effektives Quota und Verbrauch; Null/unlimited/unknown; pro UID Ergebnis, Stapel | TASK-003/012/016 |
| CacheBackendInterface / CacheManager | Lesen, Validierung, Block-/Manifest-Schema, Frische, Backendbindung und Fallback | TASK-013/014 |
| RefreshCoordinator | startOrJoin, atomare Claims, Generation, Lease, Fencing, Drain und Finalize | TASK-004/015–018 |
| Dashboard / RefreshClient / QuotaTable | Cache-first, Zustandsanzeige, parallele UI-Requests, Tabelle nur aus Cache | TASK-020–022 |

### Architekturentscheidungen und Alternativen

- PHP/AppFramework und Vue/Nextcloud UI vorgeschlagen (DEC-018); tatsächliche Versionen erst nach Matrixprüfung. Keine selbst erfundene Core-Schnittstelle.
- Ein gemeinsamer Cache statt pro Admin; instanzweiter Kontrollzustand darf nicht allein von evictierbaren Payload-Keys abhängen. Kurze atomare Zustandsübergänge statt lang gehaltener globaler Sperre (DEC-020). ILockingProvider ist nur ein Kandidat. Eine nur lokale Sperre oder `isLocked()` vor ungeschütztem Schreiben reicht nicht.
- Keine Backgroundjobs: Q07 wurde korrigiert. Der UI-Client startet unabhängige Requests und treibt Stapel/Cursor voran. Statuslesen ist keine periodische Neuerfassung. Lange PHP-Sessionsperren müssen nach sicherer Authentisierung gelöst werden (pro Version belegen).
- Cache-Backendwechsel nur zwischen Generationen; AppData soll gleiches semantisches Interface besitzen. Falls der Fallback nicht atomar koordinierbar ist, ist das ein Blocker, kein Anlass zu eigener Datenbank oder stillem Mehrfachrefresh.
- Object Storage wird in v1 erkannt und als nicht unterstützt gemeldet, nicht als lokaler Systemdisk-Speicher umgedeutet. Ein späterer Provider definiert seine eigene Kapazitätssemantik und Tests.

## Daten, Schnittstellen und Integration

### Fachliche Modelle

Interne Bytewerte sind nicht negative ganze Zahlen (oder verlustfrei serialisierte Ganzzahlen, falls JS-Präzision gefährdet ist), niemals aus gerundeten Anzeigestrings berechnen. Zeitstempel serverseitig in UTC, UI lokalisiert; Uhrgrenzen bei Mehrknotenbetrieb prüfen. `null` bedeutet unbekannt, `0` ist ein nachgewiesener Nullwert. Unbegrenztes Quota wird mit `quotaKind=unlimited` modelliert, nicht als negatives oder unendlich großes Byte-Literal. Effektives Defaultquota wird durch den geprüften Nextcloud-Leseweg aufgelöst. Felder und DTO-Namen sind Vorschläge (DEC-022).

| Entität | Felder / Invariante |
|---|---|
| StorageResult | totalBytes, freeBytes, usedBytes, utilizationPercent, observedAt, status, errorCode; zusammengehöriges Ergebnis, 0 <= free <= total; used = total – free; Prozent nur total>0 |
| UserInventory | generationId, backend coverage, UID-Menge/Blöcke, Cursor, vollständiger Endmarker, observedAt; eindeutige UIDs |
| CountResult | count, completeness, observedAt, errorCode; Anzahl der eindeutigen UID; schnell ermittelter Count kann vorläufig sein |
| QuotaRow | uid, displayName, enabled (true/false/null), quotaKind (limited/unlimited/unknown), quotaBytes, usedBytes, freeBytes, utilizationPercent, observedAt, status, errorCode |
| Manifest | schemaVersion, generationId, revision, lastSuccessfulRefresh, lastAttemptState, moduleStates, inventoryRefs, payloadRefs, coverage; alle publizierten Referenzen lesbar |
| ControlState | generationId, state, backendId, leaseUntil, claim map (workId/token/deadline/state), revision; atomar und instanzweit konsistent |
| RefreshStatus | activeGeneration, module status, completed/total/error counters, canRefresh, lastSuccessfulRefresh, freshness; keine PII unnötig |

Quota-Beispiel: endliches Quota 100 GiB, Verbrauch 115 GiB → frei 0, 115 % als Zahl, Balken begrenzt auf 100 %. Nullquota hat keinen sinnvollen Prozentnenner. Unbegrenzt: Gesamt und frei als „Unbegrenzt“, Verbrauch muss trotzdem bekannt sein. Nie initialisiertes Konto (kein Home-Mount): Status „nicht initialisiert“ ohne Verbrauchs-/Rest-/Prozentwert, gilt als erfasst (DEC-031). Unbekannter Verbrauch: `null`/Fehler; alter Wert falls verfügbar mit altem Erfassungszeitpunkt markieren, nicht als neu. Bei physischem Speicher wird `disk_total_space` minus `disk_free_space` als operative Belegung der Prozesssicht verwendet; reservierte Blöcke können darin enthalten sein. Keine summierten Benutzerquotas oder externen Mounts.

### Interne Routen (Vorschlag, relativ zur App)

| Methode / Route | Eingabe → Ausgabe / Schutz |
|---|---|
| GET / | Keine frei wählbare Instanz → geschützte Seite; globaler Admin |
| GET /state | → Cache-Manifest-Sicht, Storage/Count, Frische und Status |
| GET /users | query, erlaubter sortKey/direction, page, pageSize → Cache-Zeilen und Gesamt-/Trefferzahl; Begrenzung serverseitig |
| POST /refresh | manual/auto → start/join/noop/busy/blocked + Generation; CSRF |
| POST /refresh/storage | generationId → reserviertes Modulresultat oder busy/stale; Pfad ausschließlich serverseitig |
| POST /refresh/users | generationId → Count/Inventar-Teilfortschritt oder Resultat; serverseitiger Cursor |
| POST /refresh/quota-batch | generationId → nächsten reservierten Stapel verarbeiten, Fortschritt; keine UID-Liste aus Client |
| GET /refresh/status | generationId optional → aktuell bekannte Generation/Status; Statusabfrage startet keine Datenerfassung |

HTTP-Fehlervertrag als Vorschlag: 400 für ungültige Parameter, 401/403 je Nextcloud-Middleware für fehlende Sitzung/Rechte/CSRF, 409 für stale/busy/inkompatible Generation, 503 für unsichere Koordination/Backend-Ausfall; fachliche Teilfehler als typisierter Modulstatus, nicht als falscher 200-Erfolg der Gesamtaktualisierung. `INVALID_INPUT`, `NOT_AUTHORIZED`, `GENERATION_STALE`, `COORDINATION_UNAVAILABLE`, `CACHE_MISSING`, `UNSUPPORTED_STORAGE`, `STORAGE_READ_FAILED`, `INVENTORY_INCOMPLETE`, `QUOTA_UNAVAILABLE`, `BUDGET_EXCEEDED`, `COMMIT_FAILED` sind vorgeschlagene Codes. Keine vertraulichen Pfade, UIDs oder Exception-Stacks in allgemeinen Fehlerantworten/Logs. Erlaubte Route darf technisch auch außerhalb des Browsers mit gültiger Sitzung erreichbar sein, ist aber keine externe API.

### Datenflüsse und Persistenz

Nach Authentisierung Cache lesen; vorhandene gültige oder alte Werte sofort anzeigen. Start unter kurzer Koordination prüft Cache erneut und legt Generation/Backend fest oder join. Jedes Modul reserviert Arbeit atomar; keine langfristige globale Sperre. Ausführung außerhalb der Sperre, dann Block-/Manifest-Commit mit Fencing. Zwischenstände sind lesbar; gemeinsame Frische erst nach erfolgreichem Abschluss aller Module und vollständiger UID-Abdeckung. COUNT ohne vollständige Abdeckung vorläufig; bei nachgewiesener Inventaränderung kein vollständiger Erfolg. Bei unvollständiger UID-Liste alte UID nicht löschen. Abgeschlossene neue Inventarliste ersetzt die frühere; keine Historie. Kein transaktionaler Instanzsnapshot: Werte sind Beobachtungen über den Lauf. App-Update/Schema-Wechsel invalidiert statt Daten ungeprüft umzudeuten. Cache ist wiederaufbaubar, aber Kontrollzustand muss bei Verlust sichere Arbeit verhindern. Retention, Aufbewahrung, Aufräumtrigger und Grenzwerte in TASK-005/026 festlegen. Löschung nur app-eigener nicht referenzierter Blöcke; Cache-Lesen darf kein Metrik-Refresh auslösen.

## Technologie, Sicherheit und Qualität

### Sicherheit und Datenschutz

Jede Route inklusive Status, Suche, Cache-Lesen und Refresh prüft den globalen Adminstatus unabhängig von der Navigation. Session/CSRF-Schutz nicht abschalten. POST für Mutationen, serverseitige erlaubte Parameter und Batchgrenzen, keine Client-Pfade oder frei wählbaren UID-Arbeitslisten. Vor Ergebnisübernahme Rechte und Generation entsprechend geprüfter Nextcloud-Semantik erneut prüfen. Kein Cache-Download oder öffentlicher DAV-Pfad, keine Browser-LocalStorage-Ablage, No-Store-Header, XSS-sichere Darstellung von Anzeigenamen. Minimale Logs über Nextcloud-Logging; keine Telemetrie, keine Secrets oder UID-Liste im Log. Datenschutz-/Retention- und Lizenzprüfung als Freigabeaufgaben; keine Behauptung rechtlicher Konformität.

### Technologie und Qualität

Versionierte API-Adapter hinter DI. Stabile Release-Tags und offizielle Wartungsplanung zum jeweiligen Release prüfen; keine konkrete Hauptversionsnummer aus ungetestetem master. Native App- und Frontend-Bibliotheken gemäß Matrix, Lockfiles und reproduzierbarer Build; Security-/Dependency-/Lizenzprüfung vor Release. Nextcloud liefert Auth und Kontext; keine eigene Passwort- oder API-Token-Verwaltung. Nur die zwei freigegebenen PHP-Datenträgerfunktionen zur Erfassung, sonst Nextcloud-eigene Lesewege. Keine direkten Core-DB-Queries, Scans, Shell oder unerlaubte Seiteneffekte.

Die UI soll responsiv, themenkompatibel, tastaturbedienbar und lokalisierbar sein; Fehler nicht nur farblich kommunizieren. Konkrete Design- und Sprachenentscheidung TASK-006. Kein fiktives Performanceversprechen: Request-/RAM-/Cache-/UI-Grenzen messen; bounded batching und kontrolliertes Polling, kein Retry-Loop. Testmatrix je offiziell gepflegter Hauptversion und repräsentativen Speicher-/Cache-/Benutzerprofilen; 100/1.000/10.000 Konten und 50er-Stapel nur Vorschlag. Bei fehlendem nebenwirkungsfreiem Leseweg muss BLOCK-001 offen bleiben; Q17 darf nicht pragmatisch aufgeweicht werden; einzige genehmigte Präzisierung ist DEC-031.

## Entwicklungsstrategie und Lieferobjekte

Zuerst die unbelegten Lese- und Koordinationsverträge prototypisch prüfen (MS-001/002). Eine freigegebene Matrix und App-Identität ermöglichen ein unabhängiges Grundgerüst (MS-003). Module und Cache-Adapter separat mit Fixtures testen, dann Koordinator und UI-Integration. Die UI-Shell kann gegen vereinbarte DTOs vorgezogen werden, ohne Backend-Machbarkeit vorzutäuschen. Erst nach E2E-, Race-, Sicherheits- und Lastnachweisen werden Release und Pilot bearbeitet.

| Meilenstein | Liefergegenstand | Aufgaben |
|---|---|---|
| MS-001 API- und Versions-Gate | Nachweis Matrix, vollständige Enumeration und nebenwirkungsfreie Quota-Abfrage | TASK-001, TASK-002, TASK-003 |
| MS-002 Cache- und Locking-Gate | Prototyp mit Cache und AppData, abgesicherte Zustandsablage | TASK-004, TASK-005 |
| MS-003 Geschütztes App-Grundgerüst | Installierbare Entwicklungs-App mit Admin-Gate und Verträgen | TASK-006, TASK-007, TASK-008, TASK-009 |
| MS-004 Metrikmodule | Storage-, Benutzer- und Quota-Adapter mit unabhängigen Ergebnisobjekten | TASK-010, TASK-011, TASK-012 |
| MS-005 Cache und Refresh-Koordinator | Instanzweiter Cache, Fallback, Claims, Commit und Abschluss | TASK-013, TASK-014, TASK-015, TASK-016, TASK-017, TASK-018, TASK-019 |
| MS-006 Dashboard | Progressives UI, Tabelle und Bedienungszustände | TASK-020, TASK-021, TASK-022 |
| MS-007 Qualitätssicherung | Nachweismatrix aus Integration, Security, Last und Regression | TASK-023, TASK-024, TASK-025, TASK-026, TASK-027 |
| MS-008 Release und Pilot | Reproduzierbares App-Paket, Runbook, Pilot-/Rollbacknachweis | TASK-028, TASK-029 |

Betrieb: App-Deaktivierung und Cache-Neuaufbau als Rückfall; keine Core-Datenmigration. Object Storage bleibt bewusst außerhalb v1.

## Entscheidungen, Risiken und offene Punkte

| ID / Quelle | Status | Entscheidung | Folge |
|---|---|---|---|
| DEC-000 / Kapitel 12, Q00 | confirmed | Keine Erinnerungen oder früheren Gespräche verwenden | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-001 / Kapitel 12, Q01 | confirmed | Physischer Speicherplatz | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-002 / Kapitel 12, Q02 | confirmed | Lokale Dateisysteme; spätere Object-Storage-Erweiterung vorbereiten | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-003 / Kapitel 12, Q03 | confirmed | Nextcloud-APIs; PHP-Ausnahme für physische Speicherwerte | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-004 / Kapitel 12, Q04 | confirmed | Gesamtes Dateisystem anzeigen | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-005 / Kapitel 12, Q05 | confirmed | Unbegrenztes Quota anzeigen | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-006 / Kapitel 12, Q06 | confirmed | Alle offiziell unterstützten Nextcloud-Hauptversionen | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-007 / Kapitel 12, Q07 | confirmed | Parallele asynchrone HTTP-Abfragen; ersetzt das zunächst gewählte Hybridverfahren | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-008 / Kapitel 12, Q08 | confirmed | Instanzweiter Cache mit gemeinsamem Zeitstempel (ersetzt die entfallene Frage zu Hintergrundjobs) | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-009 / Kapitel 12, Q09 | confirmed | Erfolgreiche Teilergebnisse speichern | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-010 / Kapitel 12, Q10 | confirmed | Eine gemeinsame Aktualisierung | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-011 / Kapitel 12, Q11 | confirmed | Stapelverarbeitung mit Teilergebnissen | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-012 / Kapitel 12, Q12 | confirmed | Nextcloud-Cache-System | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-013 / Kapitel 12, Q13 | confirmed | Fallback auf Nextcloud-AppData | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-014 / Kapitel 12, Q14 | confirmed | Unterbrochene Aktualisierung abbrechen und neu starten | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-015 / Kapitel 12, Q15 | confirmed | Anzeigename, Status, Suche, Sortierung, Paginierung, grafische Quota-Auslastung | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-016 / Kapitel 12, Q16 | confirmed | Alle Nextcloud-Benutzer-Backends | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-017 / Kapitel 12, Q17 | confirmed | Strikte vollständige Aktualisierung | Bei Umsetzung und Test beibehalten; Änderung nur nach expliziter Entscheidung. |
| DEC-018 / Kapitel 7.1 | proposed | PHP AppFramework, Vue und Nextcloud UI; keine fixen Versionen vor Matrixprüfung. | TASK-001, TASK-007; Versionen und API-Verfügbarkeit prüfen. |
| DEC-019 / Kapitel 7.5 | proposed | 900 Sekunden ab vollständigem Abschluss; fehlende Blöcke oder spätere fehlgeschlagene/abgebrochene Aktualisierung invalidieren. Grenzfall 900 s noch gültig. | TASK-014 und TEST-002/005/016; Besitzer entscheidet vor Umsetzung. |
| DEC-020 / Kapitel 7.5, O-02 | proposed | Kurze instanzweite atomare Sperre, persistenter Kontrollzustand unabhängig von evictierbaren Daten, Generation/Fencing und sichere Schreibübernahme; ILockingProvider nur Kandidat. | TASK-004; BLOCK-002 bleibt offen. |
| DEC-021 / Kapitel 11, O-04 | proposed | Initiale 50er-Stapel, ein aktiver Quota-Stapel, begrenzte Polling-/Request-Zeiten; konkrete Grenzwerte aus Lasttest. | TASK-005/026; keine zugesicherte Dauer. |
| DEC-022 / Kapitel 7.1–7.7 | proposed | Arbeitsnamen, interne sitzungsgeschützte Routen, typisierte Bytewerte/Null/Status und schema-versionierte Blöcke. | TASK-008/009/013; keine externe Integrations-API. |
| DEC-023 / Kapitel O-01 | proposed | Leseweg C1: IUser::getQuota()/getQuotaBytes() + IUserMountCache::getMountsForUser() + IFileAccess::getByPathInStorage('files', storageId); ohne Home-Mount Status „nicht initialisiert“ (DEC-031). Auf 33.0.11/34.0.6/35.0.3 nebenwirkungsfrei und wertgleich belegt (TASK-003); Gate-Abnahme ausstehend. | BLOCK-001 bis zur Gate-Abnahme MS-001 offen; TASK-012 kapselt den Weg je Version. |
| DEC-024 / Kapitel O-03 | open | Vollständigkeit und Deduplizierung für alle tatsächlich eingesetzten Backends noch nachzuweisen. | BLOCK-003; keine Erfolgsmeldung bei fehlender Abdeckung. |
| DEC-025 / Kapitel O-02 | open | Atomare Koordination und konsistente AppData-Veröffentlichung auch bei Cache-Eviction und Mehrknotenbetrieb offen. | BLOCK-002; bei fehlendem Nachweis fail closed. |
| DEC-026 / Kapitel O-04 | open | Genaue Matrix, Cache-Retention, Lease-/Requestgrenzen, Skalierungsprofil und Grenzwerte fehlen. | TASK-001/005/026; Freigabeprofil erforderlich. |
| DEC-027 / Kapitel O-05 | open | App-ID, Name, Lizenz, Distribution, Sprachen und UI-Details festlegen; Referenz-App prüfen. | TASK-006; Release erst nach Freigabe. App-ID, Name, Lizenz, Sprachen und Distribution seit Paket 1.2 durch DEC-032 entschieden; offen bleiben UI-Details (UI-Briefing TASK-006 ist Entwurf) und der Referenzvergleich (Referenz-App öffentlich nicht auffindbar). |
| DEC-028 / Kapitel 7.3, 7.5 | proposed | Inventar mit vollständigem Seitenlauf und UID-Menge; unabhängigen Count vorläufig markieren, Abgleich beim Abschluss; Änderungen während Lauf als unvollständig behandeln, wenn nachweisbar. Kein atomarer Instanz-Snapshot versprechen. | TASK-002/011/018; Nachweis je Backend. |
| DEC-029 / Kapitel 7.4–7.5 | proposed | Neue Generation erst nach sicher begrenzter alter Arbeit bzw. nachgewiesenem Ende; bei nicht belegbarer Schranke blockieren statt doppelt abfragen. Status-Abfragen nur während offener UI; keine automatische Neuerfassung im offenen Tab. | TASK-004/017; Freigabe bei kontrollierter Wiederaufnahme. |
| DEC-030 / Kapitel 7.6 | proposed | Unbekannt ans Ende; unbegrenzt separat und bei Größen aufsteigend nach endlichen Werten; UID als stabiler Tie-breaker; Bytewerte konsistent formatiert. | TASK-020/021; UI-Abnahme. |
| DEC-031 / SRC-002, E-01 | confirmed | Konten ohne Home-Speicher in Nextcloud (kein Home-Mount im Mount-Cache, d. h. noch nie initialisiert) erhalten den eigenen, nachgewiesenen Endstatus „Nicht initialisiert – kein Speicher angelegt“. Verbrauch, Rest und Auslastung werden nicht als Zahl (auch nicht als 0) ausgegeben; Quota-Art und Gesamtquota werden angezeigt. Dieser Status gilt für die strikte Vollständigkeit (Q17/A-12) als erfolgreich erfasster Wert. Unbekannte, fehlerhafte, ungescannte oder wegen Backend-Ausfall nicht lesbare Werte verhindern weiterhin den Erfolg. Keine Initialisierung zur Wertermittlung (A-19). | Präzisiert REQ-004/REQ-012 (Quelle A-04/A-12/Q17 unverändert); betrifft DEC-023, BLOCK-001, RISK-009, TASK-003/012/018/021, TEST-009/010, FLOW-005/007. |
| DEC-032 / SRC-003, E-07 | confirmed | App-ID „metrics“ (Verzeichnis- und Routenpräfix /apps/metrics, PHP-Namespace OCA\Metrics), Anzeigename „Metrics“; Lizenz AGPL-3.0-or-later mit SPDX-Headern; Quelltexte Englisch, Übersetzung Deutsch in v1; Distribution über GitHub Releases des Projekt-Repositorys. Veröffentlichung nur nach Release-Gate MS-008 und menschlicher Freigabe; kein App-Store-Upload. | Konkretisiert DEC-027 (Identitätsteil); betrifft REQ-020, RISK-010, TASK-006/007/027/028, MS-003/MS-008. |

**BLOCK-001 – offen:** O-01: Nebenwirkungsfreier Verbrauchs-Leseweg für alle geforderten Benutzer je Version/Backend. Fachlich durch DEC-031 geklärt (nie initialisierte Konten = eigener Status); technischer Nachweis TASK-003 (Leseweg C1, Database/LDAP, 33/34/35) liegt vor; Gate-Abnahme MS-001 ausstehend. Quota-Implementierung, Abschluss und Freigabe bis zur Gate-Abnahme blockiert; unbekannte/fehlerhafte Werte verhindern weiterhin strikten Erfolg. Klärung: TASK-003; betroffene Anforderungen: REQ-004, REQ-005, REQ-012, REQ-016, REQ-017, REQ-019; blockierte Aufgaben: TASK-012, TASK-016, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

**BLOCK-002 – offen:** O-02: Instanzweite Atomarität und sichere AppData-Koordination trotz Eviction und Ausfall nicht belegt. Cache/Refresh-Implementierung und Integration blockiert; ohne sicheren Mechanismus kein Refresh. Klärung: TASK-004; betroffene Anforderungen: REQ-007, REQ-010, REQ-011, REQ-012, REQ-013, REQ-014, REQ-015, REQ-023; blockierte Aufgaben: TASK-005, TASK-013, TASK-014, TASK-015, TASK-016, TASK-017, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

**BLOCK-003 – offen:** O-03: Vollständige Enumeration für alle verfügbaren Backends nicht belegt. Inventar, Count und Quota-Abschluss nicht freigabefähig; keine Abdeckung durch Count allein. Klärung: TASK-002; betroffene Anforderungen: REQ-003, REQ-004, REQ-012, REQ-016, REQ-019; blockierte Aufgaben: TASK-011, TASK-016, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

Die vollständige Risiko-/Gate-Matrix steht in `04-projektplan.md`. O-04 und O-05 werden in TASK-001/005/006/026 entschieden (O-05 bis auf UI-Details seit Paket 1.2 durch DEC-032); ohne Produktfreigabe kein Release. Technische Machbarkeit nicht behauptet.
