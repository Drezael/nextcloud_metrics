# TASK-003 – Nebenwirkungsfreier Quota-Leseweg (BLOCK-001-Nachweisdossier)

**Status:** Prototyp durchgeführt. Für *initialisierte* Konten ist ein zulässiger, nebenwirkungsfreier Leseweg auf 33/34/35 belegt. Für **nie initialisierte Konten** existiert in Nextcloud kein Verbrauchswert. **Fachlich geklärt am 28.11.2026:** Entscheidung [E-01](entscheidungsbedarf.md) = Option B → **DEC-031** (eigener Status „nicht initialisiert“, gilt als erfasst, keine Zahl). Damit deckt C1 alle Konten der Fixture ab (10 × ok, 32 × nicht initialisiert, 0 × unbekannt). **BLOCK-001 bleibt formal offen bis zur Gate-Abnahme MS-001** durch Architektur/QA.
**Bezug:** REQ-004, REQ-005, REQ-012, REQ-016, REQ-017, REQ-019 · DEC-003, DEC-005, DEC-017, DEC-023 · RISK-001, RISK-008, RISK-009 · TEST-009, TEST-010 (Prototypfälle) · FLOW-005 · Vorgänger TASK-001

## 1. Kandidat C1 (geprüfter Leseweg)

Ausschließlich öffentliche OCP-APIs, kein Dateisystem-Setup, kein `getUserFolder()`, keine direkte Core-Tabellenabfrage, kein Scan:

1. `IUserManager::get($uid)` → `IUser::getQuota()` (effektiv inkl. Standardquota) und `getQuotaBytes()`; `'none'` bzw. `FileInfo::SPACE_UNLIMITED` (−3) ⇒ `unlimited`.
2. `IUserMountCache::getMountsForUser($user)` → Home-Mount mit Mountpoint `/<uid>/` (Provider `LocalHomeMountProvider`).
3. `IFileAccess::getByPathInStorage('files', storageId)->getSize()` = logischer Verbrauch nach Nextcloud-Quota-Semantik (entspricht der `files`-Größe, die auch die Quota-Durchsetzung nutzt).
4. Fehlt der Home-Mount ⇒ `not_initialized` (`HOME_NOT_INITIALIZED`), Verbrauch `null`; Größe < 0 ⇒ `USAGE_UNSCANNED`; Backend-Ausnahme ⇒ `BACKEND_UNAVAILABLE`; `quota_include_external_storage=true` ⇒ `UNSUPPORTED_QUOTA_SEMANTICS` (externe Speicher wären nur mit FS-Setup lesbar).
5. Normalisierung: Rest = max(0, Quota − Verbrauch); Prozent nur bei Quota > 0; > 100 % numerisch; Nullquota ohne Division.

Code: `prototypes/task-003/quota_probe.php` (Klasse `QuotaReadC1`), Lauf `run_task003.py`.

## 2. Ergebnisse (tatsächlich ausgeführt, 27.11.2026)

| Prüfpunkt | 33.0.11 | 34.0.6 | 35.0.3 |
|---|---|---|---|
| Nebenwirkungen C1 über alle 42 Konten (Snapshot vorher/nachher) | **keine** | **keine** | **keine** |
| 16 Fixture-Erwartungen (Quota-Art, Bytes, Verbrauch, Rest, %, Status) | 16/16 | 16/16 | 16/16 |
| Abgleich Verbrauch C1 vs. `occ user:info` für alle initialisierten Konten | 10/10 gleich | 10/10 | 10/10 |
| Unbekannt jemals als 0 ausgegeben | nein | nein | nein |
| Status: ok / not_initialized | 10 / **32** | 10 / **32** | 10 / **32** |
| Laufzeit C1 für 42 Konten | 13 ms | 14 ms | 15 ms |

Beispielzeilen (35.0.3): `q-finite` 10 MiB / 2 MiB / Rest 8 MiB / 20 %; `q-zero` 0 / 0 / Rest 0 / Prozent `null`; `q-over` 1 MiB / 3 MiB / Rest 0 / **300 %**; `q-unlimited` `unlimited` / 1 MiB; `q-default` effektives Standardquota 5 MiB; `ldap-u01` (initialisiert) 512 KiB; `ldap-u02`, `l-never1`, `q-never-unlimited` ⇒ `not_initialized`, Verbrauch `null`, Quota-Art trotzdem bekannt.

**Negativ- und Fehlerfälle (alle drei Versionen identisch):**

| Fall | Ergebnis |
|---|---|
| `files`-Größe −1 (unvollständig gescannt; Fault im Labor-DB) | `error / USAGE_UNSCANNED`, Verbrauch `null` |
| LDAP-Server gestoppt | `error / BACKEND_UNAVAILABLE` (`OC\ServerNotAvailableException`), Verbrauch `null` |
| `quota_include_external_storage=true` | `error / UNSUPPORTED_QUOTA_SEMANTICS` |
| **Referenzpfad Provisioning-API** `getUserFolder()->getStorage()->getCache()->get('')` auf nie angemeldetem Opferkonto `q-never-default` | meldet `used = 0` **und erzeugt**: Datenverzeichnis `q-never-default/` + `files/`, `oc_mounts` (+1), `oc_storages` `home::q-never-default` (+1), `oc_filecache` (+2), `oc_preferences` `files_sharing/user_needs_share_refresh` (+1) ⇒ **verletzt A-19**, bestätigt R-01/[S5] |

## 3. Kernbefund für BLOCK-001

Ein nie angemeldetes Konto hat in Nextcloud **keinen Home-Storage** (kein Mount, kein Storage, kein Filecache). Es gibt daher keinen gespeicherten Verbrauchswert, den eine zulässige Funktion lesen könnte; Nextcloud selbst erzeugt ihn nur durch Initialisierung (verboten) und meldet dann 0. Im Labor betrifft das 32 von 42 Konten (alle nie angemeldeten lokalen Konten und 25 von 26 LDAP-Konten). In realen LDAP-Installationen ist dieser Zustand der Normalfall.

**Folge nach Q17 in Paket 1.0:** Solange auch nur ein solches Konto existiert, kann kein Durchlauf strikt vollständig erfolgreich sein ⇒ der Cache wird nie „frisch“ (R-09). Eine technische Lösung ohne Regeländerung existiert nach diesem Nachweis nicht. **Entscheidung:** Die Produktverantwortung hat am 28.11.2026 Option B gewählt (DEC-031, Paket 1.1); der Status `HOME_NOT_INITIALIZED` ist damit ein belegter Endstatus und kein Fehler mehr.

## 4. Quota-Vertragsmatrix (Vorschlag für TASK-012, gemäß DEC-031)

| Zustand | quotaKind | quotaBytes | usedBytes | freeBytes | % | Status/Fehler |
|---|---|---|---|---|---|---|
| endlich, initialisiert | limited | n ≥ 0 | m ≥ 0 | max(0, n−m) | m/n·100 (n>0) sonst null | ok |
| unbegrenzt, initialisiert | unlimited | null | m | null („Unbegrenzt“) | null | ok |
| beliebig, nie initialisiert | limited/unlimited | n/null | **null** | null | null | Status `not_initialized` – gilt als erfasst (DEC-031) |
| ungescannt | wie oben | wie oben | null | null | null | `USAGE_UNSCANNED` |
| Backend nicht erreichbar | unknown | null | null | null | null | `BACKEND_UNAVAILABLE` (alter Wert als stale) |
| externe Speicher in Quota | – | – | null | – | – | `UNSUPPORTED_QUOTA_SEMANTICS` |

Negative Fixtures: `q-zero`, `q-over`, `q-unlimited`, `q-never-*`, LDAP-Stopp, `size=-1`, `quota_include_external_storage`.

## 5. Grenzen / nicht geprüft

Object Storage als Primärspeicher (`ObjectHomeMountProvider`) – C1 sollte strukturell gleich funktionieren, **nicht belegt**; Mount-Cache-Inkonsistenzen (z. B. verschobene Home-Verzeichnisse); Konten mit LDAP-Quota-Attribut; Verschlüsselung (Größenangaben bei serverseitiger Verschlüsselung); PostgreSQL/Oracle; große Bestände. TEST-009 und TEST-010 sind nur als Prototypfälle ausgeführt, nicht gegen eine Implementierung.
