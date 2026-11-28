<!--
  - SPDX-FileCopyrightText: 2026 The Metrics app authors
  - SPDX-License-Identifier: AGPL-3.0-or-later
-->
# Metrics

Nextcloud app (ID `metrics`) for administrators: physical storage of the data directory, number of users and per-user quota usage. Licence: AGPL-3.0-or-later.

**State:** development skeleton (TASK-007). No navigation entry, no routes and no background jobs yet; not for production use.

Supported (development profiles, TASK-001): Nextcloud 33–35, PHP 8.2–8.5.

## Build

Requires only Docker. Every tool runs in a container pinned by digest.

```bash
bash scripts/build.sh            # install from lockfiles, lint (PHP 8.2 + 8.5), unit tests, frontend build to js/
bash scripts/build.sh --update   # re-resolve dependencies and rewrite composer.lock / package-lock.json
```

## Tests

- Unit: `tests/Unit` (PHPUnit, runs without a server; OCP API from `nextcloud/ocp`).
- Smoke: `tests/smoke/lab_install_smoke.sh` installs, enables, disables and removes the app in the isolated lab (`../prototypes/lab`).

Planning, requirements and evidence live in the parent repository (`../plan.json`, `../nachweise/`).
