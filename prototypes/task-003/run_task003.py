#!/usr/bin/env python3
"""TASK-003 Testlauf (TEST-009/TEST-010-Prototypfaelle): Quota-Leseweg C1 auf 33/34/35.

Reproduktion (WSL, nach lab/setup.sh, lab/fixtures.sh, task-002/run_task002.py):  python3 run_task003.py
"""
import json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(HERE)
LAB = os.path.join(P, 'lab')
ENV = dict(l.strip().split('=', 1) for l in open(os.path.join(LAB, '.env')) if '=' in l)
MiB = 1048576
D5 = 5 * MiB  # default_quota "5 MB" (Nextcloud rechnet binaer)

# Erwartung: (quotaKind, quotaBytes, usedBytes, freeBytes, utilizationPercent, status)
EXPECT = {
    'l-active1': ('limited', D5, MiB, D5 - MiB, 20.0, 'ok'),
    'l-active2': ('limited', D5, 0, D5, 0.0, 'ok'),
    'l-never1': ('limited', D5, None, None, None, 'not_initialized'),
    'l-never2': ('limited', D5, None, None, None, 'not_initialized'),
    'l-never3': ('limited', D5, None, None, None, 'not_initialized'),
    'l-disabled-init': ('limited', D5, 0, D5, 0.0, 'ok'),
    'l-disabled-never': ('limited', D5, None, None, None, 'not_initialized'),
    'q-default': ('limited', D5, MiB, D5 - MiB, 20.0, 'ok'),
    'q-finite': ('limited', 10 * MiB, 2 * MiB, 8 * MiB, 20.0, 'ok'),
    'q-zero': ('limited', 0, 0, 0, None, 'ok'),
    'q-over': ('limited', MiB, 3 * MiB, 0, 300.0, 'ok'),
    'q-unlimited': ('unlimited', None, MiB, None, None, 'ok'),
    'q-never-finite': ('limited', 10 * MiB, None, None, None, 'not_initialized'),
    'q-never-unlimited': ('unlimited', None, None, None, None, 'not_initialized'),
    'q-never-default': ('limited', D5, None, None, None, 'not_initialized'),
    'ldap-u01': ('limited', D5, MiB // 2, D5 - MiB // 2, 10.0, 'ok'),
}
FIELDS = ('quotaKind', 'quotaBytes', 'usedBytes', 'freeBytes', 'utilizationPercent', 'status')

def sh(*args, check=True, env=None):
    r = subprocess.run(list(args), capture_output=True, text=True, env=env)
    if check and r.returncode != 0:
        raise RuntimeError(f"{args}: {r.stderr}")
    return r.stdout

def probe(v, **env):
    return json.loads(sh('bash', os.path.join(P, 'lib', 'probe.sh'), f'ncmlab-nc{v}a-1', 'task-003/quota_probe.php',
                         *[f'{k}={val}' for k, val in env.items()]))

def sql(v, q):
    return sh('docker', 'exec', 'ncmlab-db-1', 'mariadb', '-uroot', f"-p{ENV['DB_ROOT_PW']}", '-N', '-B', f'nc{v}', '-e', q)

def snap(v, path):
    sh('python3', os.path.join(P, 'lib', 'snapshot.py'), 'take', str(v), path)

def diff(a, b):
    return json.loads(sh('python3', os.path.join(P, 'lib', 'snapshot.py'), 'diff', a, b))

def main():
    summary = {}
    for v in (33, 34, 35):
        c = f'ncmlab-nc{v}a-1'
        rd = os.path.join(HERE, 'results', f'nc{v}')
        os.makedirs(rd, exist_ok=True)
        occ = lambda *a: sh('docker', 'exec', '-u', 'www-data', '-e', f"OC_PASS={ENV['FIXTURE_USER_PW']}", c, 'php', 'occ', *a, check=False)
        # Vorbereitung: initialisiertes LDAP-Konto (Login + 512 KiB) und frisches Opferkonto fuer den Negativtest
        sh('docker', 'exec', c, 'sh', '-c', 'head -c 524288 /dev/urandom > /tmp/l.bin')
        sh('docker', 'exec', c, 'curl', '-s', '-o', '/dev/null', '-u', f"ldap-u01:{ENV['FIXTURE_USER_PW']}", '-T', '/tmp/l.bin',
           'http://localhost/remote.php/dav/files/ldap-u01/ldap.bin')
        occ('user:delete', 'q-never-default')
        occ('user:add', '--password-from-env', '--display-name=Fixture q-never-default', 'q-never-default')

        res = {}
        s0, s1 = os.path.join(rd, 'snap-c1-before.json'), os.path.join(rd, 'snap-c1-after.json')
        snap(v, s0)
        r1 = probe(v, MODE='c1')
        snap(v, s1)
        res['c1_side_effects'] = diff(s0, s1)
        json.dump(r1, open(os.path.join(rd, 'c1-all.json'), 'w'), indent=1, ensure_ascii=False)
        rows = r1.get('rows', {})
        mismatches = {}
        for uid, exp in EXPECT.items():
            got = rows.get(uid, {})
            g = tuple(got.get(f) for f in FIELDS)
            if g != exp:
                mismatches[uid] = {'expected': dict(zip(FIELDS, exp)), 'got': dict(zip(FIELDS, g))}
        res['c1_expected_mismatches'] = mismatches
        res['c1_status_counts'] = {}
        for r in rows.values():
            res['c1_status_counts'][r['status']] = res['c1_status_counts'].get(r['status'], 0) + 1
        res['c1_zero_for_unknown'] = [u for u, r in rows.items() if r['status'] != 'ok' and r.get('usedBytes') == 0]
        res['c1_ms_total'] = r1.get('ms')
        res['c1_rows'] = r1.get('count')

        # Querabgleich mit Nextcloud-Referenz (occ user:info) NUR fuer bereits initialisierte Konten
        cross = {}
        for uid, r in rows.items():
            if r['status'] == 'ok':
                info = json.loads(occ('user:info', uid, '--output=json') or '{}')
                ref = (info.get('storage') or {}).get('used')
                cross[uid] = {'c1': r['usedBytes'], 'occ_user_info': ref, 'equal': ref == r['usedBytes']}
        res['crosscheck_initialized'] = {'all_equal': all(x['equal'] for x in cross.values()), 'n': len(cross),
                                         'diffs': {u: x for u, x in cross.items() if not x['equal']}}

        # Fault: unvollstaendig gescannte Groesse (size=-1) -> unbekannt statt 0
        sid = sql(v, "SELECT storage_id FROM oc_mounts WHERE user_id='l-active2' AND mount_point='/l-active2/'").strip()
        old = sql(v, f"SELECT size FROM oc_filecache WHERE storage={sid} AND path='files'").strip()
        sql(v, f"UPDATE oc_filecache SET size=-1 WHERE storage={sid} AND path='files'")
        rf = probe(v, MODE='c1', ONLY='l-active2')
        sql(v, f"UPDATE oc_filecache SET size={old} WHERE storage={sid} AND path='files'")
        res['fault_unscanned'] = {k: rf['rows']['l-active2'].get(k) for k in ('status', 'usedBytes', 'errorCode')}

        # Fault: Backend-Ausfall (LDAP gestoppt)
        sh('docker', 'stop', 'ncmlab-ldap-1')
        rb = probe(v, MODE='c1', ONLY='ldap-u01,ldap-u02')
        sh('docker', 'start', 'ncmlab-ldap-1')
        sh('bash', '-c', "until docker exec ncmlab-ldap-1 ldapsearch -x -H ldap://localhost -b '' -s base >/dev/null 2>&1; do sleep 1; done")
        res['fault_backend_down'] = {u: {k: r.get(k) for k in ('status', 'usedBytes', 'errorCode', 'exception')} for u, r in rb.get('rows', {}).items()} if rb.get('ok') else rb

        # Konfiguration quota_include_external_storage=true -> Semantik nicht ohne FS-Setup lesbar
        occ('config:system:set', 'quota_include_external_storage', '--value=true', '--type=boolean')
        rq = probe(v, MODE='c1', ONLY='q-finite')
        occ('config:system:delete', 'quota_include_external_storage')
        res['config_include_external'] = {k: rq['rows']['q-finite'].get(k) for k in ('status', 'usedBytes', 'errorCode')}

        # Negativnachweis: Referenzpfad der provisioning_api auf nie angemeldetem Konto
        s2, s3 = os.path.join(rd, 'snap-neg-before.json'), os.path.join(rd, 'snap-neg-after.json')
        snap(v, s2)
        rn = probe(v, MODE='negative', UID='q-never-default')
        snap(v, s3)
        dn = diff(s2, s3)
        res['negative_getUserFolder'] = {'result': rn, 'side_effects_identical': dn['identical'],
                                         'changed': {k: (x.get('added_count', len(x.get('added', []))) if isinstance(x, dict) else x) for k, x in dn['changes'].items()},
                                         'datadir_added': dn['changes'].get('datadir', {}).get('added')}
        json.dump(dn, open(os.path.join(rd, 'diff-negative.json'), 'w'), indent=1, ensure_ascii=False)
        res['nextcloud'] = r1.get('nextcloud')
        summary[f'nc{v}'] = res
        json.dump(res, open(os.path.join(rd, 'summary.json'), 'w'), indent=1, ensure_ascii=False)
    json.dump(summary, open(os.path.join(HERE, 'results', 'summary.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1, ensure_ascii=False))

if __name__ == '__main__':
    main()
