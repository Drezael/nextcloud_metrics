# 02 – Implementierungsplan

**Projekt:** Nextcloud Metrics · **Ziel:** App 1.0

**Konzeptquelle:** SRC-001, Konzept 1.0 vom 27.11.2026; SRC-002 Entscheidung E-01, SRC-003 Entscheidung E-07 und Abnahme TASK-001 vom 28.11.2026 · **Paket:** 1.2 · **Datum:** 28.11.2026

**Status:** vorläufig (`provisional`), prüfbereite Soll-Planung; kein Implementierungs- oder Freigabenachweis.

## Implementierungsumfang und Voraussetzungen

Greenfield-Sollplanung aus SRC-001; keine gesichtete Implementierung und keine Laufzeitfreigabe. Zielversion App 1.0. Nur die übergebenen Anforderungen; keine früheren Gespräche. Erforderlich: isolierte Nextcloud-Instanzen je stabilem unterstützten Tag, synthetische lokale/LDAP-/deaktivierte/nicht initialisierte Konten, Test-Volumes, gemeinsames Cache-/AppData-Profil, Zwei-Prozess-/Mehrknoten-Test, kontrollierbare Uhr und HTTP-Fault-Injection. Repository, Team und Budget offen; App-ID, Lizenz, Sprachen und Release-Kanal seit Paket 1.2 durch DEC-032 festgelegt.

Definition of Ready: Task explizit beauftragt; Vorgänger-Nachweise vorhanden, Blocker aufgelöst, gültiger Vertrag/Matrix und Testfixtures, keine Produktivkonten. TASK-001 und TASK-006 sind die ersten unabhängigen Aufträge; TASK-002/003/004 folgen auf Matrix. TASK-005 erst nach Koordinationsnachweis.

**BLOCK-001 – offen:** O-01: Nebenwirkungsfreier Verbrauchs-Leseweg für alle geforderten Benutzer je Version/Backend. Fachlich durch DEC-031 geklärt (nie initialisierte Konten = eigener Status); technischer Nachweis TASK-003 (Leseweg C1, Database/LDAP, 33/34/35) liegt vor; Gate-Abnahme MS-001 ausstehend. Quota-Implementierung, Abschluss und Freigabe bis zur Gate-Abnahme blockiert; unbekannte/fehlerhafte Werte verhindern weiterhin strikten Erfolg. Klärung: TASK-003; betroffene Anforderungen: REQ-004, REQ-005, REQ-012, REQ-016, REQ-017, REQ-019; blockierte Aufgaben: TASK-012, TASK-016, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

**BLOCK-002 – offen:** O-02: Instanzweite Atomarität und sichere AppData-Koordination trotz Eviction und Ausfall nicht belegt. Cache/Refresh-Implementierung und Integration blockiert; ohne sicheren Mechanismus kein Refresh. Klärung: TASK-004; betroffene Anforderungen: REQ-007, REQ-010, REQ-011, REQ-012, REQ-013, REQ-014, REQ-015, REQ-023; blockierte Aufgaben: TASK-005, TASK-013, TASK-014, TASK-015, TASK-016, TASK-017, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

**BLOCK-003 – offen:** O-03: Vollständige Enumeration für alle verfügbaren Backends nicht belegt. Inventar, Count und Quota-Abschluss nicht freigabefähig; keine Abdeckung durch Count allein. Klärung: TASK-002; betroffene Anforderungen: REQ-003, REQ-004, REQ-012, REQ-016, REQ-019; blockierte Aufgaben: TASK-011, TASK-016, TASK-018, TASK-019, TASK-022, TASK-023, TASK-024, TASK-025, TASK-026, TASK-027, TASK-028, TASK-029.

## Modulstruktur und technische Umsetzung

### Vorgeschlagene Struktur (kein existierendes Repository behauptet)

```text
appinfo/info.xml             # App-Metadaten, geprüfter Versionsbereich
appinfo/routes.php           # ausschließlich interne App-Routen
lib/AppInfo/Application.php  # DI/Registrierung, geschützte Navigation
lib/Controller/              # PageController, MetricsController
lib/Service/Storage/         # Provider-Vertrag, LocalStorageProvider
lib/Service/User/            # Inventar, Count, QuotaAdapter
lib/Service/Refresh/         # Coordinator, Claim, Finalize, Recovery
lib/Service/Cache/           # CacheManager, NC-Cache, AppData, Manifest
lib/Model/                   # typisierte DTOs / Zustände / Fehler
src/                         # Dashboard, QuotaTable, RefreshClient
l10n/                        # lokalisierbare Texte
tests/                       # Unit, Integration, Race, E2E, Security, Last
```

Keine Datei als vorhanden behandeln. Pfade, Namespace und Build-Toolchain erst nach TASK-006/007 fixieren. Abhängigkeiten über DI injizieren; keine statischen globalen Core-Hacks. Folgende Verträge sind Pseudocode, keine Zusicherung existierender Nextcloud-Signaturen:

```text
StorageProvider.measure(context) -> StorageResult
UserBackendAdapter.enumeratePage(cursor, budget) -> PageResult
QuotaAdapter.read(uid) -> QuotaRowResult
CacheBackend.readManifest/readBlock/writeImmutableBlock -> typed result
RefreshCoordinator.startOrJoin(mode, actor) -> StartResult
RefreshCoordinator.claim(generation, module, workId) -> ClaimResult
RefreshCoordinator.commit(generation, token, result) -> CommitResult
RefreshCoordinator.finalize(generation) -> RefreshStatus
RefreshCoordinator.checkAbandoned(generation, clock) -> RecoveryResult
```

### Zustands- und Konsistenzvertrag

| Zustand | Eintritt / erlaubter Übergang | Frische / UI |
|---|---|---|
| idle / absent | Keine aktive Generation; Start nach Frischeprüfung oder manuell | Alte Daten falls vorhanden; Button frei |
| running | Atomar erzeugte Generation; Module pending → claimed → terminal; JOIN statt neuer Generation | Button gesperrt; Daten sichtbar, Teilergebnis markieren |
| succeeded | Alle Module terminal erfolgreich; alle UID-Werte und Blöcke vollständig, Count konsistent | Gemeinsamer Timestamp erneuert, Button frei |
| partial / failed | Mindestens ein Modul/UID/Block unvollständig; andere Module enden unabhängig | Kein Timestamp-Update; Fehler/Stale, Button frei |
| aborted / draining | Aktivitätsfrist abgelaufen; keine neue Arbeit, alte Generation gefenced | Alte Werte; Start nur nach sicherem Drain |
| blocked | Koordination, Backend oder sichere Ablösung nicht nachgewiesen | Kein Refresh, lesbare alte Daten gekennzeichnet |

Claim ist serverseitig eindeutig pro Generation+Arbeit; Token nie aus freier Benutzereingabe als Autorität. `commit` validiert Schema und Fehlerresultat, prüft aktuelle Generation und Rechte unter Sperre, erkennt wiederholte Veröffentlichung desselben Claims idempotent, prüft ausstehenden Claim und Revision, publiziert Referenz nur bei vollständig lesbarem Block. Bei fremdem/stale Claim keine Schreibwirkung. Generationwechsel muss auch bei Crash/Cache-Eviction abgesichert sein; Fencing schützt Schreibzugriff, nicht alte laufende Arbeit. Ein abgebrochener Lauf wird nicht wieder fortgesetzt. Langlaufende Provider dürfen keinen globalen Lock halten. Manifest-/Kontrollzustandsprotokoll und Timeouts sind erst nach TASK-004 freigegeben.

Für sehr große Inventare kann `/refresh/users` einen begrenzten Seitenlauf fortsetzen (vorgeschlagen); Cursor und UID-Blöcke werden generationbezogen gehalten. Quota-Stapel beginnen erst mit gültigem Inventar, während Storage und Count unabhängig laufen. Kein Hintergrundjob. Einzelne fehlerhafte UID werden markiert, Rest des Stapels läuft bis Budgetgrenze. Nicht abgearbeitete UID zählen nicht als erfolgreich. Bei Ablauf des Gesamtbudgets enden Module mit Fehler statt Endlosschleife. Ein vollständiger neuer Lauf ersetzt alte UID nur nach nachgewiesener vollständiger Inventarisierung. Bei erkennbarer Änderung während Lauf Abschluss als unvollständig behandeln; keine Garantie eines atomaren Snapshots.

### Konkrete Schnittstellen und UI

Die Routen-/DTO-Tabellen in `01-entwicklungsplan.md`, Kapitel „Daten, Schnittstellen und Integration“, sind gemeinsam mit DEC-022 maßgeblich; keine parallele externe API. `/state` und `/users` lesen nur Cache. `/refresh` POST unterscheidet auto/manual und join; alle Modul-POSTs nehmen ausschließlich Generation/validierte Eingabe an. Fehlercodes dort verwenden. Server erzwingt Rechte, Stapel-, Such- und Paginggrenzen. Storage-Definition: total/free am Datenverzeichnis, used=total-free, Prozent nur bei positivem total. Nutzer-Quota: finite/unlimited/unknown wie REQ-004/005; keine künstliche Null. Frontend zeigt Gesamtspeicher, belegt, frei, Count, Zeitstempel, Quota-Tabelle mit bestätigten Spalten. Vorläufiger Count/fehlende Werte eindeutig markieren; keine UI-Änderung löst eine Neuerfassung aus außer Öffnen bei ungültig oder manuellem Button. Bei geschlossenem Tab keine weitere Arbeit; laufende Requests können auslaufen.

## Arbeitspakete und Implementierungsschritte

Die folgenden 29 Aufträge sind atomare, separat reviewbare Arbeitseinheiten. Verweise bilden den Vertrag; Schätzungen werden nach Prototypen und Kapazitätsklärung ergänzt.

### TASK-001 – Release- und API-Kompatibilitätsmatrix erstellen

**Ziel:** Release- und API-Kompatibilitätsmatrix erstellen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-001 Machbarkeit API / Architektur. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-016, REQ-017, REQ-018; Entscheidungen DEC-006, DEC-018, DEC-026; Risiken RISK-008; Blocker –; Tests TEST-015; PAP –. **Vorgänger:** –.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Offiziellen Nextcloud-Wartungsplan zum Entwicklungszeitpunkt prüfen; exakte stabile Tags, PHP-/DB-/Cache-/UI-Versionen erfassen, nicht master als Garantie behandeln.
2. Pro Version verfügbare öffentliche OCP-Signaturen, Middleware, Session-Verhalten und erlaubte PHP-Ausnahme tabellieren.
3. Isolierte reproduzierbare Testinstallationen mit lokalem, externem und deaktiviertem Konto vorbereiten; Testmatrix und ausgeschlossene Kombinationen dokumentieren.

**Lieferobjekte:**
- Versionsmatrix mit Quellen/Datum/Tags
- Testumgebungsbeschreibung und API-Inventar

**Abnahme / negative Fälle:**
- Jede offiziell gepflegte Hauptversion besitzt reproduzierbares Profil; keine ungeprüfte API-Zusage.

**Schätzung:** Offen – nach Versions-/Machbarkeitsprobe und Reproduktionsmessung in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-002 – Vollständiges Benutzerinventar prototypisch verifizieren

**Ziel:** Vollständiges Benutzerinventar prototypisch verifizieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-001 Machbarkeit API / Backend / QA. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-003, REQ-004, REQ-012, REQ-016, REQ-019; Entscheidungen DEC-016, DEC-024, DEC-028; Risiken RISK-002, RISK-008; Blocker –; Tests TEST-010, TEST-019; PAP FLOW-004. **Vorgänger:** TASK-001.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Pro Backend eindeutige erwartete UID-Menge aus synthetischem Fixture anlegen, einschließlich deaktivierter und nie angemeldeter Konten.
2. Öffentliche paginierte Enumeration und Count-Funktionen je Tag prüfen; fehlende Count-Unterstützung, doppelte UID, instabile Pagination, Backend-Ausfall und Änderungen simulieren.
3. Nachweisen, dass alle über Nextcloud verfügbaren Konten ohne Initialisierung erfasst werden; abweichende Count- und Inventarmengen nicht als vollständig ausgeben.
4. Reproduktionsprotokoll mit API-Aufruf, UID-Abdeckung, Seitengrenze und Nebenwirkungsprüfung erstellen; bei unmöglicher Abdeckung Entscheidung anfordern.

**Lieferobjekte:**
- BLOCK-003-Nachweisdossier
- Empfohlener Inventarvertrag und Testfixtures

**Abnahme / negative Fälle:**
- Erwartete UID-Menge und erfasste UID-Menge identisch je geprüftem Backend; keine stillen Auslassungen; sonst Blocker bleibt offen.

**Schätzung:** Offen – nach Versions-/Machbarkeitsprobe und Reproduktionsmessung in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-003 – Nebenwirkungsfreien Quota-Leseweg nachweisen

**Ziel:** Nebenwirkungsfreien Quota-Leseweg nachweisen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-001 Machbarkeit API / Backend / QA. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-004, REQ-005, REQ-012, REQ-016, REQ-017, REQ-019; Entscheidungen DEC-003, DEC-005, DEC-017, DEC-023, DEC-031; Risiken RISK-001, RISK-008, RISK-009; Blocker –; Tests TEST-009, TEST-010; PAP FLOW-005. **Vorgänger:** TASK-001.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Öffentliche IUser-Quota-Semantik pro Version prüfen (Default, finite, unlimited, Nullquota).
2. Zulässigen Verbrauchslesepfad für initialisierte und nicht initialisierte lokale/externe Konten anhand des getaggten Codes und Laufzeittests prüfen. getUserFolder nicht ungeprüft aufrufen.
3. Vorher/nachher Konten, Ordner, Mounts und relevante Zustände vergleichen; keine Konten-/Ordnerinitialisierung, keine Core-Direktabfrage, kein Scan.
4. Unbekannten Verbrauch und Backendfehler reproduzieren; bei fehlender zulässiger Lösung BLOCK-001 offen lassen und Änderungsentscheidung einholen.

**Lieferobjekte:**
- BLOCK-001-Nachweisdossier pro Version und Backend
- Quota-Vertragsmatrix und negative Fixtures

**Abnahme / negative Fälle:**
- Alle geforderten Werte ohne verbotene Seiteneffekte belegt; sonst keine Freigabe und keine Ersetzung durch 0.

**Schätzung:** Offen – nach Versions-/Machbarkeitsprobe und Reproduktionsmessung in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-004 – Instanzweite Koordination und AppData atomar prototypisieren

**Ziel:** Instanzweite Koordination und AppData atomar prototypisieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-002 Machbarkeit Koordination / Architektur / QA. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-007, REQ-011, REQ-012, REQ-013, REQ-014, REQ-015, REQ-016; Entscheidungen DEC-008, DEC-010, DEC-012, DEC-013, DEC-020, DEC-025, DEC-029; Risiken RISK-003, RISK-004, RISK-005; Blocker –; Tests TEST-004, TEST-006, TEST-007; PAP FLOW-002, FLOW-006, FLOW-008, FLOW-009. **Vorgänger:** TASK-001.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Kandidaten ILockingProvider und alternative öffentliche Nextcloud-Mechanismen pro stabiler Version evaluieren; Sperrgranularität und Release in finally nachweisen.
2. Kontrollzustand gegen Eviction absichern; unter kurzer Sperre Generation, Claim, Lease, Manifest-Revision und Commit vergleichen/aktualisieren. Pro Durchlauf festes Backend.
3. Zwei Prozesse/Knoten synchronisiert konkurrieren lassen; AppData-Teilwrite, Cache-Eviction, Prozessabsturz, Leaseablauf und alte Antwort injizieren.
4. Sichere Zeitgrenze für alte Arbeit belegen; Fencing schützt Writes, nicht allein die Einzigartigkeit der Arbeit. Wenn keine sichere Ablösung möglich: keine neue Arbeit.
5. Protokoll für atomare Publikation und Recovery festhalten. Keine eigenen Cache-DB-Tabellen oder direkte Redis-Verbindung als Ausweg.

**Lieferobjekte:**
- BLOCK-002-Prototyp und Race-/Crash-Nachweis
- Entscheidungsprotokoll Koordination, Fallback und sichere Übernahme

**Abnahme / negative Fälle:**
- Genau eine aktive Generation, keine doppelten Claims, kein alter Commit; ohne gemeinsame sichere Sperre verweigert App den Start.

**Schätzung:** Offen – nach Versions-/Machbarkeitsprobe und Reproduktionsmessung in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-005 – Zeit- und Cache-Lebenszyklusprofile entwerfen

**Ziel:** Zeit- und Cache-Lebenszyklusprofile entwerfen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-002 Machbarkeit Koordination / Betrieb / QA. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-007, REQ-010, REQ-014, REQ-015, REQ-022; Entscheidungen DEC-019, DEC-021, DEC-026, DEC-029; Risiken RISK-003, RISK-004, RISK-005; Blocker BLOCK-002; Tests –; PAP FLOW-008. **Vorgänger:** TASK-001, TASK-004.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. SLO-Kandidaten für Requestdauer, RAM, Cache-Größe und UI-Polling anhand Testumgebungen formulieren.
2. 900-s-Frische von Retention trennen; Retention für alte Werte und Bereinigung sowie Grenzwerte von Request/Lease/Claim festlegen; sichere Drain-Zeit aus Prototyp übernehmen.
3. 50er-Stapel und ein aktiver Quota-Stapel als Startvorschlag messen; kontrollierte Polling-Frequenz und begrenzte Backoffs vereinbaren.

**Lieferobjekte:**
- Vorläufiges Betriebsprofil und Messplan; offene Grenzwerte gekennzeichnet

**Abnahme / negative Fälle:**
- Kein Timeout erlaubt Doppelarbeit; Frischegrenze bleibt 900 s; Retention und Löschung nachvollziehbar.

**Schätzung:** Offen – nach Versions-/Machbarkeitsprobe und Reproduktionsmessung in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-006 – App-Identität, Lizenz und UI-Referenz entscheiden

**Ziel:** App-Identität, Lizenz und UI-Referenz entscheiden als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-003 Grundgerüst / Produktverantwortung / Review. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-020, REQ-021, REQ-017; Entscheidungen DEC-027, DEC-032; Risiken RISK-010, RISK-007; Blocker –; Tests TEST-017; PAP –. **Vorgänger:** –.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. ownCloud-Metrics-Referenz nur lesend visuell und hinsichtlich Lizenz/Assets prüfen; eigene Layout-Skizze erstellen.
2. App-ID, Name, Lizenz, Sprachen, Release-Kanal und Rechte an Assets explizit freigeben lassen.
3. Repository-/Build- und Releaseberechtigungen klären; kein Upload oder Veröffentlichung im Planungsauftrag.

**Lieferobjekte:**
- Freigegebene Identitäts-/Lizenzentscheidung
- Eigenständiges UI-Briefing

**Abnahme / negative Fälle:**
- Keine ungeklärten Assets oder Lizenzübernahmen; Name und Releasekanal dokumentiert.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-007 – Entwicklungs-App und Build-Gerüst aufsetzen

**Ziel:** Entwicklungs-App und Build-Gerüst aufsetzen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-003 Grundgerüst / Backend / Build. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-001, REQ-017, REQ-018, REQ-020; Entscheidungen DEC-018, DEC-027, DEC-032; Risiken RISK-008, RISK-010; Blocker –; Tests TEST-015; PAP –. **Vorgänger:** TASK-001, TASK-006.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Neues App-Gerüst nach geprüfter Nextcloud-App-Struktur anlegen (appinfo/info.xml, routes.php, lib, src, templates, tests, l10n als Vorschlag).
2. DI-Registrierung, Composer-/Frontend-Build und Lockfiles gemäß Matrix konfigurieren; keine Cron-/OCS-Registrierung.
3. Minimalen Install-/Enable-/Disable-Test und reproduzierbaren Build in isolierter Umgebung vorsehen.

**Lieferobjekte:**
- App-Gerüst und Build-Konfiguration
- Installations-Smoke-Test

**Abnahme / negative Fälle:**
- App installiert auf geprüften Entwicklungsprofilen; keine Produktivfreigabe; kein Erfassungsjob.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-008 – Berechtigungen und geschützte UI-Routen umsetzen

**Ziel:** Berechtigungen und geschützte UI-Routen umsetzen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-003 Grundgerüst / Backend / Security. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-001, REQ-018, REQ-021; Entscheidungen DEC-022; Risiken RISK-007, RISK-008; Blocker –; Tests TEST-012, TEST-018, TEST-020; PAP FLOW-001. **Vorgänger:** TASK-007.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Navigation nur bei globalem Administratorstatus registrieren; serverseitig alle Routen unabhängig davon schützen.
2. Sitzung/CSRF-Middleware pro Version verifizieren, keine OCS-/PublicPage-/NoAdminRequired-Ausnahme; nur POST für verändernde Abläufe.
3. No-Store, generische Fehler, Parameter-Allowlist, Escape und Log-Minimierung vorsehen.
4. Sitzungsverlust, entzogene Adminrechte, Gruppenadmin, anonyme und CSRF-falsche Requests testen; keine Metriken im Fehlerbody.

**Lieferobjekte:**
- PageController, geschützte Controller-Routen und Security-Tests

**Abnahme / negative Fälle:**
- Jede Route verweigert Nicht-Admin; Browsernavigation allein ist kein Schutz. Keine öffentliche Cache-Adresse.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-009 – Typisierte Ergebnis- und UI-Verträge definieren

**Ziel:** Typisierte Ergebnis- und UI-Verträge definieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-003 Grundgerüst / Architektur / Backend. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-002, REQ-003, REQ-004, REQ-005, REQ-007, REQ-010, REQ-011, REQ-012, REQ-017, REQ-018; Entscheidungen DEC-022; Risiken RISK-003, RISK-007, RISK-008; Blocker –; Tests –; PAP –. **Vorgänger:** TASK-007.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Versionierte DTOs für Storage, Benutzerinventar, QuotaRow, Modulstatus, RefreshStatus und Fehler definieren; Integer-Bytewerte bzw. verlustfreie Serialisierung.
2. Unknown, unlimited, stale, partial, running und terminale Zustände getrennt modellieren; Felder für observedAt und generationId festlegen.
3. Interne Pfade/Methoden sowie Payload-/Fehlervertrag und serverseitige Grenzen definieren; Client darf keine Pfade, Claims oder UID-Liste diktieren.

**Lieferobjekte:**
- Vertragsspezifikation, DTO-Unit-Tests und Schnittstellenbeispiele

**Abnahme / negative Fälle:**
- Null/0/unlimited unterscheidbar; Fehlercode und Datenalter verfügbar; keine widersprüchlichen DTOs.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-010 – Lokalen Storage-Provider implementieren

**Ziel:** Lokalen Storage-Provider implementieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-004 Metrikmodule / Backend. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-002, REQ-016, REQ-017; Entscheidungen DEC-001, DEC-002, DEC-003, DEC-004; Risiken RISK-006, RISK-008; Blocker –; Tests TEST-008; PAP FLOW-003. **Vorgänger:** TASK-009.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. StorageProviderInterface mit typisiertem Ergebnis und Capability definieren.
2. Datenverzeichnispfad aus Nextcloud-Konfiguration beziehen; primäres Object Storage erkennen und nicht lokal als Instanzkapazität ausgeben.
3. disk_total_space/disk_free_space ausschließlich am ermittelten Pfad ausführen; finite plausible Werte prüfen, used=total-free und Prozent bei total>0 bilden.
4. Mount-/Reserve-/Prozesssicht beschriften; Fehler ohne Ersatzpfad zurückgeben.

**Lieferobjekte:**
- LocalStorageProvider, Provider-Vertrag und Fixture-Tests

**Abnahme / negative Fälle:**
- Lokale/NFS/SMB/Volume-Fälle entsprechen Prozesssicht; fehlerhafte Pfade und Object Storage liefern nicht verfügbar statt falscher Werte.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-011 – Benutzerinventar und Benutzerzahl implementieren

**Ziel:** Benutzerinventar und Benutzerzahl implementieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-004 Metrikmodule / Backend. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-003, REQ-004, REQ-012, REQ-016, REQ-019; Entscheidungen DEC-016, DEC-024, DEC-028; Risiken RISK-002, RISK-008; Blocker BLOCK-003; Tests TEST-010, TEST-019; PAP FLOW-004. **Vorgänger:** TASK-002, TASK-009.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. In TASK-002 geprüften Leseadapter mit paginierter vollständiger Enumeration implementieren.
2. UIDs deduplizieren, Seitenfortschritt und Backend-Abdeckung erfassen; Seitengrenzen und fehlende Fortschritte als Fehler markieren.
3. Wenn die vollständige Inventarisierung nicht in ein Requestbudget passt, Cursor und bestätigte Seiten pro Generation speichern und über nachfolgende autorisierte UI-Requests fortsetzen; kein kompletter Erfolg bis Endmarker aller Backends. Gesamtbudget und fehlender Fortschritt führen zu unvollständigem Fehler.
4. Schnelle Count-Abfrage nur als vollständig ausgeben, wenn Abdeckung belegt; andernfalls vorläufig und mit vollständigem Inventar abgleichen.
5. Inventar für Quota-Stapel mit Generation und unveränderlicher UID-Referenz bereitstellen.

**Lieferobjekte:**
- UserBackendAdapter, UserMetrics und Inventarvertrag

**Abnahme / negative Fälle:**
- Alle erwarteten UID enthalten, keine Doppelzählung; unvollständiger Backend-Lauf kann keinen Gesamterfolg erzeugen.
- Große Inventare können requestübergreifend verarbeitet werden; ein Zwischenstand ist running, nicht erfolgreich abgeschlossen.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-012 – Quota-Adapter und fachliche Normalisierung implementieren

**Ziel:** Quota-Adapter und fachliche Normalisierung implementieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-004 Metrikmodule / Backend. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-004, REQ-005, REQ-012, REQ-016, REQ-019; Entscheidungen DEC-005, DEC-016, DEC-017, DEC-023, DEC-031; Risiken RISK-001, RISK-008, RISK-009; Blocker BLOCK-001; Tests TEST-005, TEST-009, TEST-010; PAP FLOW-005. **Vorgänger:** TASK-003, TASK-009.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Pro stabiler Version nachgewiesenen Leseweg kapseln; effektives Standardquota korrekt normalisieren.
2. Finite/Null/unlimited/unknown unterscheiden; finite Restwerte max(0,total-used), Prozent nur bei positivem endlichem Quota; Balken später begrenzen.
3. Pro UID Anzeigename, Status, Bytewerte und Fehler liefern; ohne Home-Mount Status „nicht initialisiert“ ohne Verbrauchswert (DEC-031); bei Fehler keine Initialisierung oder künstliche Null.
4. Unit- und Integrationsfixtures für Grenzwerte, Überziehung, fehlenden Verbrauch, deaktiviert und nie angemeldet anlegen.

**Lieferobjekte:**
- QuotaAdapter und typisierte QuotaRow-Resultate

**Abnahme / negative Fälle:**
- Semantik stimmt mit Nextcloud überein; Fehler pro UID isoliert; keinerlei Konto-/Ordneränderung.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-013 – Cache-Backend-Vertrag und Nextcloud-Cache umsetzen

**Ziel:** Cache-Backend-Vertrag und Nextcloud-Cache umsetzen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-005 Koordination / Backend. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-007, REQ-011, REQ-015, REQ-016, REQ-021; Entscheidungen DEC-012, DEC-020, DEC-022; Risiken RISK-003, RISK-004, RISK-007; Blocker BLOCK-002; Tests TEST-007, TEST-013; PAP FLOW-006, FLOW-009. **Vorgänger:** TASK-004, TASK-009.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Namespace und ICacheFactory-Adapter für verteilten geeigneten Cache implementieren; keine direkte Backend-Anbindung.
2. Versionierte immutable Datenblöcke und Referenzen speichern, Typ/Integrität/Anzahl prüfen; keine unbeschränkten Einzelobjekte.
3. Cache-Verlust erkennen und nie einen fehlenden Block als gültig behandeln; write/read Fehler typisieren.

**Lieferobjekte:**
- CacheBackendInterface, NextcloudCacheBackend und Blocktests

**Abnahme / negative Fälle:**
- Eviction/Schemafehler invalidieren Frische; Instanz- und App-Isolation nachgewiesen.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-014 – AppData-Fallback und Cache-Gültigkeit implementieren

**Ziel:** AppData-Fallback und Cache-Gültigkeit implementieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-005 Koordination / Backend. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-007, REQ-008, REQ-011, REQ-012, REQ-015, REQ-021, REQ-023; Entscheidungen DEC-008, DEC-009, DEC-013, DEC-019, DEC-020, DEC-022; Risiken RISK-003, RISK-004, RISK-007, RISK-009; Blocker BLOCK-002; Tests TEST-001, TEST-002, TEST-005, TEST-007, TEST-013, TEST-016, TEST-018; PAP FLOW-001, FLOW-002, FLOW-006, FLOW-007, FLOW-009. **Vorgänger:** TASK-005, TASK-013.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. IAppData in eigenem Namensraum verwenden; pro Durchlauf Backend eindeutig auswählen, Fallback nicht mitten im Lauf.
2. Immutable Blöcke und abgesicherte Manifest-Veröffentlichung aus TASK-004 umsetzen; fehlende/inkonsistente Referenzen erkennen.
3. lastSuccessfulRefresh, lastAttemptState, observedAt und Vollständigkeit getrennt bewerten; <=900 s nur bei vollständiger, lesbarer Generation; DEC-019 bestätigen.
4. Retention unabhängig von Frische verwalten; alte Blöcke nur nach Referenzprüfung bereinigen; kein öffentliches DAV/HTTP.

**Lieferobjekte:**
- AppDataCacheBackend, CacheManager und FreshnessEvaluator

**Abnahme / negative Fälle:**
- Ohne verteilten Cache funktioniert Fallback nur mit sicherer Koordination; alter Erfolgstimestamp wird bei Fehler nicht erneuert; Cacheverlust wird erkannt.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-015 – Refresh-Start und instanzweite Arbeitsclaims implementieren

**Ziel:** Refresh-Start und instanzweite Arbeitsclaims implementieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-005 Koordination / Backend. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-008, REQ-009, REQ-010, REQ-013, REQ-014, REQ-015; Entscheidungen DEC-007, DEC-010, DEC-020, DEC-029; Risiken RISK-004, RISK-005; Blocker BLOCK-002; Tests TEST-001, TEST-003, TEST-004, TEST-006, TEST-007; PAP FLOW-001, FLOW-002, FLOW-003, FLOW-005, FLOW-006, FLOW-008, FLOW-009. **Vorgänger:** TASK-004, TASK-013.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Gemeinsamen Kontrollzustand aus Prototyp verwenden; unter kurzer exklusiver Sperre startOrJoin() atomar ausführen.
2. Automatischen Start nur bei ungültigem Cache; manueller Start unabhängig von Alter, aber bestehende aktive Generation zurückgeben.
3. Module und Quota-Stapel per Claim mit Generation, Token, Deadline und eindeutiger Arbeits-ID beanspruchen; gleiche Arbeit nicht doppelt zulassen.
4. Unzulässige Requests ohne Schreibwirkung beenden; Lock in finally lösen, lange Abfragen außerhalb Lock.

**Lieferobjekte:**
- RefreshCoordinator Start/Claim und Race-Tests

**Abnahme / negative Fälle:**
- Parallele Klicks liefern gleiche Generation; keine doppelten Modul-/Batchclaims; keine ungesicherte Erfassung.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-016 – Quota-Stapelverarbeitung und Ergebnis-Commit implementieren

**Ziel:** Quota-Stapelverarbeitung und Ergebnis-Commit implementieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-005 Koordination / Backend. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-004, REQ-010, REQ-011, REQ-012, REQ-013, REQ-019; Entscheidungen DEC-009, DEC-011, DEC-020, DEC-021, DEC-022, DEC-029; Risiken RISK-001, RISK-002, RISK-003, RISK-004, RISK-005, RISK-009; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-001, TEST-004, TEST-005, TEST-009, TEST-014, TEST-019; PAP FLOW-005, FLOW-006, FLOW-007. **Vorgänger:** TASK-011, TASK-012, TASK-014, TASK-015.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Stapel ausschließlich aus serverseitigem Inventar wählen und kontrolliert claimen; initial 50, maximal ein aktiver Stapel nach Profil.
2. Pro UID lesen, Fehler isoliert als unknown/stale speichern, restlichen Stapel verarbeiten; Fortschritt aus bestätigten UID-Status berechnen.
3. Ergebnisse in unveränderlichem Block schreiben; unter Koordinationssperre Generation/Claim/Manifest-Revision prüfen und nur aktuellen Claim veröffentlichen.
4. Auf Abbruch/Fehler keinen falschen Fortschritt setzen; Duplicate-Commit idempotent zurückgeben, alte Ergebnisse verwerfen.

**Lieferobjekte:**
- QuotaMetrics, BatchScheduler und Commit-Mechanismus

**Abnahme / negative Fälle:**
- Teilergebnisse sofort sichtbar; pro UID genau ein terminaler Status; alte Generation schreibt nicht; keine doppelte Arbeit.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-017 – Abbruch, Lease und sichere Wiederaufnahme umsetzen

**Ziel:** Abbruch, Lease und sichere Wiederaufnahme umsetzen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-005 Koordination / Backend. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-009, REQ-013, REQ-014, REQ-015, REQ-023; Entscheidungen DEC-014, DEC-019, DEC-020, DEC-029; Risiken RISK-003, RISK-004, RISK-005, RISK-009; Blocker BLOCK-002; Tests TEST-006, TEST-013; PAP FLOW-002, FLOW-006, FLOW-008. **Vorgänger:** TASK-005, TASK-014, TASK-015.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Aktivitätsmarke nur von autorisierten offenen Clients pflegen; Status-Polling auf aktive Laufzeit begrenzen.
2. Bei Ende der Aktivität Ablauf prüfen; alten Lauf als abgebrochen markieren, keine Folgestapel starten; bereits laufende Requests höchstens auslaufen lassen.
3. Neue Generation erst bei nachgewiesenem sicheren Ende der alten Arbeit zulassen; ohne Nachweis fail closed.
4. Späte Commits durch Generation und Claim abweisen; vorhandene Werte behalten und alten Erfolgszeitstempel nicht erhöhen.

**Lieferobjekte:**
- Timeout-/Recovery-Logik und Fault-Injection-Tests

**Abnahme / negative Fälle:**
- Abbruch wird nach definierter Grenze erkannt; Button nach terminaler Antwort frei; neue Arbeit nicht vor Drain; alte Generation unveröffentlichbar.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-018 – Strikte Abschlussprüfung und Publikation umsetzen

**Ziel:** Strikte Abschlussprüfung und Publikation umsetzen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-005 Koordination / Backend. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-003, REQ-004, REQ-007, REQ-011, REQ-012, REQ-013, REQ-014, REQ-023; Entscheidungen DEC-008, DEC-009, DEC-017, DEC-019, DEC-020, DEC-028, DEC-031; Risiken RISK-001, RISK-002, RISK-003, RISK-004, RISK-009; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-002, TEST-005, TEST-006, TEST-009, TEST-010, TEST-013, TEST-016, TEST-019; PAP FLOW-004, FLOW-005, FLOW-006, FLOW-007. **Vorgänger:** TASK-010, TASK-011, TASK-012, TASK-014, TASK-015, TASK-016, TASK-017.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Terminalität aller Module und Claims prüfen, vollständige Inventarabdeckung und UID-Abgleich verifizieren.
2. Fehlende Quota-Werte, Backend-Fehler, fehlende Blöcke, unbekannte Konto-Statuswerte oder unvollständige Zählung nicht als vollständig behandeln; Status „nicht initialisiert“ (DEC-031) gilt als erfasst.
3. Nur unter Sperre und aktueller Generation erfolgreiches Manifest publizieren und letzten Erfolgszeitpunkt setzen; alte Benutzer nur bei nachweislich vollständigem Inventar entfernen.
4. Bei Teilfehler alte Werte und neue erfolgreiche Blöcke behalten, failure/partial mit Erfassungszeiten setzen, kein Timestamp-Update; Sperre terminal freigeben.

**Lieferobjekte:**
- FinalizeService, Konsistenz-/Vollständigkeitstests

**Abnahme / negative Fälle:**
- Nur vollständiger Erfolg erneuert Timestamp; dauerhaft fehlender oder unbekannter Benutzerwert führt zu ungültigem Cache, keine Retry-Schleife; „nicht initialisiert“ (DEC-031) verhindert Erfolg nicht.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-019 – HTTP-Orchestrierung und Status-Endpunkte integrieren

**Ziel:** HTTP-Orchestrierung und Status-Endpunkte integrieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-005 Koordination / Backend. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-001, REQ-008, REQ-009, REQ-010, REQ-011, REQ-013, REQ-014, REQ-018, REQ-021; Entscheidungen DEC-007, DEC-010, DEC-018, DEC-022; Risiken RISK-004, RISK-005, RISK-007, RISK-008; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-001, TEST-003, TEST-004, TEST-012, TEST-014, TEST-015, TEST-018, TEST-020; PAP FLOW-001, FLOW-002, FLOW-003, FLOW-004, FLOW-007, FLOW-008. **Vorgänger:** TASK-008, TASK-010, TASK-015, TASK-016, TASK-017, TASK-018.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Interne /state, /users, /refresh, /refresh/storage, /refresh/users, /refresh/quota-batch, /refresh/status anbinden.
2. Jeden Aufruf autorisieren und validieren; Session-Lock nach Autorisierung gemäß geprüfter API kurz halten, nicht über lange Metrikabfrage.
3. Storage und Count getrennt parallel ausführen; Batch-Fortsetzung aus UI; bei JOIN nur freie Claims, Status nur lesen.
4. Fehlerantworten und Cache-Pagination begrenzen; Status für fehlende sichere Koordination zurückgeben.
5. Bei laufendem Inventar liefert /refresh/users einen begrenzten nächsten Schritt oder eine vorläufige Anzahl; Quota-Batch wartet ausschließlich auf einen belegten, freigegebenen Inventarbereich bzw. das vollständige Inventar (einfacher Startvorschlag: vollständiges Inventar).

**Lieferobjekte:**
- Controller-Integration mit parallelen HTTP-Tests

**Abnahme / negative Fälle:**
- Kein Modul wartet auf andere lange Session-Requests; kein Hintergrundjob, kein externer Endpoint.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-020 – Dashboard-Shell und Storage-/User-Karten entwickeln

**Ziel:** Dashboard-Shell und Storage-/User-Karten entwickeln als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-006 Frontend / Frontend. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-001, REQ-002, REQ-003, REQ-007, REQ-020; Entscheidungen DEC-018, DEC-022, DEC-027, DEC-030; Risiken RISK-006, RISK-007, RISK-010; Blocker –; Tests TEST-011, TEST-017; PAP FLOW-001, FLOW-009. **Vorgänger:** TASK-008, TASK-009.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Eigenständige Nextcloud-UI nach freigegebenem Briefing erstellen; Kopfbereich, Zeitstempel, vier Karten und Dateisystemauslastung.
2. Loading, stale, partial, unknown, unavailable und error textuell kennzeichnen; keine Anzeige von 0 bei Unbekannt.
3. Komponenten mit fiktiven DTO-Fixtures, responsive, Theme und Tastaturtests entwickeln.

**Lieferobjekte:**
- Dashboard-Shell, Metrikkarten und UI-Tests

**Abnahme / negative Fälle:**
- Keine Kopie von ownCloud; Cache-Daten sind ohne Refresh sichtbar; Zustände unterscheidbar.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-021 – Quota-Tabelle und Cache-basierte Navigation umsetzen

**Ziel:** Quota-Tabelle und Cache-basierte Navigation umsetzen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-006 Frontend / Frontend. **Status:** `planned`.

**Referenzen:** Anforderungen REQ-004, REQ-005, REQ-006, REQ-020, REQ-021; Entscheidungen DEC-005, DEC-015, DEC-022, DEC-030, DEC-031; Risiken RISK-001, RISK-005, RISK-007; Blocker –; Tests TEST-009, TEST-011, TEST-017, TEST-018; PAP FLOW-001. **Vorgänger:** TASK-009, TASK-020.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Tabelle mit UID, Anzeigename, Status, Quota, Belegung, Rest, Auslastung und Zeit-/Fehlerstatus erstellen; Status „Nicht initialisiert“ als Text ohne Verbrauchs-/Restwert (DEC-031).
2. Suche über UID/Anzeigename, stabile Sortierung nach Rohwerten, Null/unlimited-Regel und Paginierung aus /users-Cache-Vertrag implementieren.
3. Überzogene Quotas numerisch >100 %, Balken capped; Nullquota ohne Division. Keine persistenten Browserdaten.
4. Teilergebnisse und alte Werte markieren; UI-Aktionen dürfen keine Metrikenerfassung auslösen.

**Lieferobjekte:**
- QuotaTable-Komponente, Such-/Sortier-/Paging-Tests

**Abnahme / negative Fälle:**
- Alle bestätigten Felder sichtbar, unbegrenzt korrekt; Filter/Seitenwechsel nur Cache-Lesen.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-022 – Progressive Aktualisierung und Multi-Admin-UI integrieren

**Ziel:** Progressive Aktualisierung und Multi-Admin-UI integrieren als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-006 Frontend / Frontend. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-007, REQ-008, REQ-009, REQ-010, REQ-011, REQ-012, REQ-013, REQ-014, REQ-020, REQ-023; Entscheidungen DEC-007, DEC-008, DEC-009, DEC-010, DEC-011, DEC-014, DEC-019, DEC-021, DEC-029; Risiken RISK-004, RISK-005, RISK-007, RISK-009; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-001, TEST-002, TEST-003, TEST-005, TEST-011, TEST-014, TEST-016, TEST-020; PAP FLOW-001. **Vorgänger:** TASK-019, TASK-020, TASK-021.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Beim Öffnen Cache zuerst lesen; nur bei ungültigem/fehlendem Cache startOrJoin, manueller Button erzwingt Start oder JOIN.
2. Drei modulare Requests parallel starten, Quota-Stapel sequentiell und begrenzt; Resultate jeweils anzeigen.
3. Während aktivem Lauf Status/Cache abrufen; Button deaktivieren, Abschluss/Fehler/Abbruch aktiviert ihn wieder.
4. Bei Navigation Requests/Timer beenden; keine periodische Neuerfassung, kein Retry-Loop; bei Sitzungsverlust Anzeige schließen und Daten verwerfen.

**Lieferobjekte:**
- RefreshClient, UI-Zustandsmaschine und E2E-Fixtures

**Abnahme / negative Fälle:**
- Schnelle Module erscheinen vor langsamen; mehrere Admins teilen Lauf; Schließen startet keine Hintergrundarbeit.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-023 – Funktions- und Integrationsregression ausführen

**Ziel:** Funktions- und Integrationsregression ausführen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-007 Integration und Tests / QA. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-002, REQ-003, REQ-004, REQ-005, REQ-006, REQ-007, REQ-008, REQ-009, REQ-010, REQ-011, REQ-012, REQ-016, REQ-018, REQ-019, REQ-023; Entscheidungen DEC-017, DEC-019, DEC-028; Risiken RISK-001, RISK-002, RISK-006, RISK-008, RISK-009; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-001, TEST-002, TEST-005, TEST-008, TEST-009, TEST-010, TEST-011, TEST-015, TEST-016, TEST-019, TEST-020; PAP –. **Vorgänger:** TASK-019, TASK-022.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Alle fachlichen TEST-Fälle mit synthetischen Konten, Mounts und Quotas ausführen; je unterstützter Version dokumentieren.
2. Zeitgrenzen, frischer/staler Cache, Teilfehler, vollständiger Abschluss und Tabellenaktionen prüfen.
3. Nebenwirkungsprüfung für nicht initialisierte Konten wiederholen; Fehler nicht in scheinbare Null umwandeln.

**Lieferobjekte:**
- Reproduzierbares Testprotokoll mit Version/Fixture/Ergebnis

**Abnahme / negative Fälle:**
- Alle Muss-Fälle bestehen; Abweichungen als Defekt oder offene Entscheidung, nicht als Erfolg.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-024 – Race-, Recovery- und Fallback-Tests ausführen

**Ziel:** Race-, Recovery- und Fallback-Tests ausführen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-007 Integration und Tests / QA / Betrieb. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-007, REQ-010, REQ-011, REQ-012, REQ-013, REQ-014, REQ-015, REQ-023; Entscheidungen DEC-020, DEC-025, DEC-029; Risiken RISK-003, RISK-004, RISK-005; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-003, TEST-004, TEST-006, TEST-007, TEST-013; PAP –. **Vorgänger:** TASK-019, TASK-022.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Synchronisierte parallele Admin-Clients und Mehrknotenbetrieb testen; Start, Claims, finalen Commit und Jobfreiheit beobachten.
2. Eviction, AppData-Teilwrite, Prozessabsturz, Lease-Ablauf, Backend-Wechsel, alte Antwort und Schemawechsel injizieren.
3. Nachweisen, dass keine stale Generation veröffentlicht und keine neue Arbeit vor sicherem Ende gestartet wird.

**Lieferobjekte:**
- Race-/Crash-/Recovery-Bericht und Nachweisdaten

**Abnahme / negative Fälle:**
- Keine doppelten Claims, kein alter Commit, keine falsche Frische; bei unsicherer Sperre fail closed.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-025 – Security-, Datenschutz- und Lizenzprüfung durchführen

**Ziel:** Security-, Datenschutz- und Lizenzprüfung durchführen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-007 Integration und Tests / Security / QA. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-001, REQ-016, REQ-018, REQ-019, REQ-020, REQ-021; Entscheidungen DEC-003, DEC-018, DEC-022, DEC-027; Risiken RISK-007, RISK-008, RISK-010; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-012, TEST-017, TEST-018; PAP –. **Vorgänger:** TASK-008, TASK-019, TASK-022.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Alle Routen methodenbezogen als Admin, normaler/delegierter Benutzer, anonym, mit fehlendem CSRF und entzogenen Rechten prüfen.
2. Versuche auf manipulierte UID-/Pfad-/Page-/Sort-/Generationseingaben, XSS, Cache-Direktzugriff, Log-/Browserpersistenz und Datenabfluss testen.
3. Abhängigkeiten und Lizenzen prüfen, Herkunft der UI-Assets dokumentieren; keine Telemetrie.
4. Deinstallations- und Retention-Verhalten app-eigener Daten bewerten; keine Nutzerdateien löschen.

**Lieferobjekte:**
- Security-/Privacy-/Lizenzbericht mit Befunden und Retests

**Abnahme / negative Fälle:**
- Keine ungeklärte kritische/hohe Sicherheitslücke; keine Metriken für Nicht-Admins; keine unerlaubte Datenübermittlung.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-026 – Last- und Skalierungsprofil messen

**Ziel:** Last- und Skalierungsprofil messen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-007 Integration und Tests / QA / Betrieb. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-010, REQ-013, REQ-015, REQ-017, REQ-022; Entscheidungen DEC-021, DEC-026, DEC-029; Risiken RISK-003, RISK-004, RISK-005; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-014; PAP –. **Vorgänger:** TASK-005, TASK-019, TASK-022.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Synthetische 100/1.000/10.000 Nutzer als Vorschlag verwenden; lokale und verzögerte Backendfälle, große Bytewerte und Speicherblöcke.
2. Requestdauer p50/p95/max, PHP-Spitzen-RAM, Cache-Bedarf, Backendlast, UI-Reaktion, Abbrüche und Stapelgrenzen messen.
3. Stapelgröße/Timeout/Retention/Lease/Backoff anhand Messwerten einstellen; neue Werte freigeben und Regression wiederholen.

**Lieferobjekte:**
- Lasttestbericht, genehmigtes Betriebsprofil und offene Kapazitätsgrenzen

**Abnahme / negative Fälle:**
- Keine unbeschränkten Requests oder Retry-Schleifen; sichere Koordination auch an Grenzen; konkrete Grenzwerte dokumentiert.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-027 – Versionsmatrix und Freigabe-Gate zusammenführen

**Ziel:** Versionsmatrix und Freigabe-Gate zusammenführen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-007 Integration und Tests / Architektur / QA. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-017, REQ-018, REQ-020, REQ-021, REQ-022; Entscheidungen DEC-006, DEC-018, DEC-026, DEC-027, DEC-032; Risiken RISK-008, RISK-010; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-015, TEST-021; PAP –. **Vorgänger:** TASK-023, TASK-024, TASK-025, TASK-026.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Wartungsplan und unterstützte stabile Tags erneut prüfen; Testmatrix pro Kombination aktualisieren.
2. Alle Test- und Prototypnachweise zu REQ-IDs zuordnen; offene Defekte und Blocker prüfen.
3. App-Metadaten an nachgewiesene Versionsgrenzen anpassen; Produktverantwortung entscheidet über offene Vorschläge und Releaseumfang.

**Lieferobjekte:**
- Freigabe-Dossier mit unterstützten Tags, Testmatrix und Entscheidungsliste

**Abnahme / negative Fälle:**
- Alle bestätigten Muss-Anforderungen nachgewiesen; keine offenen BLOCK-001/002/003; fehlende Nachweise verhindern Release.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-028 – Reproduzierbares Release-Artefakt vorbereiten

**Ziel:** Reproduzierbares Release-Artefakt vorbereiten als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-008 Release und Betrieb / Build / Release. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-017, REQ-018, REQ-020, REQ-021; Entscheidungen DEC-006, DEC-018, DEC-027, DEC-032; Risiken RISK-003, RISK-007, RISK-008, RISK-010; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-013, TEST-015, TEST-018, TEST-021; PAP –. **Vorgänger:** TASK-027.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. CI-Build aus freigegebenem Commit mit gelockten Abhängigkeiten, Versionsmetadaten und Lizenzdateien; Artefakt-Hash erzeugen.
2. Install/Enable/Disable, Upgrade und Deinstallation auf isolierten Zielversionen prüfen.
3. Keine Nutzerdateien ändern; Cache-Schemawechsel invalidiert alten Stand, nur app-eigene Daten bereinigen.
4. Releasekanal und Signatur-/Veröffentlichungsanforderungen bestätigen; keine automatische Veröffentlichung.

**Lieferobjekte:**
- Release-Kandidat, Hash, Build-/Installnachweise

**Abnahme / negative Fälle:**
- Reproduzierbare Version; nur geprüfte Hauptversionen; Install/Upgrade/Disable/Rückfall erfolgreich.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

### TASK-029 – Betriebsrunbook, Pilot und Rückfall abnehmen

**Ziel:** Betriebsrunbook, Pilot und Rückfall abnehmen als separat prüfbaren Liefergegenstand umsetzen. **Phase/Rolle:** MS-008 Release und Betrieb / Betrieb / Produktverantwortung. **Status:** `blocked`.

**Referenzen:** Anforderungen REQ-001, REQ-007, REQ-013, REQ-014, REQ-015, REQ-021, REQ-022; Entscheidungen DEC-019, DEC-025, DEC-026, DEC-027, DEC-029; Risiken RISK-003, RISK-004, RISK-005, RISK-007, RISK-009; Blocker BLOCK-001, BLOCK-002, BLOCK-003; Tests TEST-021; PAP –. **Vorgänger:** TASK-028.

**Voraussetzungen:**
- Beauftragte Aufgabe; Vorgänger mit Nachweis abgeschlossen.
- Testdaten isoliert; keine Produktivkonten oder Produktivänderungen.

**Umsetzung:**
1. Runbook für Voraussetzungen, Cache/Fallback, Sperrfehler, dauerhaft unvollständige Quotas, Logging und keine automatische Neuerfassung verfassen.
2. Isolierte Pilotinstanz mit repräsentativen Mounts und Backends einrichten; vor Änderungen Betreiberfreigabe, Konfig-/AppData-Backup nach Betriebsstandard.
3. Pilotprüfungen einschließlich Deaktivieren bei aktiven Requests, sicheres Drain, Rollback/Neuaufbau des Caches ausführen; keine Core-Daten ändern.
4. Ergebnis mit REQ/Test-Nachweisen und bekannten Grenzen dokumentieren; menschliche Abnahme und Rolloutentscheidung einholen.

**Lieferobjekte:**
- Runbook, Pilot-/Rollbackprotokoll, Übergabecheckliste

**Abnahme / negative Fälle:**
- Betreiber kann Fehler erkennen und sicher zurückfallen; keine Freigabe ohne dokumentierte Abnahme.

**Schätzung:** Offen – nach Prototypnachweisen und Aufwandsschätzung je Arbeitsschritt in Personentagen bewerten; keine belastbare Kapazität vorgegeben. **Review/Rückfall:** Ergebnis gegen die referenzierten Verträge prüfen; bei nicht belegtem Gate keinen abhängigen Task freigeben, bei Fehlversuch nur isolierte Änderungen rückgängig machen, Evidenz dokumentieren.

## Integration, Migration und Datenintegrität

Integrationsfolge: erst Adapter gegen Fixtures (TASK-010–012), Cache-Vertrag/Fallback (013/014), Start/Claims (015), Batch/Commit (016), Recovery (017), Finalize (018), Controller-Integration (019) und UI (022). UI-Shell/Tabelle (020/021) dürfen mit DTO-Fixtures vorgezogen werden.

Für Cache-Blockschema und Manifest muss ein Leser konsistente veröffentlichte Referenzen erkennen. Payload-Block vor Referenzpublikation schreiben; fehlende Referenz invalidiert Frische. Unter kurzem atomaren Kontrollschritt Generation/Claim und Revision prüfen; bei Crash vor Referenzpublikation bleibt Block verwaist und wird erst später nach sicherer Referenzprüfung gelöscht. Bei Crash nach Veröffentlichung muss lesbares Manifest den bestätigten Fortschritt rekonstruierbar machen. Keine eigene Core-Datenmigration. Bei App-Update inkompatiblen Cache invalidieren; Neustart/Backendwechsel nur ohne aktive alte Arbeit, keine ungeprüfte Übernahme alter Cache-Generationen. Sicherung von app-eigenem AppData vor Betriebsänderung nach Betreiberstandard; Cache darf neu aufgebaut werden. Sicherung/Restore von Nextcloud-Core ist Betreiberverantwortung; keine App-Routine zur Änderung von Core-/Nutzerdaten. TEST-004/006/007/013/019/021 als Abnahmepfade.

## Test- und Abnahmekonzept

Tests als Entwürfe, nicht ausgeführt. Fixtures ohne reale personenbezogene Daten; pro stabiler Version eine dokumentierte API-/Cache-/Mount-/Backend-Matrix. Unit-Tests mit Fake Clock und typisierten Provider-Stubs; Integration an isolierter Nextcloud; Race mit Barrieren und Fault-Injection; E2E mit mehreren Admin-Sitzungen; Sicherheit und Last separat. Ergebnisse als tatsächliche Protokolle archivieren. T-01–T-15 sind original erhalten; TEST-016–021 ergänzen kritische Pfade.

### TEST-001 – T-01 – Erststart und progressive Module

**Art:** E2E. **Anforderungen:** REQ-007, REQ-008, REQ-010, REQ-011. **Aufgaben:** TASK-014, TASK-015, TASK-016, TASK-019, TASK-022, TASK-023.

Voraussetzungen:
- Leerer Cache, Admin, absichtlich verzögertes Quota-Backend.

Ausführung:
1. App öffnen; Netzwerk- und UI-Zeitpunkte protokollieren.
2. Speicher-/Count-Antworten vor Quota-Stapeln liefern; Cache nach jedem Commit lesen.

Erwartung:
- Drei unabhängige Module gestartet; schnelle Ergebnisse sichtbar und gespeichert vor Quota-Abschluss; zuletzt kompletter Timestamp.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-002 – T-02 – 900-Sekunden-Gültigkeit

**Art:** Unit / E2E. **Anforderungen:** REQ-007, REQ-008, REQ-012, REQ-023. **Aufgaben:** TASK-014, TASK-018, TASK-022, TASK-023.

Voraussetzungen:
- Fake-Clock, vollständiger lesbarer Cache, DEC-019 abgestimmt.

Ausführung:
1. Bei Alter 0, 899, 900 und 901 s App öffnen.
2. Einen Block bei 100 s entfernen; erneut öffnen.

Erwartung:
- Bis einschließlich 900 s keine Erfassung, sofern alle Daten intakt; bei 901 s oder fehlendem Block genau ein Refresh; alte Daten weiterhin sichtbar.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-003 – T-03 – Manueller Refresh bei frischem Cache

**Art:** E2E. **Anforderungen:** REQ-009, REQ-013. **Aufgaben:** TASK-015, TASK-019, TASK-022, TASK-024.

Voraussetzungen:
- Frischer Cache, zwei Admin-Tabs.

Ausführung:
1. Einmal Aktualisieren klicken; erneut klicken bzw. parallel direkt POST senden.
2. Modulfehler simulieren und Endzustand beobachten.

Erwartung:
- Genau ein neuer Durchlauf; Button während aktivem Lauf deaktiviert; Join statt Doppelstart; nach terminalem Fehler freigegeben.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-004 – T-04 – Instanzweiter Single-Flight

**Art:** Integration / Race. **Anforderungen:** REQ-010, REQ-013, REQ-015. **Aufgaben:** TASK-004, TASK-015, TASK-016, TASK-019, TASK-024.

Voraussetzungen:
- Zwei autorisierte Clients auf getrennten Prozessen/Knoten; Race-Barrier.

Ausführung:
1. Start gleichzeitig senden, Claims für dasselbe Modul und Quota-Stapel konkurrieren lassen.
2. Commit-Reihenfolge vertauschen und Cache prüfen.

Erwartung:
- Identische aktive Generation; exakt ein Claim je Arbeit; keine doppelten Quota-Stapel; konsistentes Manifest.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-005 – T-05 – Teilfehler und strikte Vollständigkeit

**Art:** Integration. **Anforderungen:** REQ-004, REQ-011, REQ-012, REQ-023. **Aufgaben:** TASK-012, TASK-014, TASK-016, TASK-018, TASK-022, TASK-023.

Voraussetzungen:
- Vollständiger vorheriger Cache, anschließend ein UID-Fehler und ein Modulfehler.

Ausführung:
1. Refresh auslösen; erfolgreiche und fehlerhafte Module/UIDs beobachten.
2. lastSuccessfulRefresh, observedAt und errorCode vor/nach vergleichen.

Erwartung:
- Erfolgreiche Werte sofort gespeichert; alte Fehlerwerte stale; kein neuer Erfolgszeitpunkt; gemischter Stand nach bestätigter DEC-019 ungültig.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-006 – T-06 – Abbruch, Drain und verspäteter Commit

**Art:** Integration / Fault injection. **Anforderungen:** REQ-013, REQ-014, REQ-015, REQ-023. **Aufgaben:** TASK-004, TASK-015, TASK-017, TASK-018, TASK-024.

Voraussetzungen:
- Aktive Generation, ein verzögerter Request, definierte sichere Zeitgrenze.

Ausführung:
1. Letzten Client schließen; vor Ablauf neuen Start versuchen.
2. Nach sicherem Ende/Drain neue Generation starten; verspäteten Commit der alten einspeisen.

Erwartung:
- Alte Ergebnisse bleiben; kein neuer Timestamp durch Abbruch; vor sicherem Ende keine konkurrierende Arbeit; alter Commit verworfen; neuer Lauf verarbeitet alle Module neu.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-007 – T-07 – AppData ohne verteilten Cache

**Art:** Integration. **Anforderungen:** REQ-007, REQ-013, REQ-015. **Aufgaben:** TASK-004, TASK-013, TASK-014, TASK-015, TASK-024.

Voraussetzungen:
- Profil ohne verteilten Cache, AppData funktionsfähig, getrennte Prozesse.

Ausführung:
1. Start und Commit in AppData durchführen, Race und fehlende Sperrfähigkeit simulieren.
2. Primärbackend während Lauf ausfallen lassen.

Erwartung:
- Fallback teilt Daten instanzweit, sofern sicher; bei fehlender Koordination kein Refresh; kein Backendwechsel im laufenden Durchlauf.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-008 – T-08 – Physische Dateisystemsicht

**Art:** Integration. **Anforderungen:** REQ-002, REQ-016, REQ-017. **Aufgaben:** TASK-010, TASK-023.

Voraussetzungen:
- Lokales FS, serverseitig eingebundenes NFS/SMB, Container-Volume und Object-Storage-Konfiguration.

Ausführung:
1. Provider je Profil ausführen; Werte mit Prozesssicht des erlaubten Pfads vergleichen; Shared-FS, Fehler/Reserve und unplausible Werte testen.

Erwartung:
- total/free/used korrekt nach Definition; klare Dateisystembeschriftung; Object Storage nicht fälschlich lokal gemessen; kein Scan/Shell im Produkt.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-009 – T-09 – Quota-Grenzwerte

**Art:** Unit / Integration. **Anforderungen:** REQ-004, REQ-005, REQ-012, REQ-019. **Aufgaben:** TASK-003, TASK-012, TASK-016, TASK-018, TASK-021, TASK-023.

Voraussetzungen:
- Fixture mit Standardquota, 100 GB, 0, überschritten, unlimited und unknown; uninitialisiertes Konto.

Ausführung:
1. Effektives Quota und Verbrauch lesen; finite Rest-/Prozentwerte berechnen; unknown und Fehler injizieren.

Erwartung:
- Unbegrenzt für Gesamt/Rest, Verbrauch separat; Nullquota ohne Division; >100 % numerisch; unknown niemals 0; keine Initialisierung; fehlender/unbekannter Wert verhindert Erfolg; nachweislich nicht initialisiertes Konto ergibt Status „nicht initialisiert“ ohne Zahlenwert und verhindert Erfolg nicht (DEC-031).

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-010 – T-10 – Alle verfügbaren Benutzer-Backends

**Art:** Integration. **Anforderungen:** REQ-003, REQ-004, REQ-012, REQ-016, REQ-019. **Aufgaben:** TASK-002, TASK-003, TASK-011, TASK-012, TASK-018, TASK-023.

Voraussetzungen:
- Vorab erwartete UID-Menge pro lokalem und externem Backend; deaktivierte, nie angemeldete Konten.

Ausführung:
1. Paginieren, Backend ohne Count-Unterstützung und doppelte UID simulieren; vorher/nachher Konto-/Ordnerzustand vergleichen.
2. Einen Backend-Ausfall und fehlende Quota-Werte simulieren.

Erwartung:
- Vollständige eindeutige UID-Menge bei erfolgreichem Lauf; unvollständige Abdeckung verhindert Abschluss; keine Benutzerordner-/Kontenänderung; nie angemeldete Konten mit Status „nicht initialisiert“ (DEC-031).

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-011 – T-11 – Cache-basierte Tabelle

**Art:** E2E. **Anforderungen:** REQ-004, REQ-005, REQ-006, REQ-020, REQ-021. **Aufgaben:** TASK-020, TASK-021, TASK-022, TASK-023.

Voraussetzungen:
- Mischung finite, unlimited, unknown, stale; Tabelle über mehrere Seiten.

Ausführung:
1. UID/Anzeigename suchen; jede relevante Spalte sortieren und Seiten wechseln; während Refresh wiederholen.
2. Netzwerktrace auf Erfassungs-Requests prüfen.

Erwartung:
- Nur Cache-Leserouten; stabile Sortierung/Paging, alle Felder und Ladezustände; keine neue Erfassung.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-012 – T-12 – Authentisierung, Admin-Gate und CSRF

**Art:** Security. **Anforderungen:** REQ-001, REQ-018, REQ-021. **Aufgaben:** TASK-008, TASK-019, TASK-025.

Voraussetzungen:
- Admin, Gruppenadmin, delegierter Admin, Normaluser, anonym; CSRF-Token fehlend/ungültig.

Ausführung:
1. Jede interne Route direkt aufrufen, auch während Refresh; Adminrecht entziehen; GET-Schreibversuch.
2. Response/Cache-Header und Navigation prüfen.

Erwartung:
- Nur globale Admins erhalten Daten; fehlende Rechte verweigern Folgerequest; mutierende Requests erfordern CSRF; No-Store und keine öffentliche Route.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-013 – T-13 – Cacheverlust, beschädigte Daten, Upgrade

**Art:** Integration / Recovery. **Anforderungen:** REQ-007, REQ-011, REQ-012, REQ-014, REQ-015, REQ-021, REQ-023. **Aufgaben:** TASK-013, TASK-014, TASK-017, TASK-018, TASK-024, TASK-028.

Voraussetzungen:
- Cache vollständig; Backend-Eviction, AppData-Teilwrite, Schemaänderung simulierbar.

Ausführung:
1. Manifest-Block entfernen oder verfälschen; alte Schema-Version laden; Neustart/Backendwechsel simulieren.
2. Refresh auslösen und alte Resultate erneut senden.

Erwartung:
- Keine falsche Frische; nur konsistente Blöcke sichtbar; kontrollierter Neuaufbau; app-eigene Cache-Daten ohne Nutzerdatenänderung.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-014 – T-14 – Große Benutzerbestände

**Art:** Last / Integration. **Anforderungen:** REQ-010, REQ-013, REQ-015, REQ-022. **Aufgaben:** TASK-016, TASK-019, TASK-022, TASK-026.

Voraussetzungen:
- Profil und Messwerkzeuge festgelegt; synthetische 100/1.000/10.000 Konten als Startvorschlag.

Ausführung:
1. Refresh mit langsamen Backends, gleichzeitiger UI-Navigation und großen Quotas messen; Stapel-/Cachegröße und Timeoutgrenzen variieren.
2. Messungen gegen genehmigtes Profil auswerten.
3. Inventar über mehrere HTTP-Requests mit fortsetzbarem Cursor und begrenztem Budget testen; fehlenden Cursorfortschritt als Fehler prüfen.

Erwartung:
- Begrenzte Requests/Memory/Cache, UI bedienbar, kein unkontrolliertes Polling; ein aktiver Quota-Stapel; gemessene Grenzwerte statt garantierter Dauer.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-015 – T-15 – Versions- und Scope-Regression

**Art:** Matrix / Static / Integration. **Anforderungen:** REQ-016, REQ-017, REQ-018, REQ-019. **Aufgaben:** TASK-001, TASK-007, TASK-019, TASK-023, TASK-027, TASK-028.

Voraussetzungen:
- Offizielle Wartungsmatrix mit konkreten Tags.

Ausführung:
1. Auf jeder gepflegten Hauptversion Install/Enable und relevante Tests wiederholen.
2. Registrierte Routen/Jobs, Datenzugriffe, App-Metadaten und Provider-Vertrag prüfen.

Erwartung:
- Nur geprüfte Tags unterstützt; keine externe OCS/Metrics-API, Erfassungsjobs, Shell, direkte Core-Tabellenabfrage oder verbotene Initialisierung.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-016 – Manueller Fehler trotz jungem Altcache

**Art:** Unit / Integration. **Anforderungen:** REQ-007, REQ-011, REQ-012, REQ-023. **Aufgaben:** TASK-014, TASK-018, TASK-022, TASK-023.

Voraussetzungen:
- Letzter Erfolg 60 s alt; DEC-019 bestätigt.

Ausführung:
1. Manuellen Lauf beginnen, einen permanent fehlenden UID-Wert injizieren; Status und Frische abfragen.
2. Tab offen lassen; anschließend neu öffnen.

Erwartung:
- Alter Timestamp unverändert, Frische false; im offenen Tab kein automatischer Retry; beim erneuten Öffnen ein neuer Versuch.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-017 – Referenzgestaltung, Theme und Accessibility

**Art:** UI / Review. **Anforderungen:** REQ-020. **Aufgaben:** TASK-006, TASK-020, TASK-021, TASK-025.

Voraussetzungen:
- Freigegebenes UI-Briefing und Asset-Lizenzentscheidung.

Ausführung:
1. Hell-/Dunkelmodus, schmale Breite, Tastaturfokus, lokale Zahlenformate, Fehlertext und Kontrast prüfen; Referenzvergleich.

Erwartung:
- Eigenständiges UI ohne kopierte Assets; keine ausschließlich farbige Statusinformation.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-018 – Eingabevalidierung, Datenschutz und Lebenszyklus

**Art:** Security / Recovery. **Anforderungen:** REQ-001, REQ-016, REQ-018, REQ-019, REQ-021. **Aufgaben:** TASK-008, TASK-014, TASK-019, TASK-021, TASK-025, TASK-028.

Voraussetzungen:
- Synthetische XSS-Anzeigenamen, ungültige UID-/Pfadparameter, AppData und Logs.

Ausführung:
1. Manipulierte POST-/GET-Parameter einsenden; Cache-Datei über öffentliche Pfade/DAV abrufen versuchen; Browserstorage und Logs inspizieren.
2. Retention/Deinstallation app-eigener Blöcke prüfen; Nutzerdateien vorher/nachher vergleichen.

Erwartung:
- Parameter abgewiesen, Ausgaben escaped, keine Geheimnisse oder Telemetrie, Cache nicht öffentlich, keine Änderungen an Nutzerdaten.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-019 – Inventaränderung und leere Instanz

**Art:** Integration. **Anforderungen:** REQ-003, REQ-004, REQ-011, REQ-012. **Aufgaben:** TASK-002, TASK-011, TASK-016, TASK-018, TASK-023.

Voraussetzungen:
- Leere Testmenge bzw. kontrollierte Benutzeränderung während Pagination.

Ausführung:
1. Leeres vollständiges Inventar abschließen; anschließend UID hinzufügen/löschen oder Seiten doppeln während Lauf.
2. Count vs. Inventar und Manifest-Abdeckung abgleichen.

Erwartung:
- Leeres vollständiges Inventar erlaubt Count 0 und leere Tabelle; festgestellte Inkonsistenz verhindert Erfolg; unvollständige Liste entfernt keine alten UID.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-020 – Session-Lock und unabhängige Modulantworten

**Art:** Integration. **Anforderungen:** REQ-008, REQ-010, REQ-013, REQ-018. **Aufgaben:** TASK-008, TASK-019, TASK-022, TASK-023.

Voraussetzungen:
- Gleiche Admin-Sitzung; Quota-Request künstlich verzögert.

Ausführung:
1. Storage-/Count- und Quota-Requests parallel auslösen; Autorisierungsstatus und Antwortzeit messen.

Erwartung:
- Storage/Count können vor langsamer Quota-Abfrage antworten; keine unsichere Session-Freigabe; nur ein Refresh.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

### TEST-021 – Release, Pilot, Deaktivierung und Rückfall

**Art:** Betrieb / Abnahme. **Anforderungen:** REQ-001, REQ-007, REQ-013, REQ-014, REQ-015, REQ-017, REQ-018, REQ-021, REQ-022. **Aufgaben:** TASK-027, TASK-028, TASK-029.

Voraussetzungen:
- Freigegebener Release-Kandidat, isolierte Pilotinstanz und Betreiber-Backup.

Ausführung:
1. Installieren, Pilot durchführen, Refresh abbrechen/drainen, App deaktivieren und vorigen geprüften Build bzw. Deinstallation anwenden.
2. Cache nach Versionswechsel neu erfassen; Nutzerzustand prüfen.

Erwartung:
- Rollback ohne Core-/Nutzerdatenänderung, Cache neu aufbaubar; Pilot- und Betriebsnachweis, menschliche Releaseentscheidung.

Nachweis: Testprotokoll mit stabilem Release-Tag, Profil, Fixture, Build-Commit, tatsächlichem Ergebnis und Reproduktion. Status: geplant, nicht ausgeführt.

## Release, Betrieb und Rückfall

TASK-027–029: Wartungsmatrix erneut verifizieren, reproduzierbarer Build mit gelockten Abhängigkeiten, Versions-/Lizenz-/Integritätsnachweis, Install/Upgrade/Disable/Uninstall auf isolierten Zielprofilen. Release-Kanal und Rechte klären; keine automatische Veröffentlichung. Pilot nach Betreiberfreigabe; vorheriger getesteter Build und Backup der relevanten App-Konfiguration/AppData bereitstellen. Bei Fehler keine neuen Refreshes, laufende Arbeit sicher drainen, App deaktivieren; Rückkehr zum letzten geprüften Build bzw. Deinstallation; Cache neu aufbauen statt Nutzerdateien zurückschreiben. App-eigene Daten bereinigen, keine Core-/Nutzeränderung. Runbook erklärt Cache-Backend/Fallback, Sperrfehler, permanente fehlende Quota-Werte, Status und Logs. Überwachen über Nextcloud-Logs und manuelle betriebliche Diagnose; keine externe Metrics-API, Telemetrie oder neue periodische Erfassung. Freigabe durch menschliche Produktverantwortung und Betrieb.

## Definition of Done und Nachweise

Task gilt erst fertig bei erfüllten Acceptance-Kriterien, überprüfbaren Artefakten, zugeordneten tatsächlich ausgeführten Tests mit Nachweis, Review der Sicherheits-/Dateneffekte und synchronisierten Planänderungen. Bei Gate-TASK-002/003/004 ist ein negatives Prototypergebnis zwar ein dokumentierter Befund, aber keine Auflösung des Blockers. Release: alle Muss-REQ nachgewiesen, alle unterstützten Hauptversionen getestet, BLOCK-001/002/003 geschlossen oder explizit genehmigte Konzeptrevision, keine offenen hohen/kritischen Befunde, O-04/O-05 entschieden, Pilot/Rückfall nachgewiesen. Keine Aussage, dass dies bereits erreicht ist.
