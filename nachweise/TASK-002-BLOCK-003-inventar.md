# TASK-002 – Vollständiges Benutzerinventar (BLOCK-003-Nachweisdossier)

**Status:** Prototyp durchgeführt; **positiver Nachweis für die geprüften Backends (Database, LDAP/OpenLDAP) auf 33/34/35**. BLOCK-003 bleibt formal **offen**, bis (a) die Gate-Rolle das Dossier abnimmt, (b) die tatsächlich eingesetzten Backends festgelegt sind und (c) über den LDAP-Registrierungseffekt (E-02) entschieden ist.
**Bezug:** REQ-003, REQ-004, REQ-012, REQ-016, REQ-019 · DEC-016, DEC-024, DEC-028 · RISK-002, RISK-008 · TEST-010, TEST-019 (Prototypfälle) · FLOW-004 · Vorgänger TASK-001 (Matrix/Labor vorhanden)

## 1. Fixture und erwartete UID-Menge

| Backend | Erwartete UIDs | Besonderheiten |
|---|---|---|
| Database | 16: `admin`, `l-active1/2`, `l-never1..3`, `l-disabled-init`, `l-disabled-never`, `q-default`, `q-finite`, `q-zero`, `q-over`, `q-unlimited`, `q-never-finite`, `q-never-unlimited`, `q-never-default` | aktiv/nie angemeldet/deaktiviert (initialisiert und nie angemeldet) |
| LDAP (OpenLDAP, Paging 10, internes Benutzernamensattribut `uid`) | 26: `ldap-u01..25` + Kollisionseintrag `uid=l-active1` | alle nie angemeldet; `ldap-u25` nach erster Enumeration per `occ user:disable` deaktiviert |
| **Summe** | **42 eindeutige UIDs** | Kollisionseintrag wird von Nextcloud als eigenes Konto `l-active1_<Zufallszahl>` geführt |

Vor jedem Lauf wurden im Labor alle Spuren der LDAP-Konten (Mapping, Accounts, Preferences) entfernt → Ausgangslage „Verzeichniskonten, die Nextcloud noch nie gesehen hat“.

## 2. Geprüfte Strategien

| ID | Weg | Eignung |
|---|---|---|
| **E2 (empfohlen)** | Je Backend aus `IUserManager::getBackends()` Cursor `(backendIndex, offset)` über `UserInterface::getUsers('', limit, offset)`; Seitenvalidierung; Endmarker = kurze/leere Seite; Deduplizierung nach UID; Auflösung jeder UID über `IUserManager::get()`; zweiter Verifikationslauf | vollständig, begrenzte Seiten, requestübergreifend fortsetzbar (Cursor), Anomalien erkennbar |
| E1 | `IUserManager::search('', limit, offset)` | in dieser Fixture vollständig, aber `limit/offset` gelten **je Backend** → Seiten bis `limit × Backends`, kein sauberer Cursor; nicht empfohlen |
| E3 | `IUserManager::callForAllUsers()` | vollständig, aber nur in **einem** Request (feste 500er-Seiten, kein Cursor) → widerspricht begrenzten Requests bei großen Beständen (R-05/REQ-022); nicht empfohlen |
| Count | `countUsers()`, `countUsersTotal()` | nur Hinweis; überspringt Backends ohne Zählfähigkeit (F1) → **kein** Vollständigkeitsnachweis |

Implementierung: `prototypes/task-002/InventoryWalker.php`, Probe `inventory_probe.php`, Fault-Backends `FaultBackends.php`, Lauf `run_task002.py`.

## 3. Ergebnisse (tatsächlich ausgeführt, 27.11.2026, Lauf 3 – maßgeblich)

| Prüfpunkt | NC 33.0.11 (PHP 8.4.28) | NC 34.0.6 (PHP 8.5.13) | NC 35.0.3 (PHP 8.5.13) |
|---|---|---|---|
| E2 erfasste = erwartete UID-Menge (42) | **ja** | **ja** | **ja** |
| E2 Endmarker aller Backends, keine Anomalie | ja | ja | ja |
| E2 Verifikationslauf identisch; Lauf 1 = Lauf 2 | ja / ja | ja / ja | ja / ja |
| Deaktivierte erkannt (`l-disabled-init`, `l-disabled-never`, `ldap-u25`) | ja | ja | ja |
| Nie angemeldete Konten erfasst (lastLogin = 0) | 33 | 33 | 33 |
| UID-Kollision lokal/LDAP | getrennt als `l-active1_9142` | `l-active1_6911` | `l-active1_4686` |
| E1 / E3 eindeutig | 42 / 42 | 42 / 42 | 42 / 42 |
| `countUsers()` | Database 16, LDAP 26 | dto. | dto. |
| Dauer E2 Lauf 1 (inkl. Erst-Mapping) / Lauf 2 | 1773 ms / 23 ms | 1789 ms / 24 ms | 1698 ms / 27 ms |

**Fault-Injection (In-Process-Backends, keine Persistenz), alle drei Versionen identisch:**

| Szenario | E2 „vollständig“? | Erkannt durch | Count = eindeutige UIDs? |
|---|---|---|---|
| F1 Backend ohne Zählfähigkeit (9 UIDs) | ja (korrekt vollständig) | – | **nein** (Count 42 statt 51) → Count allein unzureichend |
| F2 dieselbe UID in zwei Backends | **nein** | Duplikatprüfung über Backends | nein |
| F3 instabile, überlappende Seiten | **nein** | UID mehrfach im selben Backend | nein |
| F4 Backend-Ausfall auf Seite 2 | **nein** | Ausnahme; Verifikationslauf abweichend | nein |
| F5 Löschung während Paginierung (Offset-Verschiebung, 1 UID übersprungen) | **nein** | gelöschte UID nicht mehr auflösbar + Verifikationslauf abweichend | nein |
| F6 ungültige Einträge (`''`, `null`) | **nein** | Seitenvalidierung | nein |

## 4. Nebenwirkungsprüfung (Snapshot-Vergleich)

| Vergleich | Ergebnis (33/34/35 identisch) |
|---|---|
| Vor → nach **erster** Enumeration nie gesehener LDAP-Konten | **+26** `ldap_user_mapping`, **+26** `accounts`, **+154** `preferences` (`user_ldap/displayName`, `user_ldap/uid`, `user_ldap/lastProfileChecksum`, `settings/email`, `avatar/generated`, `circles/userSingleId`). **Keine** Änderung an Datenverzeichnis, `mounts`, `storages`, `filecache`, `users`, Gruppen. |
| Zweiter Lauf | **identisch** (keine Änderung) |
| Fault-Lauf | **identisch** |
| Admin-Schritt `occ user:disable ldap-u25` (Referenz) | nur `preferences: ldap-u25 core enabled false` |

Diese Registrierung erfolgt durch Nextclouds LDAP-Backend bei **jeder** Auflistung oder Existenzprüfung (auch Admin-Benutzerliste, `occ user:list`, schon `occ user:add`/`user:delete` mit UID-Prüfung – im Labor beobachtet). Es entstehen **keine** Benutzerordner und keine Speicherinitialisierung. Ob diese Core-interne Kontoregistrierung mit A-19 („keine Initialisierung oder Veränderung von Benutzerkonten“) vereinbar ist, ist eine **fachliche Entscheidung** → [E-02](entscheidungsbedarf.md).

## 5. Empfohlener Inventarvertrag (Vorschlag, DEC-028-Konkretisierung, nicht freigegeben)

1. Cursor `(backendIndex, offset)` je Backend in der Reihenfolge von `getBackends()`; Seitenlimit serverseitig (Startwert 50–500, in TASK-005/026 messen).
2. Seite gültig nur, wenn Array aus nicht-leeren Strings, `≤ limit`, Fortschritt; sonst Inventar `INVENTORY_INCOMPLETE`.
3. Backend-Ende nur bei kurzer/leerer Seite; Ausnahme ⇒ unvollständig (kein Erfolg, alte UIDs bleiben).
4. Deduplizierung nach UID; dieselbe UID in mehreren Backends ⇒ Anomalie (Nextcloud löst `get()` auf das erste Backend auf).
5. Abschluss: jede UID über `IUserManager::get()` auflösbar **und** zweiter vollständiger Seitenlauf liefert identische Menge (erkennt Änderung während des Laufs, F5); Count nur als Plausibilitätshinweis.
6. Benutzerzahl = Anzahl eindeutiger, verifizierter UIDs (REQ-003); vorläufiger Count deutlich als vorläufig markieren.

Kosten: doppelter Seitenlauf; bei LDAP im Lauf 2 ~25 ms für 42 Konten – Skalierung offen (TASK-026).

## 6. Abnahmekriterium und Grenzen

**Abnahme:** „Erwartete UID-Menge und erfasste UID-Menge identisch je geprüftem Backend; keine stillen Auslassungen“ → **erfüllt** für Database und LDAP (OpenLDAP) auf 33.0.11, 34.0.6, 35.0.3.

**Nicht geprüft / Grenzen:** Active Directory, verschachtelte LDAP-Basen/Mehrfachkonfigurationen, große Bestände (nur 42 Konten; 100/1.000/10.000 offen, TASK-026), SAML/OIDC-/Drittanbieter-Backends (O-03: keine allgemeine Garantie), PostgreSQL/Oracle, gleichzeitige echte Verzeichnisänderungen (nur simuliert, F5). Der Count-Pfad „schnelle Zählung“ ist nur als vorläufige Anzeige geeignet.

**Testfälle:** TEST-010 Schritte 1–2 (Paginierung, Backend ohne Count, doppelte UID, Vorher/Nachher, Backend-Ausfall) und TEST-019 (Änderung während Paginierung; Count-Abgleich) als **Prototypfälle ausgeführt**; TEST-019 „leere Instanz“ **nicht ausgeführt**. Vollständige Wiederholung an der Implementierung in TASK-011/023.
