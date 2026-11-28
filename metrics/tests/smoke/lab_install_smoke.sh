#!/bin/bash
# SPDX-FileCopyrightText: 2026 The Metrics app authors
# SPDX-License-Identifier: AGPL-3.0-or-later
#
# Install/enable/disable smoke test (TASK-007, TEST-015 part) against the isolated lab
# from prototypes/lab (project ncmlab, nodes a+b per version on a shared volume/DB).
# Usage: tests/smoke/lab_install_smoke.sh [33 34 35]
# Prerequisite: scripts/build.sh has produced js/. Synthetic lab only - never a production instance.
set -uo pipefail
cd "$(dirname "$0")/../.."
APP="$PWD"
LAB_ENV="$APP/../prototypes/lab/.env"
VERSIONS=("$@"); [ $# -eq 0 ] && VERSIONS=(33 34 35)
DB_ROOT_PW=$(grep '^DB_ROOT_PW=' "$LAB_ENV" | cut -d= -f2)

pass=0; fail=0
check() { # name, condition-result(0=ok), detail
  if [ "$2" -eq 0 ]; then pass=$((pass+1)); echo "  PASS $1"; else fail=$((fail+1)); echo "  FAIL $1 :: $3"; fi
}
occ() { local c=$1; shift; docker exec -u www-data "$c" php occ --no-ansi "$@"; }
sql() { docker exec ncmlab-db-1 mariadb -uroot -p"$DB_ROOT_PW" -N -B "nc$1" -e "$2"; }
http() { docker exec "$1" curl -s -o /dev/null -w '%{http_code}' "http://localhost$2"; }
appver() { occ "$1" app:list --output=json | docker exec -i "$1" php -r '$j=json_decode(stream_get_contents(STDIN),true); echo $j["enabled"]["metrics"] ?? ($j["disabled"]["metrics"] ?? "absent") , isset($j["enabled"]["metrics"]) ? "/enabled" : (isset($j["disabled"]["metrics"]) ? "/disabled" : "");'; }

# Release-like file set: no sources, tooling or dev dependencies on the server.
STAGE=$(mktemp -d); trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/metrics"
cp -r appinfo lib templates l10n js LICENSES "$STAGE/metrics/" 2>/dev/null
[ -d "$STAGE/metrics/js" ] || { echo "js/ missing - run scripts/build.sh first"; exit 2; }

for v in "${VERSIONS[@]}"; do
  a=ncmlab-nc${v}a-1; b=ncmlab-nc${v}b-1
  echo "== Nextcloud $v ($(occ "$a" status --output=json | docker exec -i "$a" php -r 'echo json_decode(stream_get_contents(STDIN),true)["versionstring"];'))"
  docker cp "$APP/appinfo/info.xml" "$a:/tmp/metrics-info.xml" >/dev/null
  out=$(docker exec "$a" php -r 'libxml_use_internal_errors(true); $d=new DOMDocument(); $d->load("/tmp/metrics-info.xml");
    if ($d->schemaValidate("/var/www/html/resources/app-info.xsd")) { exit(0); }
    foreach (libxml_get_errors() as $e) { echo trim($e->message), "; "; } exit(1);'); rc=$?
  docker exec "$a" rm -f /tmp/metrics-info.xml
  check "info.xml valid against server resources/app-info.xsd" $rc "$out"
  # clean start
  occ "$a" app:remove metrics >/dev/null 2>&1; docker exec "$a" rm -rf /var/www/html/custom_apps/metrics
  tables_before=$(sql "$v" "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='nc$v'")
  jobs_before=$(sql "$v" "SELECT COUNT(*) FROM oc_jobs")
  logsz=$(docker exec "$a" sh -c 'stat -c %s /var/www/html/data/nextcloud.log 2>/dev/null || echo 0')

  docker cp "$STAGE/metrics" "$a:/var/www/html/custom_apps/metrics" >/dev/null
  docker exec "$a" chown -R www-data:www-data /var/www/html/custom_apps/metrics

  out=$(occ "$a" app:enable metrics 2>&1); rc=$?
  check "app:enable metrics" $rc "$out"
  st=$(appver "$a"); [ "$st" = "0.1.0/enabled" ]; check "app:list: 0.1.0 enabled on node a" $? "$st"
  if docker ps --format '{{.Names}}' | grep -qx "$b"; then
    st=$(appver "$b"); [ "$st" = "0.1.0/enabled" ]; check "app:list: 0.1.0 enabled on node b (shared DB/volume)" $? "$st"
  fi
  p=$(occ "$a" app:getpath metrics); [ "$p" = "/var/www/html/custom_apps/metrics" ]; check "app:getpath" $? "$p"

  tables_after=$(sql "$v" "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='nc$v'")
  [ "$tables_before" = "$tables_after" ]; check "no new database tables" $? "$tables_before -> $tables_after"
  jobs=$(sql "$v" "SELECT COUNT(*) FROM oc_jobs WHERE class LIKE 'OCA%Metrics%'")
  [ "$jobs" = "0" ]; check "no background jobs registered (REQ-018)" $? "$jobs jobs"
  jobs_after=$(sql "$v" "SELECT COUNT(*) FROM oc_jobs"); [ "$jobs_before" = "$jobs_after" ]; check "oc_jobs unchanged" $? "$jobs_before -> $jobs_after"
  cfg=$(sql "$v" "SELECT GROUP_CONCAT(configkey ORDER BY configkey) FROM oc_appconfig WHERE appid='metrics'")
  echo "  info appconfig keys: $cfg"
  ad=$(docker exec "$a" sh -c 'ls -d /var/www/html/data/appdata_*/metrics 2>/dev/null | wc -l'); [ "$ad" = "0" ]; check "no AppData folder created" $? "$ad"

  c=$(http "$a" /index.php/apps/metrics/); [ "$c" = "404" ]; check "no page route yet (GET /apps/metrics/ -> 404)" $? "$c"
  c=$(http "$a" /ocs/v2.php/apps/metrics/api/v1/metrics); [ "$c" != "200" ]; check "no OCS endpoint (-> $c)" $? "$c"

  out=$(occ "$a" app:disable metrics 2>&1); rc=$?; check "app:disable" $rc "$out"
  # disabled entries are listed as "<version> (installed <version>)"
  st=$(appver "$a"); [[ "$st" == 0.1.0*/disabled ]]; check "state disabled" $? "$st"
  out=$(occ "$a" app:enable metrics 2>&1); rc=$?; check "re-enable" $rc "$out"
  st=$(appver "$a"); [ "$st" = "0.1.0/enabled" ]; check "state enabled after re-enable" $? "$st"
  # Nextcloud 33 app:remove refuses disabled apps ("is not enabled"); 34/35 accept both states.
  # Removing from the enabled state works on all versions (core disables first, then deletes the files).
  out=$(occ "$a" app:remove metrics 2>&1); rc=$?; check "app:remove (from enabled state)" $rc "$out"
  st=$(appver "$a"); [ "$st" = "absent" ]; check "absent after remove" $? "$st"
  f=$(docker exec "$a" sh -c 'test -e /var/www/html/custom_apps/metrics && echo present || echo gone'); [ "$f" = "gone" ]; check "app files removed" $? "$f"
  left=$(sql "$v" "SELECT GROUP_CONCAT(CONCAT(configkey,'=',configvalue) ORDER BY configkey) FROM oc_appconfig WHERE appid='metrics'")
  echo "  info core appconfig rows left after remove: $left"

  errs=$(docker exec "$a" sh -c "tail -c +$((logsz+1)) /var/www/html/data/nextcloud.log 2>/dev/null" | docker exec -i "$a" php -r '
    $n=0; while(($l=fgets(STDIN))!==false){ $j=json_decode($l,true); if(!$j) continue;
      if(($j["level"]??0)>=2 && (stripos($l,"metrics")!==false)){ $n++; fwrite(STDERR, substr($j["message"]??"",0,200)."\n"); } } echo $n;')
  [ "$errs" = "0" ]; check "no warnings/errors mentioning metrics in nextcloud.log" $? "$errs entries"
done
echo "== total: $pass passed, $fail failed"
[ "$fail" -eq 0 ]
