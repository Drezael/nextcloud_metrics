# TASK-001 – Release- und API-Kompatibilitätsmatrix

**Status:** durchgeführt und **am 28.11.2026 durch die Produktverantwortung als Grundlage der Implementierung abgenommen** (SRC-003). Die Erweiterung zur Freigabematrix bleibt offen (E-06). plan.json-Status unverändert `planned`, weil das Schema keinen Abschlussstatus kennt.
**Bezug:** REQ-016, REQ-017, REQ-018 · DEC-006, DEC-018, DEC-026 · RISK-008 · TEST-015 (Teilfall) · MS-001
**Durchgeführt:** 27./28.11.2026 · Quellen live abgerufen am 27.11.2026 (UTC)

## 1. Offizieller Wartungsplan (Quelle, Datum)

Quelle: Nextcloud Server Wiki „Maintenance and Release Schedule“ (https://github.com/nextcloud/server/wiki/Maintenance-and-Release-Schedule), abgerufen 27.11.2026; Releases über GitHub-API `nextcloud/server/releases`. Die Admin-Doku [S10] verweist für den konkreten Plan auf diese Seite.

| Hauptversion | Name | Erstrelease | Ende der Pflege | Aktueller stabiler Tag (27.11.2026) | Nächster geplanter Tag |
|---|---|---|---|---|---|
| **35** | Hub 26 Summer | 16.09.2026 | 09/2027 (15.09.2027) | **v35.0.3** (12.11.2026) | 35.0.4 (10.12.2026) |
| **34** | Hub 26 Spring | 09.06.2026 | 06/2027 (08.06.2027) | **v34.0.6** (12.11.2026) | 34.0.7 (10.12.2026) |
| **33** | Hub 26 Winter | 18.02.2026 | 02/2027 (17.02.2027) | **v33.0.11** (12.11.2026) | 33.0.12 (10.12.2026) |
| 32 | Hub 25 Autumn | 27.09.2025 | **EOL 09/2026** | v32.0.15 (letzter) | – |
| 36 | Hub 27 Winter | Entwurf: Final 17.02.2027 | – | noch nicht erschienen | Beta ab 12.01.2027 |

**Folgerung:** Zum Stichtag sind genau **33, 34, 35** offiziell gepflegt (DEC-006/Q06). Da 36.0.0 für den 17.02.2027 geplant ist und 33 im 02/2027 endet, muss die Matrix zum tatsächlichen App-Release erneut erhoben werden (TASK-027/028); dieses Dokument ist keine Releasefreigabe.

## 2. Exakte Tags und Laufzeitprofile (reproduzierbar)

| Version | Git-Tag / Commit | Docker-Image (Digest) | PHP-Grenzen laut `lib/versioncheck.php` | Im Labor gemessen |
|---|---|---|---|---|
| 33.0.11 | v33.0.11 / `2bccc2ef84d4ad140d50612f341c30771e9d85aa` | `nextcloud:33.0.11-apache` sha256:2e0dad89835322130958255079cf980b29b7132fb93efbc380910a7472a51d04 | ≥ 8.2, < 8.6 | PHP 8.4.28, Apache 2.4.71 mod_php, MariaDB 11.4.13 |
| 34.0.6 | v34.0.6 / `d8ccb997f77acdde5603dd293225869d02d00d32` | `nextcloud:34.0.6-apache` sha256:047448cc0a056b2fa9dcb1d4b54f8006ad69ab7b08a54539241adab9488bd386 | ≥ 8.2, < 8.6 | PHP 8.5.13, Apache 2.4.71 mod_php, MariaDB 11.4.13 |
| 35.0.3 | v35.0.3 / `7764ef4927e5f85071e495ce7602ccd247bb6b30` | `nextcloud:35.0.3-apache` sha256:7d7c1ecc23d6d3848a44b1502cd7011082d1299466ad169de758aadf74fbb555 | **≥ 8.3**, < 8.6 | PHP 8.5.13, Apache 2.4.71 mod_php, MariaDB 11.4.13 |

Hilfsdienste: `mariadb:11.4` sha256:2194236514de…, `redis:7.4-alpine` sha256:bb8953020f65…, `osixia/openldap:1.5.0` sha256:2da3cf664891… (vollständige Digests in `prototypes/task-001/results/`).

Offizielle Systemanforderungen 33/34/35 (abgerufen 27.11.2026, `prototypes/task-001/results/system-requirements.txt`): MySQL/MariaDB, PostgreSQL 14–18, SQLite 3.24+ (nur Test/Minimal), Oracle 19c/21c/23ai; Apache 2.4 mit mod_php oder php-fpm, nginx mit php-fpm.

**Abgeleitete App-Metadaten (seit TASK-007 in `metrics/appinfo/info.xml` umgesetzt):** `<nextcloud min-version="33" max-version="35"/>`, `<php min-version="8.2" max-version="8.5"/>`. Frontend-Werkzeugkette der Tags: Node ^24, Vite 7.3.7, Vue 3.5, `@nextcloud/vue` 9.13/9.14 (siehe TASK-007). App-Code muss damit PHP-8.2-kompatibel sein, obwohl die offiziellen Images 8.4/8.5 enthalten.

## 3. Testumgebung (TASK-001 Schritt 3)

Isoliertes Docker-Labor in WSL2 (Ubuntu 24.04, Docker Engine), Projekt `ncmlab`, **keine nach außen veröffentlichten Ports**, nur synthetische Konten, Secrets zufällig erzeugt in `prototypes/lab/.env` (nicht versioniert).

| Baustein | Datei | Zweck |
|---|---|---|
| Compose | `prototypes/lab/compose.yml` | MariaDB (je Version eigene DB), Redis, OpenLDAP, je Version Knoten **a** und **b** auf gemeinsamem Volume/DB (Zwei-Knoten-Simulation) |
| Aufbau | `prototypes/lab/setup.sh` | Start + automatische Installation 33/34/35 |
| Fixtures | `prototypes/lab/fixtures.sh` | 15 lokale Konten (aktiv, nie angemeldet, deaktiviert initialisiert/nie, Quota-Fälle), 26 LDAP-Einträge inkl. UID-Kollision, LDAP-Backend-Konfiguration (Paging 10) |
| Probe-Harness | `prototypes/lib/boot.php`, `probe.sh` | PHP im Nextcloud-Kontext (Apps geladen) als `www-data`, Ergebnis als JSON |
| Nebenwirkungsprüfung | `prototypes/lib/snapshot.py` | Vorher/Nachher von Konten-, Preference-, Account-, Mapping-, Mount-, Storage-, Filecache-Tabellen und Datenverzeichnis (nur Testharness, kein App-Erfassungsweg) |

Konfigurationsprofile für TASK-004: **P1** DB-Locking ohne verteilten Cache (Fallback-Fall), **P2** Redis für `memcache.distributed` + `memcache.locking`, **P3** `filelocking.enabled=false`.

Reproduktion: `bash prototypes/lab/setup.sh && bash prototypes/lab/fixtures.sh`; Abbau `docker compose -p ncmlab down -v`.

Gemessene Laufzeitprofile: `prototypes/task-001/results/env-nc{33,34,35}-profile-P1.json` (Probe `task-001/env_probe.php`).

## 4. API-Inventar (statisch je Tag + Laufzeitbelege)

Vollständige Liste: `prototypes/task-001/api-inventory.txt` (Generator `api_inventory.sh`, Quellen per Sparse-Checkout `fetch_sources.sh`). Zusammenfassung der für das Konzept relevanten öffentlichen APIs:

| Bereich | API (OCP) | 33.0.11 | 34.0.6 | 35.0.3 | Laufzeit geprüft in |
|---|---|---|---|---|---|
| Benutzer | `IUserManager::getBackends`, `UserInterface::getUsers($search,$limit,$offset)` | ✓ | ✓ | ✓ | TASK-002 |
| Benutzer | `IUserManager::search`, `callForAllUsers`, `countUsers`, `countUsersTotal`, `getDisabledUsers` | ✓ | ✓ | ✓ | TASK-002 |
| Benutzer | `IUser::getQuota`, `getQuotaBytes(): int\|float`, `isEnabled`, `getLastLogin` | ✓ | ✓ | ✓ (35: strengere Rückgabetypen) | TASK-003 |
| Dateien | `IUserMountCache::getMountsForUser`, `ICachedMountInfo::getStorageId/getMountPoint/getMountProvider` | ✓ | ✓ | ✓ | TASK-003 |
| Dateien | `Files\Cache\IFileAccess::getByPathInStorage(string,int)` | ✓ | ✓ | ✓ | TASK-003 |
| Dateien | `IRootFolder::getUserFolder` (nur Negativnachweis) | ✓ | ✓ | ✓ | TASK-003 |
| Cache | `ICacheFactory::isAvailable`, `createDistributed`, `createLocking`; `IMemcache::add/cas/cad/inc` | ✓ | ✓ | ✓ | TASK-004 |
| Locking | `ILockingProvider::acquireLock/releaseLock/isLocked/changeLock`, `LockedException` | ✓ | ✓ | ✓ | TASK-004 |
| AppData | `IAppDataFactory::get`, `ISimpleFolder`, `ISimpleFile::putContent/getContent` (kein `move`) | ✓ | ✓ | ✓ | TASK-004 |
| AppConfig | `IAppConfig::getValueString/setValueString(…, lazy)`, `clearCache(bool)` | ✓ | ✓ | ✓ | TASK-004 |
| Controller | Attribute `NoAdminRequired`, `AuthorizedAdminSetting`, `UseSession`; SecurityMiddleware Admin-Prüfung | ✓ | ✓ | ✓ | nicht geprüft (TASK-008) |

**Im Inventar festgestellte, planrelevante Eigenschaften (Quellcode der Tags):**

1. `IUserManager::search()` übergibt dasselbe `limit/offset` an **jedes** Backend (`lib/private/User/Manager.php`, v35 Z. 292) → keine korrekte globale Paginierung über mehrere Backends.
2. `countUsersTotal()` **überspringt** Backends ohne Zählfähigkeit (nur Debug-Log) → kein Vollständigkeitsnachweis (bestätigt [S4]).
3. `Root::getUserFolder()` legt bei abgeschlossenem Setup fehlende Ordner an, sonst `LazyUserFolder`, der beim ersten Zugriff initialisiert (bestätigt [S5]).
4. Die Provisioning-API (`AUserDataOCSController::fillStorageInfo`, 33–35 identisch) liest den Verbrauch über `getUserFolder()` und meldet bei `NotFoundException` **`used = 0`** – für das Konzept nicht übernehmbar (Q17, A-19).
5. `IAppConfig` cacht knotenlokal (`createLocal()`); `clearCache()` leert nur den lokalen Knoten.
6. Locking-Provider-Auswahl (`Server.php`): `filelocking.enabled=false` → `NoopLockingProvider`; mit `memcache.locking` → `MemcacheLockingProvider`; sonst `DBLockingProvider`; TTL = `filelocking.ttl` bzw. max(3600, `max_execution_time`).
7. `\OC::$server->getConfig()` existiert in 35 nicht mehr (Laufzeitfehler im Probe-Harness) → ausschließlich `OCP\Server::get()`/DI verwenden.

**Laufzeitbefund TASK-001:** Ohne `memcache.distributed` liefert `createDistributed()` den **knotenlokalen APCu-Cache**, und `isAvailable()` meldet trotzdem `true` (alle drei Versionen, `env-*.json`). `isAvailable()` ist daher **kein** Eignungsnachweis für einen instanzweiten Cache (Auswirkung: TASK-013/014, DEC-020; siehe [Entscheidungsbedarf](entscheidungsbedarf.md) E-05).

## 5. Abnahmekriterium und Bewertung

| Kriterium | Ergebnis |
|---|---|
| Jede offiziell gepflegte Hauptversion besitzt reproduzierbares Profil | **erfüllt** für 33/34/35 im Profil Apache mod_php + MariaDB 11.4 + (optional) Redis 7.4 + OpenLDAP |
| Keine ungeprüfte API-Zusage | API-Signaturen je Tag statisch belegt; Laufzeitverhalten nur für die in TASK-002/003/004 genutzten APIs geprüft. Controller-/Middleware-/Session-APIs sind **nicht** zur Laufzeit geprüft. |

**Ausgeschlossene bzw. nicht geprüfte Kombinationen (O-04 bleibt offen):** PHP 8.2/8.3 zur Laufzeit (Images enthalten nur 8.4/8.5), PostgreSQL, Oracle, SQLite, nginx/php-fpm (relevant für Session-Lock und Request-Timeouts, TEST-020), Redis Cluster/Sentinel, Memcached, Object Storage als Primärspeicher, NFS/SMB-Volumes, Active Directory und andere Benutzer-Backends (SAML/OIDC u. a.), echte getrennte Hosts mit Uhrabweichung. Welche davon zur Freigabematrix gehören, ist eine Entscheidung von Produktverantwortung/Betrieb (E-06).

## 6. Änderungen

Neu: `prototypes/task-001/*`, `prototypes/lab/*`, `prototypes/lib/*`. Keine Änderung an Planpaket-Dateien.
