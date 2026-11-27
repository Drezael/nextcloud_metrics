#!/bin/bash
# Synthetische Testfixtures (TASK-002/003). Nur Laborinstanzen; keine Produktivkonten.
# Reproduktion: bash fixtures.sh   (nach setup.sh; idempotent soweit moeglich)
set -uo pipefail
cd "$(dirname "$0")"
set -a; . ./.env; set +a

echo "== LDAP-Fixture (einmalig, gemeinsam fuer alle Instanzen)"
LDIF=/tmp/ncm-fixture.ldif
{
  echo "dn: ou=people,dc=example,dc=test"; echo "objectClass: organizationalUnit"; echo "ou: people"; echo
  for i in $(seq -w 1 25); do
    echo "dn: uid=ldap-u$i,ou=people,dc=example,dc=test"
    echo "objectClass: inetOrgPerson"; echo "uid: ldap-u$i"; echo "cn: LDAP User $i"; echo "sn: User$i"
    echo "mail: ldap-u$i@example.test"; echo "userPassword: $FIXTURE_USER_PW"; echo
  done
  # Kollisionsfall: gleiche uid wie ein lokales Konto
  echo "dn: uid=l-active1,ou=people,dc=example,dc=test"
  echo "objectClass: inetOrgPerson"; echo "uid: l-active1"; echo "cn: LDAP Collision"; echo "sn: Collision"; echo "userPassword: $FIXTURE_USER_PW"; echo
} > "$LDIF"
docker cp "$LDIF" ncmlab-ldap-1:/tmp/fixture.ldif
until docker exec ncmlab-ldap-1 ldapsearch -x -H ldap://localhost -b dc=example,dc=test -D cn=admin,dc=example,dc=test -w "$LDAP_ADMIN_PW" -s base >/dev/null 2>&1; do sleep 2; done
docker exec ncmlab-ldap-1 ldapadd -c -x -H ldap://localhost -D cn=admin,dc=example,dc=test -w "$LDAP_ADMIN_PW" -f /tmp/fixture.ldif >/dev/null 2>&1 || true
echo "LDAP-Personen: $(docker exec ncmlab-ldap-1 ldapsearch -x -H ldap://localhost -b ou=people,dc=example,dc=test -D cn=admin,dc=example,dc=test -w "$LDAP_ADMIN_PW" '(objectClass=inetOrgPerson)' dn | grep -c '^dn:')"

for v in 33 34 35; do
  c=ncmlab-nc${v}a-1
  occ() { docker exec -u www-data -e OC_PASS="$FIXTURE_USER_PW" "$c" php occ "$@"; }
  dav() { # uid method path [datei]
    local u=$1 m=$2 p=$3 f=${4:-}
    if [ -n "$f" ]; then
      docker exec "$c" curl -s -o /dev/null -w "%{http_code}" -u "$u:$FIXTURE_USER_PW" -T "$f" "http://localhost/remote.php/dav/files/$u/$p"
    else
      docker exec "$c" curl -s -o /dev/null -w "%{http_code}" -u "$u:$FIXTURE_USER_PW" -X "$m" -H 'Depth: 0' "http://localhost/remote.php/dav/files/$u/$p"
    fi
  }
  init_user() { echo -n " init:$1=$(dav "$1" PROPFIND '')"; }
  upload() { docker exec "$c" sh -c "head -c $2 /dev/urandom > /tmp/up-$1.bin"; echo -n " up:$1=$(dav "$1" PUT test.bin /tmp/up-$1.bin)"; }
  echo; echo "== $c"
  # Deterministische Belegung: kein Skeleton/Template-Kopieren beim ersten Login (nur Labor).
  occ config:system:set skeletondirectory --value='' >/dev/null
  occ config:system:set templatedirectory --value='' >/dev/null
  # Reset lokaler Fixture-Konten (nur Database-Backend, nur Fixture-Praefixe)
  # (explizite Liste statt user:list, damit keine LDAP-Enumeration/Mapping vor TASK-002 ausgeloest wird)
  for u in l-active1 l-active2 l-never1 l-never2 l-never3 l-disabled-init l-disabled-never \
           q-default q-finite q-zero q-over q-unlimited q-never-finite q-never-unlimited q-never-default; do
    occ user:delete "$u" >/dev/null 2>&1 || true
  done
  occ config:app:set files default_quota --value="5 MB" >/dev/null
  for u in l-active1 l-active2 l-never1 l-never2 l-never3 l-disabled-init l-disabled-never \
           q-default q-finite q-zero q-over q-unlimited q-never-finite q-never-unlimited q-never-default; do
    occ user:add --password-from-env --display-name="Fixture $u" "$u" >/dev/null 2>&1 || true
  done
  occ user:setting q-finite files quota "10 MB"; occ user:setting q-zero files quota "0 B"
  occ user:setting q-unlimited files quota none; occ user:setting q-never-finite files quota "10 MB"
  occ user:setting q-never-unlimited files quota none
  init_user l-active1; upload l-active1 1048576; init_user l-active2
  init_user l-disabled-init; occ user:disable l-disabled-init >/dev/null; occ user:disable l-disabled-never >/dev/null
  init_user q-default; upload q-default 1048576
  init_user q-finite; upload q-finite 2097152
  init_user q-zero
  init_user q-over; upload q-over 3145728; occ user:setting q-over files quota "1 MB"
  init_user q-unlimited; upload q-unlimited 1048576
  echo
  echo "-- LDAP-Backend konfigurieren"
  occ app:enable user_ldap >/dev/null
  if ! occ ldap:show-config s01 >/dev/null 2>&1; then occ ldap:create-empty-config >/dev/null; fi
  for kv in "ldapHost ldap" "ldapPort 389" "ldapAgentName cn=admin,dc=example,dc=test" "ldapAgentPassword $LDAP_ADMIN_PW" \
            "ldapBase dc=example,dc=test" "ldapBaseUsers ou=people,dc=example,dc=test" "ldapBaseGroups dc=example,dc=test" \
            "ldapUserFilter (objectClass=inetOrgPerson)" "ldapUserFilterObjectclass inetOrgPerson" \
            "ldapLoginFilter (&(objectClass=inetOrgPerson)(uid=%uid))" "ldapUserDisplayName cn" "ldapEmailAttribute mail" \
            "ldapExpertUsernameAttr uid" "ldapPagingSize 10" "ldapConfigurationActive 1"; do
    k=${kv%% *}; val=${kv#* }
    occ ldap:set-config s01 "$k" "$val" >/dev/null
  done
  occ ldap:test-config s01
done
