#!/usr/bin/env python3
"""Nebenwirkungs-Snapshot einer Laborinstanz (TASK-002/003).

Liest NUR im Testharness (nicht als App-Erfassungsweg!) benutzerbezogene Core-Tabellen und das
Datenverzeichnis, um Vorher/Nachher-Zustaende zu vergleichen.

  snapshot.py take <version> <datei.json>
  snapshot.py diff <vorher.json> <nachher.json>
"""
import hashlib, json, os, subprocess, sys

LAB = os.path.join(os.path.dirname(__file__), '..', 'lab')

def env():
    e = {}
    for line in open(os.path.join(LAB, '.env')):
        k, _, v = line.strip().partition('=')
        e[k] = v
    return e

TABLES = {
    'users': "SELECT uid FROM oc_users ORDER BY uid",
    'preferences': "SELECT userid, appid, configkey, configvalue FROM oc_preferences ORDER BY userid, appid, configkey",
    'accounts': "SELECT uid, data FROM oc_accounts ORDER BY uid",
    'ldap_user_mapping': "SELECT owncloud_name, ldap_dn FROM oc_ldap_user_mapping ORDER BY owncloud_name",
    'mounts': "SELECT user_id, mount_point, storage_id, root_id, mount_provider_class FROM oc_mounts ORDER BY user_id, mount_point",
    'storages': "SELECT numeric_id, id, available FROM oc_storages ORDER BY numeric_id",
    'filecache': "SELECT storage, path, size FROM oc_filecache WHERE path NOT LIKE 'appdata\\_%' ORDER BY storage, path",
    'group_user': "SELECT gid, uid FROM oc_group_user ORDER BY gid, uid",
}

def q(version, sql):
    pw = env()['DB_ROOT_PW']
    out = subprocess.run(['docker', 'exec', 'ncmlab-db-1', 'mariadb', '-uroot', f'-p{pw}', '-N', '-B', f'nc{version}', '-e', sql],
                         capture_output=True, text=True)
    if out.returncode != 0:
        if "doesn't exist" in out.stderr:
            return None
        raise RuntimeError(out.stderr)
    return [l for l in out.stdout.splitlines() if l]

def datadir(version):
    out = subprocess.run(['docker', 'exec', f'ncmlab-nc{version}a-1', 'sh', '-c',
                          "cd /var/www/html/data && find . -maxdepth 3 -not -path './appdata_*' -not -name 'nextcloud.log*' -not -name '.ocdata' -not -name 'index.html' -not -name '.htaccess' -printf '%P|%y\\n' | sort"],
                         capture_output=True, text=True)
    return [l for l in out.stdout.splitlines() if l]

def take(version, path):
    snap = {'version': version, 'tables': {}, 'datadir': datadir(version)}
    for name, sql in TABLES.items():
        rows = q(version, sql)
        snap['tables'][name] = rows
    json.dump(snap, open(path, 'w'), indent=1)
    summary = {k: (None if v is None else len(v)) for k, v in snap['tables'].items()}
    summary['datadir_entries'] = len(snap['datadir'])
    print(json.dumps(summary))

def diff(a_path, b_path):
    a, b = json.load(open(a_path)), json.load(open(b_path))
    changes = {}
    for name in TABLES:
        ra, rb = set(a['tables'].get(name) or []), set(b['tables'].get(name) or [])
        if ra != rb:
            changes[name] = {'added': sorted(rb - ra)[:50], 'removed': sorted(ra - rb)[:50],
                             'added_count': len(rb - ra), 'removed_count': len(ra - rb)}
    da, db = set(a['datadir']), set(b['datadir'])
    if da != db:
        changes['datadir'] = {'added': sorted(db - da), 'removed': sorted(da - db)}
    print(json.dumps({'identical': not changes, 'changes': changes}, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'take':
        take(sys.argv[2], sys.argv[3])
    elif cmd == 'diff':
        diff(sys.argv[2], sys.argv[3])
