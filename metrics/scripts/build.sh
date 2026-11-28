#!/bin/bash
# SPDX-FileCopyrightText: 2026 The Metrics app authors
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# Reproducible build in pinned containers (TASK-007). Needs only Docker.
#   scripts/build.sh            install from lockfiles, lint, unit tests, frontend build
#   scripts/build.sh --update   re-resolve dependencies and rewrite the lockfiles
set -euo pipefail
cd "$(dirname "$0")/.."
APP="$PWD"

# Toolchain from the TASK-001 matrix: server 33-35 build with Node ^24 / Vite 7; app code must run on PHP 8.2.
NODE_IMAGE=node:24-alpine@sha256:116b800c3754b440ee0aa3ed2f20f5bf3d99a554bfd9adeea09ea8017f6e85f5
COMPOSER_IMAGE=composer:2@sha256:5b2137f112f939a92788ceb5e55f54859d9dbf467a44037cf7760bdda949f365
PHP_MIN_IMAGE=php:8.2-cli-alpine
PHP_MAX_IMAGE=php:8.5-cli-alpine

# Mounted under its real name: Nextcloud requires the app directory to equal the app id.
run() { docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$APP:/src/metrics" -w /src/metrics "$@"; }

if [ "${1:-}" = "--update" ]; then
  run "$COMPOSER_IMAGE" composer update --no-interaction --no-progress
  run "$NODE_IMAGE" npm install --no-audit --no-fund
else
  run "$COMPOSER_IMAGE" composer install --no-interaction --no-progress
  run "$NODE_IMAGE" npm ci --no-audit --no-fund
fi

for img in "$PHP_MIN_IMAGE" "$PHP_MAX_IMAGE"; do
  echo "== php -l ($img)"
  run "$img" sh -c 'php -v | head -1; find appinfo lib tests -name "*.php" -print0 | xargs -0 -n1 php -l >/dev/null && echo "lint ok"'
  echo "== phpunit ($img)"
  run "$img" php vendor/bin/phpunit -c tests/phpunit.xml --no-coverage
done

echo "== vite build"
run "$NODE_IMAGE" npm run build
ls -l js/
