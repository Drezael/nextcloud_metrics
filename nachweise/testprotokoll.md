# Testprotokoll – tatsächlich ausgeführte Tests (27./28.11.2026)

Alle Tests sind **Prototyp-/Machbarkeitsfälle** gegen Wegwerfcode in `prototypes/`, nicht gegen eine App-Implementierung (es existiert noch keine). Kein TEST-xxx gilt damit als abgenommen; die vollständigen Tests sind an der Implementierung zu wiederholen (TASK-023/024).

**Umgebung (alle Läufe):** WSL2 Ubuntu 24.04, Docker; Nextcloud 33.0.11 (PHP 8.4.28), 34.0.6 (PHP 8.5.13), 35.0.3 (PHP 8.5.13), offizielle `-apache`-Images (Digests in TASK-001), MariaDB 11.4.13, Redis 7.4, OpenLDAP 1.5.0; je Version Knoten a+b auf gemeinsamer DB/gemeinsamem Volume. Build-Commit: kein Commit (Arbeitsstand dieses Repos, Dateien unter `prototypes/`).

| Test-ID (Plan) | Ausgeführter Prototypfall | Versionen | Ergebnis | Rohdaten / Reproduktion |
|---|---|---|---|---|
| TEST-015 (Teil) | Profil je gepflegter Hauptversion erstellt, Install/Status, API-Inventar je Tag | 33/34/35 | bestanden (Install); Matrix-Lücken dokumentiert | `task-001/results/`, `api-inventory.txt`; `lab/setup.sh` |
| TEST-010 (Teil) | Inventar je Backend gegen erwartete UID-Menge; Backend ohne Count; doppelte UID; instabile Seiten; Backend-Ausfall; Vorher/Nachher-Vergleich | 33/34/35 | bestanden (42/42; alle Fault-Fälle als unvollständig erkannt); Seiteneffekt LDAP-Erstregistrierung festgestellt (E-02) | `task-002/results/nc*/`; `python3 task-002/run_task002.py` |
| TEST-019 (Teil) | Änderung (Löschung) während Paginierung; Count vs. Inventar | 33/34/35 | bestanden (erkannt). Leere Instanz: **nicht ausgeführt** | dto. |
| TEST-009 (Teil) | Standard-, 10-MiB-, Null-, überzogenes, unbegrenztes Quota; uninitialisierte Konten; unbekannter Verbrauch (size −1); kein Nullwert für Unbekannt | 33/34/35 | Werte 16/16 korrekt, keine Nebenwirkungen; uninitialisierte Konten liefern Status `not_initialized` ohne Zahl – nach DEC-031 (E-01 = B) erwartungsgemäß | `task-003/results/nc*/`; `python3 task-003/run_task003.py` |
| TEST-010 (Teil, Quota) | Vorher/Nachher C1; Backend-Ausfall (LDAP gestoppt); Negativnachweis `getUserFolder` | 33/34/35 | C1 ohne Seiteneffekt; Ausfall ⇒ Fehler statt 0; Referenzpfad initialisiert Konto (erwarteter Negativbefund) | dto. |
| TEST-004 (Teil) | 16 parallele Start-Requests auf 2 Knoten mit Barriere; 16 parallele Claims auf dieselbe Arbeit; 8 Prozesse beanspruchen 9 Stapel | 33/34/35 × P1/P2 × AppData/AppConfig | bestanden (1 Generation, je Arbeit genau 1 Claim) | `task-004/results/nc*.json`, `run-output.txt`; `python3 task-004/run_task004.py 33 34 35` |
| TEST-006 (Teil) | Lease-Ablauf, Übernahme vor/nach Grace, verspäteter Commit, Neustart nach aufgegebenem Lauf, Absturz mit gehaltener Sperre | dto. | bestanden; Befund: DB-Sperre nach Absturz erst nach TTL + Core-Job frei (E-03) | dto. |
| TEST-007 (Teil) | Profil ohne verteilten Cache (AppData + DB-Locking), Noop-Locking ⇒ Refresh verweigert, Redis-FLUSHALL, Teilwrite | dto. | bestanden; Backend-Ausfall *während* eines Laufs **nicht** ausgeführt | dto. |

**TASK-004-Gesamtergebnis Lauf 2:** 78/78 Prüfungen bestanden (26 je Version).

## TASK-007 – App-Gerüst `metrics/` (erste Tests gegen App-Code, 28.11.2026)

Build-Commit: Arbeitsstand vor dem Commit „TASK-007 …“ dieses Repos. Rohprotokoll: `rohdaten/TASK-007-lauf.txt`.

| Test-ID (Plan) | Ausgeführter Fall | Versionen | Ergebnis | Reproduktion |
|---|---|---|---|---|
| – (Build) | `php -l`, PHPUnit `AppMetadataTest` (6 Tests: Identität DEC-032, Versionsbereich TASK-001, keine Jobs/Commands/Settings/OpenMetrics/Navigation, keine OCS-Routen, IBootstrap) | PHP 8.2.36 und 8.5.13 | bestanden | `metrics/scripts/build.sh` |
| – (Build) | `npm ci` + `vite build` aus Lockfile, zweimal | Node 24.22.3 | bestanden; Bundle-Hash identisch | dto. |
| TEST-015 (Teil) | `info.xml` gegen `resources/app-info.xsd`; Install, Enable (Knoten a+b), Disable, Re-Enable, Remove; keine neuen Tabellen, keine `oc_jobs`-Einträge, kein AppData-Ordner, keine Route, kein OCS-Endpunkt, keine Log-Einträge | 33.0.11 / 34.0.6 / 35.0.3 | **57/57 bestanden** (erster Lauf 46/51: Testskript-Format und `app:remove`-Verhalten auf 33, siehe TASK-007 Befunde 1 und 3) | `metrics/tests/smoke/lab_install_smoke.sh` |

## Während der Ausführung korrigierte Harness-Defekte (keine Produktbefunde)

1. `lib/base.php` reicht im CLI-Kontext stdout nicht durch ⇒ Ergebnisse als JSON-Datei (`lib/boot.php`, `probe.sh`).
2. `\OC::$server->getConfig()` fehlt in 35 ⇒ `OCP\Server::get()`.
3. Erster TASK-002-Lauf ohne geladene Apps (LDAP-Backend fehlte) ⇒ `loadApps()` im Bootstrap; Lauf vollständig wiederholt. Das Ergebnis des fehlerhaften Laufs wurde verworfen.
4. Fixture-Reihenfolge (Deaktivieren vor Mapping-Reset) ⇒ Deaktivierung als expliziter Schritt nach Erst-Enumeration; Lauf wiederholt.
5. Upload-Fehler 507 durch Skeleton-Dateien beim Erstlogin ⇒ im Labor `skeletondirectory=''`, Fixtures neu angelegt.
6. TASK-004 T4b: Prüfzeitpunkt Lease + 0,5 s war bei Sekundenauflösung zu knapp (1 Fehlschlag in NC 35/P1/AppConfig, ohne Zeitstempel nicht analysierbar) ⇒ Zeitpunkte relativ zur Server-Deadline mit 1,5 s Abstand und Zeitstempel-Protokoll; gesamte Suite auf 33/34/35 wiederholt.
7. TASK-004 T5: Annahme „DB-Sperre wird nach TTL frei“ war falsch ⇒ Test misst nun Sperrdauer ohne und mit Core-Bereinigungsjob (Befund E-03).

## Formale Paketprüfung Paket 1.1 (28.11.2026)

`python3 nachweise/pruefung/validate_package.py` (WSL, Python 3.12, jsonschema 4.26): **bestanden**, 0 Fehler, 4 Warnungen (Schleifen in FLOW-001/004/005, offene Entscheidungen – identisch zu 1.0). Erster Durchlauf meldete 2 Fehler (FLOW-003/N-008, FLOW-009/N-009); Ursache war die unvollständige Nachbildung der Mermaid-Maskierung von `<`/`>` im Prüfskript selbst (die Labels sind seit 1.0 unverändert). Das Prüfskript wurde korrigiert und die Prüfung wiederholt. Strukturprüfung ist kein Laufzeittest.

## Formale Paketprüfung Paket 1.2 (28.11.2026)

`python3 nachweise/pruefung/validate_package.py --write` (WSL): **bestanden**, 0 Fehler, dieselben 4 Warnungen; 33 Entscheidungen, 3 Quellen; `manifest.json` mit 52 Dateien (App-Code `metrics/`, `prototypes/` und `nachweise/rohdaten/` sind nicht Teil des Manifests).

## Nicht ausgeführte Tests

TEST-001/002/003/005/008/011/012/013/014/016/017/018/020/021 (Implementierung erst als Gerüst, TASK-007; TEST-017 mangels freigegebenem UI-Briefing), TEST-013 (Cache-Schema/Upgrade), TEST-014 (Last), Mehrhost-Betrieb mit Uhrabweichung, PostgreSQL/Oracle/nginx-FPM.
