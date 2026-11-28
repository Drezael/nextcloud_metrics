# TASK-007 – Entwicklungs-App und Build-Gerüst

**Status:** umgesetzt, alle Prüfungen bestanden – **Review durch Backend/Build und Gate-Abnahme MS-003 ausstehend** (MS-003 verlangt zusätzlich TASK-008/009). plan.json-Status bleibt `planned` (Schema kennt keinen Abschlussstatus).
**Bezug:** REQ-001, REQ-017, REQ-018, REQ-020 · DEC-018 (proposed), DEC-027, DEC-032 · RISK-008, RISK-010 · TEST-015 (Teilfall) · MS-003
**Durchgeführt:** 28.11.2026 · **Voraussetzungen:** TASK-001 abgenommen und E-07 entschieden (SRC-003, DEC-032)

## 1. Ergebnis

Neues App-Verzeichnis [`metrics/`](../metrics/README.md). Der Verzeichnisname entspricht der App-ID, wie Nextcloud es verlangt.

| Bestandteil | Datei | Inhalt |
|---|---|---|
| Metadaten | `appinfo/info.xml` | ID `metrics`, Name „Metrics“, Namespace `Metrics`, Lizenz `AGPL-3.0-or-later`, Version 0.1.0, Nextcloud 33–35, PHP 8.2–8.5 (aus TASK-001); keine Navigation, keine Background-Jobs, keine Commands/Settings/OpenMetrics |
| Routen | `appinfo/routes.php` | leer; Kommentar: nur interne Routen, kein `ocs`-Abschnitt (REQ-018) |
| DI/Registrierung | `lib/AppInfo/Application.php` | `final class Application extends App implements IBootstrap`; `register()`/`boot()` bewusst leer |
| Frontend | `src/main.js`, `src/MetricsApp.vue`, `vite.config.js` | Vue 3 + `@nextcloud/vue` 9 (Platzhalter mit `NcContent`/`NcEmptyContent`); Mount-Punkt `#metrics-app` folgt mit dem Seiten-Template in TASK-008 |
| Build | `package.json` + `package-lock.json`, `composer.json` + `composer.lock`, `scripts/build.sh` | Build ausschließlich in Containern mit festen Digests (s. u.); `npm ci`/`composer install` aus Lockfiles |
| Tests | `tests/Unit/AppInfo/AppMetadataTest.php`, `tests/smoke/lab_install_smoke.sh` | 6 Unit-Tests (Metadaten gegen DEC-032/TASK-001/REQ-018); Smoke-Test Install/Enable/Disable/Remove im Labor |
| Lizenz | `LICENSES/AGPL-3.0-or-later.txt`, `REUSE.toml`, SPDX-Header in allen Quelldateien | Lizenztext aus `LICENSES/` des Nextcloud-Tags 35.0.3 (SHA-256 `d8a6cc31…6bee`) |
| Vorgesehen | `templates/`, `l10n/` | leer (`.gitkeep`); Seiten-Template TASK-008, Übersetzungen DE mit den UI-Texten ab TASK-020/021 |

`js/`, `vendor/` und `node_modules/` sind Build-Ausgaben und nicht versioniert.

## 2. Festgelegte Werkzeugkette (aus der TASK-001-Matrix abgeleitet)

Die Server-Tags 33.0.11, 34.0.6 und 35.0.3 bauen ihr Frontend mit Node `^24`, Vite 7.3.7, Vue 3.5.44/45 und `@nextcloud/vue` 9.13/9.14. Das wurde aus den `dist/*.license` und der `package.json` der Labor-Container gelesen.

| Werkzeug | Festlegung | Image-Digest / aufgelöste Version |
|---|---|---|
| Node/npm | `node:24-alpine` (Node 24.22.3, npm 11.19.1) | `sha256:116b800c3754b440ee0aa3ed2f20f5bf3d99a554bfd9adeea09ea8017f6e85f5` |
| Composer | `composer:2` (2.11.3) | `sha256:5b2137f112f939a92788ceb5e55f54859d9dbf467a44037cf7760bdda949f365` |
| PHP-Prüfung Untergrenze | `php:8.2-cli-alpine` (8.2.36) | `sha256:f6e1667c967874b9406afd8bab509b2500fd5085187703b07f7d27d6255d9c4e` |
| PHP-Prüfung Obergrenze | `php:8.5-cli-alpine` (8.5.13) | `sha256:b9d7db51a2b83c41420ba04de0b90e6078d4b6440e5cc480fc4dc51b18e0b6db` |
| Frontend-Pakete | `@nextcloud/vue` 9.14.1, `vue` 3.5.46, `vite` 7.3.8, `@nextcloud/vite-config` 2.5.4, `@nextcloud/browserslist-config` 3.1.2 | `package-lock.json` SHA-256 `6dd4175f…1acd` |
| PHP-Entwicklungspakete | `nextcloud/ocp` dev-stable33 (`c2f5f091`), `phpunit/phpunit` 11.5.58; Plattform auf PHP 8.2.0 fixiert | `composer.lock` SHA-256 `914e1e13…f758` |

In `scripts/build.sh` sind die PHP-Images nur über den Tag referenziert. Die Digests oben sind die zum Laufzeitpunkt aufgelösten Werte. Vor dem Release (TASK-028) werden sie fest eingetragen.

## 3. Tatsächlich ausgeführte Prüfungen (28.11.2026)

Rohprotokoll des abschließenden Laufs: [`rohdaten/TASK-007-lauf.txt`](rohdaten/TASK-007-lauf.txt).

| Prüfung | Ergebnis |
|---|---|
| `php -l` aller PHP-Dateien unter PHP 8.2.36 und 8.5.13 | bestanden |
| PHPUnit (6 Tests, 34 Assertions) unter PHP 8.2.36 und 8.5.13 | bestanden |
| `vite build` aus Lockfile (`npm ci`) | bestanden; `js/metrics-main.mjs` 187,9 kB + `.license` |
| Reproduzierbarkeit: zwei Builds aus denselben Lockfiles | identischer SHA-256 von `js/metrics-main.mjs` (`2ad72f7e…35fa`; zweiter Build nach frischem `npm ci`) |
| `info.xml` gegen `resources/app-info.xsd` des jeweiligen Server-Tags | gültig auf 33.0.11, 34.0.6, 35.0.3 |
| Smoke-Test `lab_install_smoke.sh` (je Version 19 Prüfungen) | **57/57 bestanden** auf 33/34/35, jeweils mit Knoten a und b |

Der Smoke-Test prüft je Version: Kopie eines release-artigen Dateisatzes (ohne `src/`, `node_modules/`, `vendor/`) nach `custom_apps/`, `app:enable`, Sichtbarkeit auf Knoten b, `app:getpath`, keine neuen DB-Tabellen, keine Einträge in `oc_jobs`, kein AppData-Ordner, `GET /apps/metrics/` → 404 (noch keine Route), kein OCS-Endpunkt, `app:disable`, erneutes Aktivieren, `app:remove`, Dateien entfernt, keine Warnung oder Fehlermeldung mit Bezug auf „metrics“ in `nextcloud.log`.

## 4. Befunde

1. **`occ app:remove` auf 33 nur aus aktiviertem Zustand.** Nextcloud 33.0.11 lehnt das Entfernen einer deaktivierten App mit „metrics is not enabled“ (Exit 1) ab. 34.0.6 und 35.0.3 akzeptieren beide Zustände, weil `core/Command/App/Remove.php` in 34 umgebaut wurde. Das ist Core-Verhalten und kein App-Defekt. Für Runbook/Deinstallation (TASK-028/029): Auf 33 die App vor `app:remove` aktivieren oder die Dateien nach dem Deaktivieren entfernen. Der erste Testlauf zeigte dies als Fehlschlag. Der Test entfernt seitdem auf allen Versionen aus dem aktivierten Zustand und dokumentiert den Unterschied im Skript.
2. **Core-Registrierung bleibt nach `app:remove`.** In `oc_appconfig` bleiben `enabled=no`, `installed_version=0.1.0` und `types=` stehen (alle Versionen). Das betrifft die Deinstallationsprüfung zu REQ-021 (TASK-019/028): Die App muss ihre eigenen Daten (AppData, Cache, eigene Config-Schlüssel) selbst bereinigen. Die Core-Zeilen stammen nicht von der App.
3. **Erster Testlauf: Formatfehler im Testskript.** Deaktivierte Apps erscheinen in `app:list` als „0.1.0 (installed 0.1.0)“. Der Vergleich wurde korrigiert. Das ist kein Produktbefund.
4. **Schema-Pflichtfeld `<bugs>`.** Die erste `info.xml` war nicht schemakonform, weil `bugs` fehlte. Ergänzt wurden der Issue-Tracker und das Repository des Projekts (`github.com/Drezael/nextcloud_metrics`, passend zu DEC-032 „GitHub Releases“). Die Schemaprüfung ist seitdem Teil des Smoke-Tests.
5. **npm-Hinweise.** `npm` meldet zwei veraltete transitive Pakete (`axios-retry`, `node-domexception`) aus dem `@nextcloud/vue`-Baum. Außerdem werden die Install-Skripte von `esbuild`, `core-js` und `@parcel/watcher` nicht ausgeführt (npm-11-Richtlinie `allowScripts`); der Build funktioniert trotzdem. Prüfung der Abhängigkeiten und Lizenzen erfolgt in TASK-025.
6. **Vite-Warnung `outDir`.** `@nextcloud/vite-config` schreibt nach `js/` im App-Wurzelverzeichnis. Die Warnung, das Ausgabeverzeichnis sei ein Elternverzeichnis der Quellen, ist für Nextcloud-Apps üblich. Leeren des Ausgabeverzeichnisses ist deaktiviert, Quelldateien werden nicht überschrieben.

## 5. Abnahmekriterium

„App installiert auf geprüften Entwicklungsprofilen; keine Produktivfreigabe; kein Erfassungsjob.“

- App installiert: **erfüllt** auf 33.0.11/34.0.6/35.0.3 (Apache mod_php, MariaDB 11.4, Redis 7.4, 2 Knoten).
- Keine Produktivfreigabe: nur das Labor `ncmlab`; kein Release, kein Upload, kein Tag.
- Kein Erfassungsjob: **erfüllt**. `oc_jobs` ist unverändert, `info.xml` deklariert keine Jobs, und `register()` ist leer.

Offen für MS-003: TASK-008 (Admin-Gate, CSRF, No-Store) und TASK-009 (Verträge). DEC-018 bleibt `proposed`, bis das Review die Werkzeugkette bestätigt.

## 6. Reproduktion

```bash
cd metrics
bash scripts/build.sh                       # Lockfile-Install, Lint, PHPUnit (8.2/8.5), vite build
bash tests/smoke/lab_install_smoke.sh       # benötigt das Labor aus prototypes/lab (setup.sh)
```
