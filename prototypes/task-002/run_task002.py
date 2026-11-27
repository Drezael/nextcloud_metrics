#!/usr/bin/env python3
"""TASK-002 Testlauf (TEST-010/TEST-019-Prototypfaelle) gegen alle gepflegten Laborinstanzen.

Reproduktion (WSL, nach lab/setup.sh + lab/fixtures.sh):  python3 run_task002.py
Ergebnisse: results/<version>/*.json und results/summary.json
"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(HERE)
LAB = os.path.join(P, 'lab')
ENV = dict(l.strip().split('=', 1) for l in open(os.path.join(LAB, '.env')) if '=' in l)

LOCAL = ['admin', 'l-active1', 'l-active2', 'l-never1', 'l-never2', 'l-never3', 'l-disabled-init', 'l-disabled-never',
         'q-default', 'q-finite', 'q-zero', 'q-over', 'q-unlimited', 'q-never-finite', 'q-never-unlimited', 'q-never-default']
LDAP = [f'ldap-u{i:02d}' for i in range(1, 26)]
DISABLED_EXPECTED = {'l-disabled-init', 'l-disabled-never', 'ldap-u25'}

def sh(*args, check=True):
    r = subprocess.run(list(args), capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"{args}: {r.stderr}")
    return r.stdout

def probe(v, path, **env):
    out = sh('bash', os.path.join(P, 'lib', 'probe.sh'), f'ncmlab-nc{v}a-1', path, *[f'{k}={val}' for k, val in env.items()])
    return json.loads(out)

def sql(v, q):
    return sh('docker', 'exec', 'ncmlab-db-1', 'mariadb', '-uroot', f"-p{ENV['DB_ROOT_PW']}", '-N', '-B', f'nc{v}', '-e', q)

def snap(v, path):
    sh('python3', os.path.join(P, 'lib', 'snapshot.py'), 'take', str(v), path)

def diff(a, b):
    return json.loads(sh('python3', os.path.join(P, 'lib', 'snapshot.py'), 'diff', a, b))

def main():
    summary = {}
    for v in (33, 34, 35):
        rd = os.path.join(HERE, 'results', f'nc{v}')
        os.makedirs(rd, exist_ok=True)
        occ = lambda *a: sh('docker', 'exec', '-u', 'www-data', f'ncmlab-nc{v}a-1', 'php', 'occ', *a, check=False)
        # Laborvorbereitung: alle Spuren der LDAP-Konten in Nextcloud entfernen (Mapping, Accounts, Preferences)
        # => simuliert "LDAP-Konten, die Nextcloud noch nie gesehen hat" (Ausgangslage fuer neue Verzeichniskonten).
        # Nur Testharness/Labor; kein App-Erfassungsweg.
        ldap_like = "(uid LIKE 'ldap-u%%' OR uid LIKE 'l-active1\\_%%')"
        sql(v, "DELETE FROM oc_preferences WHERE userid LIKE 'ldap-u%' OR userid LIKE 'l-active1\\_%';"
               "DELETE FROM oc_accounts WHERE uid LIKE 'ldap-u%' OR uid LIKE 'l-active1\\_%';"
               "DELETE FROM oc_accounts_data WHERE uid LIKE 'ldap-u%' OR uid LIKE 'l-active1\\_%';"
               "DELETE FROM oc_ldap_user_mapping; DELETE FROM oc_ldap_group_mapping;")
        sh('docker', 'restart', f'ncmlab-nc{v}a-1')  # verwirft prozessuebergreifende APCu-Caches
        sh('bash', '-c', f'until docker exec -u www-data ncmlab-nc{v}a-1 php occ status >/dev/null 2>&1; do sleep 1; done')

        s0, s1, s1b, s2, s3 = (os.path.join(rd, f'snap{i}.json') for i in ('0', '1', '1b', '2', '3'))
        snap(v, s0)
        r1 = probe(v, 'task-002/inventory_probe.php', MODE='real', PAGE='7')
        snap(v, s1)
        # expliziter Admin-Schritt: LDAP-Konto deaktivieren (Fixture "deaktiviertes externes Konto")
        occ('user:disable', 'ldap-u25')
        snap(v, s1b)
        r2 = probe(v, 'task-002/inventory_probe.php', MODE='real', PAGE='7')
        snap(v, s2)
        rf = probe(v, 'task-002/inventory_probe.php', MODE='faults', PAGE='4')
        snap(v, s3)
        for name, obj in (('run1-real.json', r1), ('run2-real.json', r2), ('faults.json', rf)):
            json.dump(obj, open(os.path.join(rd, name), 'w'), indent=1, ensure_ascii=False)
        d01, dadm, d12, d23 = diff(s0, s1), diff(s1, s1b), diff(s1b, s2), diff(s2, s3)
        for name, obj in (('diff-before-run1.json', d01), ('diff-admin-disable.json', dadm), ('diff-run1-run2.json', d12), ('diff-run2-faults.json', d23)):
            json.dump(obj, open(os.path.join(rd, name), 'w'), indent=1, ensure_ascii=False)

        e2 = r2.get('E2_backend_cursor', {})
        got = set(e2.get('uids', []))
        got1 = set(r1.get('E2_backend_cursor', {}).get('uids', []))
        collision = sorted(u for u in got if re.fullmatch(r'l-active1_\d+', u))
        expected = set(LOCAL) | set(LDAP) | set(collision[:1])
        rows = r2.get('E2_rows', {})
        disabled_seen = {u for u, r in rows.items() if r.get('enabled') is False}
        never = sorted(u for u, r in rows.items() if r.get('lastLogin') == 0)
        summary[f'nc{v}'] = {
            'nextcloud': r1.get('nextcloud'), 'php': r1.get('php'), 'probe_ok': [r1.get('ok'), r2.get('ok'), rf.get('ok')],
            'E2_complete_flag': e2.get('complete'), 'E2_unique': len(got), 'expected_unique': len(expected),
            'E2_equals_expected': got == expected, 'E2_missing': sorted(expected - got), 'E2_unexpected': sorted(got - expected),
            'E2_run1_equals_run2': got1 == got,
            'E2_verification_pass_equal': r1.get('E2_verification_pass_equal'),
            'E2_anomalies': e2.get('anomalies'), 'ldap_collision_mapped_as': collision,
            'E1_search_unique': r1.get('E1_search_paging', {}).get('unique'),
            'E1_missing_count': len(r1.get('E1_search_paging', {}).get('missing_vs_E2', [])),
            'E1_duplicates': r1.get('E1_search_paging', {}).get('duplicates_across_pages'),
            'E3_unique': r1.get('E3_callForAllUsers', {}).get('unique'),
            'E3_missing': r1.get('E3_callForAllUsers', {}).get('missing_vs_E2'),
            'countUsers': r1.get('countUsers'), 'countUsersTotal': r1.get('countUsersTotal'),
            'disabled_expected_seen': sorted(DISABLED_EXPECTED & disabled_seen) == sorted(DISABLED_EXPECTED),
            'disabled_seen': sorted(disabled_seen),
            'never_logged_in_count': len(never),
            'side_effects_run1': {k: {'added_count': c.get('added_count'), 'removed_count': c.get('removed_count')} if k != 'datadir' else c for k, c in d01['changes'].items()},
            'admin_disable_changes': {k: c.get('added') for k, c in dadm['changes'].items()},
            'side_effects_run2_identical': d12['identical'],
            'side_effects_faults_identical': d23['identical'],
            'fault_scenarios': {k: {'complete_flag': s['walker']['complete'], 'accepted_as_complete': s['accepted_as_complete'],
                                    'verification_pass_equal': s['verification_pass_equal'],
                                    'anomalies': s['walker']['anomalies'], 'scenario_uids': s['scenario_uids'],
                                    'countUsersTotal': s['countUsersTotal'], 'count_equals_unique': s['count_equals_unique']}
                                for k, s in rf.get('scenarios', {}).items()},
        }
    json.dump(summary, open(os.path.join(HERE, 'results', 'summary.json'), 'w'), indent=1, ensure_ascii=False)
    compact = {v: {k: (f'<{len(x)} Eintraege>' if isinstance(x, list) and len(x) > 6 else x) for k, x in s.items() if k != 'fault_scenarios'}
               | {'faults': {n: [f['complete_flag'], f['accepted_as_complete'], f['verification_pass_equal'], f['count_equals_unique']] for n, f in s['fault_scenarios'].items()}}
               for v, s in summary.items()}
    print(json.dumps(compact, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
