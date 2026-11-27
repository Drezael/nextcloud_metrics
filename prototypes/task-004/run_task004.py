#!/usr/bin/env python3
"""TASK-004 Testlauf (TEST-004/006/007-Prototypfaelle): Koordination auf 33/34/35, zwei Knoten je Version.

Profile:  P1 = DB-Locking, kein verteilter Cache (Fallback-Fall)
          P2 = Redis fuer memcache.distributed + memcache.locking
          P3 = filelocking.enabled=false (Noop-Locking)
Stores:   appdata (A/B-Slots + SHA-256) und appconfig (IAppConfig, lazy)
Reproduktion (WSL, nach lab/setup.sh):  python3 run_task004.py [versionen...]
"""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(HERE)
LAB = os.path.join(P, 'lab')
N_PER_NODE = 8

def sh(*args, check=True):
    r = subprocess.run(list(args), capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"{args}: {r.stderr}")
    return r.stdout

def probe(container, **env):
    out = sh('bash', os.path.join(P, 'lib', 'probe.sh'), container, 'task-004/coord_probe.php', *[f'{k}={v}' for k, v in env.items()], check=False)
    try:
        return json.loads(out)
    except Exception:
        return {'ok': False, 'raw': out}

def parallel(v, n_per_node=N_PER_NODE, delay=4.0, **env):
    start_at = time.time() + delay
    jobs = [(f'ncmlab-nc{v}{node}-1') for node in ('a', 'b') for _ in range(n_per_node)]
    with ThreadPoolExecutor(max_workers=len(jobs)) as ex:
        return list(ex.map(lambda c: probe(c, START_AT=f'{start_at:.3f}', **env), jobs))

def occ(v, *a):
    return sh('docker', 'exec', '-u', 'www-data', f'ncmlab-nc{v}a-1', 'php', 'occ', *a, check=False)

def set_profile(v, prof):
    for k in ('memcache.distributed', 'memcache.locking', 'filelocking.enabled', 'filelocking.ttl'):
        occ(v, 'config:system:delete', k)
    if prof == 'P2':
        occ(v, 'config:system:set', 'redis', 'host', '--value=redis')
        occ(v, 'config:system:set', 'redis', 'port', '--value=6379', '--type=integer')
        occ(v, 'config:system:set', 'memcache.distributed', '--value=\\OC\\Memcache\\Redis')
        occ(v, 'config:system:set', 'memcache.locking', '--value=\\OC\\Memcache\\Redis')
    if prof == 'P3':
        occ(v, 'config:system:set', 'filelocking.enabled', '--value=false', '--type=boolean')

def results(rs):
    return [r.get('r', {}).get('result') if 'r' in r else ('ERR:' + str(r.get('exception') or r.get('raw') or r.get('fatal'))) for r in rs]

def race_suite(v, store):
    """T1 Start-Race, T2 Claim-Race, T3 Stapel-Claims ueber zwei Knoten."""
    out = {}
    probe(f'ncmlab-nc{v}a-1', ACTION='reset', STORE=store)
    rs = parallel(v, ACTION='start', STORE=store)
    res = results(rs)
    gens = {r['r'].get('generation') for r in rs if r.get('r', {}).get('result') in ('START', 'JOIN')}
    out['T1_start_race'] = {'results': {k: res.count(k) for k in set(res)}, 'distinct_generations': len(gens),
                            'providers': sorted({r.get('lockingProvider') for r in rs if r.get('lockingProvider')}),
                            'hosts': sorted({r.get('host') for r in rs if r.get('host')}),
                            'pass': res.count('START') == 1 and len(gens) == 1}
    gen = next(iter(gens)) if len(gens) == 1 else None
    if gen is None:
        return out
    rs = parallel(v, ACTION='claim', STORE=store, GEN=gen, WORK_ID='W1')
    res = results(rs)
    out['T2_claim_race_same_work'] = {'results': {k: res.count(k) for k in set(res)}, 'pass': res.count('CLAIMED') == 1}
    rs = parallel(v, n_per_node=4, ACTION='claim_loop', STORE=store, GEN=gen)
    claimed = [w for r in rs for w in r.get('claimed', [])]
    ids = [w[0] for w in claimed]
    final = probe(f'ncmlab-nc{v}a-1', ACTION='read', STORE=store)['doc']
    work = final['state']['work']
    out['T3_batch_claims'] = {'claims_total': len(ids), 'distinct': len(set(ids)), 'commit_results': sorted({w[1] for w in claimed}),
                              'per_work_claim_count': {k: w['claims'] for k, w in work.items()},
                              'states': {k: w['state'] for k, w in work.items()},
                              'pass': len(ids) == len(set(ids)) == 9 and all(work[f'W{i}']['claims'] == 1 for i in range(1, 11))}
    return out

def lease_suite(v, store):
    """T4 Lease, Drain und verspaeteter Commit (Fencing); Start nach Aufgabe des Laufs."""
    lease, grace = 4, 3
    probe(f'ncmlab-nc{v}a-1', ACTION='reset', STORE=store)
    st = probe(f'ncmlab-nc{v}a-1', ACTION='start', STORE=store, LEASE=lease, GRACE=grace)
    gen = st['r']['generation']
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=4) as ex:
        old = ex.submit(probe, f'ncmlab-nc{v}a-1', ACTION='late', STORE=store, GEN=gen, WORK_ID='W1', SLEEP='10', LEASE=lease, GRACE=grace)
        time.sleep(1.5)
        early = ex.submit(probe, f'ncmlab-nc{v}b-1', ACTION='claim_commit', STORE=store, GEN=gen, WORK_ID='W1',
                          START_AT=f'{t0 + 5.5:.3f}', LEASE=lease, GRACE=grace)   # nach Lease, vor Grace-Ende
        new = ex.submit(probe, f'ncmlab-nc{v}b-1', ACTION='claim_commit', STORE=store, GEN=gen, WORK_ID='W1',
                        START_AT=f'{t0 + 8.5:.3f}', LEASE=lease, GRACE=grace)     # nach Lease + Grace
        o, e, n = old.result(), early.result(), new.result()
    out = {'T4_fencing': {'old_claim': o['claim']['result'], 'old_commit_after_lease': (o.get('commit') or {}).get('result'),
                          'early_takeover_before_grace': e['claim']['result'], 'takeover_after_grace': n['claim']['result'],
                          'takeover_commit': (n.get('commit') or {}).get('result')}}
    t = out['T4_fencing']
    t['pass'] = (t['old_claim'] == 'CLAIMED' and t['early_takeover_before_grace'] == 'NO_FREE_WORK'
                 and t['takeover_after_grace'] == 'CLAIMED' and t['takeover_commit'] == 'COMMITTED'
                 and t['old_commit_after_lease'] in ('REJECTED_FOREIGN_OR_DONE', 'REJECTED_LEASE_EXPIRED'))
    # Aufgegebener Lauf: offener Claim auf W2, dann keine Aktivitaet -> Start erst nach Drain
    cl = probe(f'ncmlab-nc{v}a-1', ACTION='claim', STORE=store, GEN=gen, WORK_ID='W2', LEASE=lease, GRACE=grace)
    deadline = cl['r'].get('deadline')  # Serverzeit (int s); activityUntil = deadline; Drain-Ende = deadline + grace
    seq = []
    # Pruefzeitpunkte relativ zur Server-Deadline mit Sicherheitsabstand (time() hat Sekundenaufloesung,
    # docker-exec-Start ~0,5 s): 1) nach activityUntil, vor Drain-Ende  2) nach Drain-Ende
    for target in (deadline + 1.5, deadline + grace + 1.5):
        time.sleep(max(0, target - time.time()))
        r = probe(f'ncmlab-nc{v}b-1', ACTION='start', STORE=store, LEASE=lease, GRACE=grace)
        seq.append({'server_t': int(r.get('t', 0)), 'deadline': deadline, 'drain_end': deadline + grace, 'result': r['r']['result']})
    out['T4b_restart_after_abandon'] = {'sequence': seq, 'pass': seq[0]['result'] == 'BUSY_DRAIN' and seq[1]['result'] == 'START'}
    return out

def crash_suite(v):
    """T5 Absturz (SIGKILL) mit gehaltener Sperre: fail closed; Wiederaufnahme nach TTL (Redis) bzw. erst nach
    TTL + Core-Job OCA\\Files\\BackgroundJob\\CleanupFileLocks (DB-Locking; Nextcloud-Cron, kein App-Job)."""
    ttl = 15
    occ(v, 'config:system:set', 'filelocking.ttl', f'--value={ttl}', '--type=integer')
    c = probe(f'ncmlab-nc{v}a-1', ACTION='hold_and_crash')
    t0 = time.time()
    first_ok = None
    blocked = 0
    while time.time() - t0 < ttl + 10:
        r = probe(f'ncmlab-nc{v}b-1', ACTION='try_lock')
        if r.get('acquired'):
            first_ok = round(time.time() - t0, 1)
            break
        blocked += 1
        time.sleep(1)
    after_job = None
    job_out = None
    if first_ok is None:
        jobs = json.loads(occ(v, 'background-job:list', '--class=OCA\\Files\\BackgroundJob\\CleanupFileLocks', '--output=json') or '[]')
        if jobs:
            job_out = occ(v, 'background-job:execute', jobs[0]['id'], '--force-execute').strip()[-200:]
        after_job = probe(f'ncmlab-nc{v}b-1', ACTION='try_lock').get('acquired')
    occ(v, 'config:system:delete', 'filelocking.ttl')
    return {'T5_crash_with_lock': {'blocked_attempts': blocked, 'lock_free_without_cleanup_after_s': first_ok, 'ttl_s': ttl,
                                   'acquired_after_core_cleanup_job': after_job, 'cleanup_job_output': job_out,
                                   'pass': blocked > 0 and (first_ok is None or first_ok >= ttl - 2) and (first_ok is not None or after_job is True)}}

def partial_write_suite(v):
    """T6 Teilwrite im AppData-Kontrollzustand (Absturz beim Schreiben)."""
    store = 'appdata'
    probe(f'ncmlab-nc{v}a-1', ACTION='reset', STORE=store)
    gen = probe(f'ncmlab-nc{v}a-1', ACTION='start', STORE=store)['r']['generation']
    before = probe(f'ncmlab-nc{v}a-1', ACTION='read', STORE=store)['doc']
    bad = probe(f'ncmlab-nc{v}a-1', ACTION='claim', STORE=store, GEN=gen, WORK_ID='W1', FAULT_PARTIAL_WRITE='1')
    after = probe(f'ncmlab-nc{v}b-1', ACTION='read', STORE=store)['doc']
    good = probe(f'ncmlab-nc{v}b-1', ACTION='claim', STORE=store, GEN=gen, WORK_ID='W1')
    final = probe(f'ncmlab-nc{v}a-1', ACTION='read', STORE=store)['doc']
    return {'T6_partial_write': {'rev_before': before['rev'], 'faulty_claim_reported': bad['r']['result'],
                                 'rev_after_crash_read': after['rev'], 'w1_after_crash': after['state']['work']['W1']['state'],
                                 'reclaim_after_recovery': good['r']['result'], 'rev_final': final['rev'],
                                 'pass': after['rev'] == before['rev'] and after['state']['work']['W1']['state'] == 'pending'
                                         and good['r']['result'] == 'CLAIMED' and final['rev'] == before['rev'] + 1}}

def eviction_suite(v, store):
    """T7 Eviction des verteilten Caches (P2): Kontrollzustand bleibt, Payload-Verlust wird erkannt."""
    probe(f'ncmlab-nc{v}a-1', ACTION='reset', STORE=store)
    gen = probe(f'ncmlab-nc{v}a-1', ACTION='start', STORE=store)['r']['generation']
    probe(f'ncmlab-nc{v}a-1', ACTION='cache_put')
    pre = probe(f'ncmlab-nc{v}b-1', ACTION='cache_get')['present']
    sh('docker', 'exec', 'ncmlab-redis-1', 'redis-cli', 'FLUSHALL')
    post = probe(f'ncmlab-nc{v}b-1', ACTION='cache_get')['present']
    st = probe(f'ncmlab-nc{v}b-1', ACTION='read', STORE=store)['doc']['state']
    j = probe(f'ncmlab-nc{v}b-1', ACTION='start', STORE=store)['r']
    return {f'T7_eviction_{store}': {'payload_before': pre, 'payload_after_flush': post, 'control_generation_kept': st['generation'] == gen,
                                     'start_after_flush': j['result'], 'pass': pre and not post and st['generation'] == gen and j['result'] == 'JOIN'}}

def main():
    versions = [int(x) for x in sys.argv[1:]] or [33, 34, 35]
    sh('docker', 'compose', '-p', 'ncmlab', '-f', os.path.join(LAB, 'compose.yml'), '--profile', 'nodeb', 'up', '-d',
       *[f'nc{v}b' for v in versions])
    for v in versions:
        sh('bash', '-c', f'until docker exec -u www-data ncmlab-nc{v}b-1 php occ status 2>/dev/null | grep -q "installed: true"; do sleep 2; done')
    summary = {}
    for v in versions:
        res = {}
        for prof in ('P1', 'P2'):
            set_profile(v, prof)
            res[prof] = {'safety': probe(f'ncmlab-nc{v}a-1', ACTION='safety')}
            for store in ('appdata', 'appconfig'):
                res[prof][store] = race_suite(v, store)
            res[prof]['appdata'].update(lease_suite(v, 'appdata'))
            res[prof]['appconfig'].update(lease_suite(v, 'appconfig'))
            res[prof].update(crash_suite(v))
            if prof == 'P1':
                res[prof].update(partial_write_suite(v))
            if prof == 'P2':
                res[prof].update(eviction_suite(v, 'appdata'))
                res[prof].update(eviction_suite(v, 'appconfig'))
        set_profile(v, 'P3')
        saf = probe(f'ncmlab-nc{v}a-1', ACTION='safety')
        blocked = probe(f'ncmlab-nc{v}a-1', ACTION='start', STORE='appdata')
        probe(f'ncmlab-nc{v}a-1', ACTION='reset', STORE='appdata')
        unsafe = parallel(v, ACTION='start', STORE='appdata', SKIP_SAFETY='1')
        ur = results(unsafe)
        res['P3'] = {'safety': saf, 'start_with_guard': blocked.get('r'),
                     'without_guard_start_race': {k: ur.count(k) for k in set(ur)},
                     'pass': saf.get('safe') is False and blocked.get('r', {}).get('result') == 'BLOCKED'}
        set_profile(v, 'P1')
        summary[f'nc{v}'] = res
        os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
        json.dump(res, open(os.path.join(HERE, 'results', f'nc{v}.json'), 'w'), indent=1, ensure_ascii=False)
    json.dump(summary, open(os.path.join(HERE, 'results', 'summary.json'), 'w'), indent=1, ensure_ascii=False)

    def passes(d, path=''):
        for k, x in d.items():
            if isinstance(x, dict):
                if 'pass' in x:
                    print(f'{path}{k}: {"PASS" if x["pass"] else "FAIL"}  {json.dumps({kk: vv for kk, vv in x.items() if kk != "pass"}, ensure_ascii=False)[:260]}')
                passes(x, f'{path}{k}/')
    passes(summary)

if __name__ == '__main__':
    main()
