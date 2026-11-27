#!/bin/bash
# Baut das isolierte Labor auf: MariaDB, Redis, OpenLDAP, Nextcloud 33/34/35 (Knoten a).
# Reproduktion: bash setup.sh   (idempotent; Abbau: docker compose -p ncmlab down -v)
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -f .env ]; then
  gen() { head -c 24 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24; }
  {
    echo "NC_ADMIN_PW=$(gen)"; echo "DB_PW=$(gen)"; echo "DB_ROOT_PW=$(gen)"
    echo "LDAP_ADMIN_PW=$(gen)"; echo "FIXTURE_USER_PW=Fx-$(gen)"
  } > .env
  chmod 600 .env
fi
DC="docker compose -p ncmlab -f compose.yml"
$DC up -d db redis ldap
until docker exec ncmlab-db-1 mariadb-admin ping -uroot -p"$(grep DB_ROOT_PW .env | cut -d= -f2)" --silent 2>/dev/null; do sleep 2; done
$DC up -d nc33a nc34a nc35a
for v in 33 34 35; do
  c=ncmlab-nc${v}a-1
  echo -n "warte auf Installation $c "
  for i in $(seq 1 180); do
    if docker exec -u www-data "$c" php occ status --output=json 2>/dev/null | grep -q '"installed":true'; then echo ok; break; fi
    sleep 5; echo -n .
  done
  docker exec -u www-data "$c" php occ status
done
