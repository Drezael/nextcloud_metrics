#!/usr/bin/env python3
"""Formale Paketpruefung (Nachbau der Pruefkategorien aus validation.json 1.0) und Manifest-Erzeugung.

  python3 nachweise/pruefung/validate_package.py            # nur pruefen
  python3 nachweise/pruefung/validate_package.py --write    # validation.json + manifest.json schreiben

Prueft Struktur und Konsistenz, NICHT fachliche Korrektheit, Implementierung oder Freigabe.
Benoetigt: python3, jsonschema.
"""
import csv, glob, hashlib, json, os, re, sys
from collections import defaultdict, deque

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
errors, warnings, checks = [], [], []

def check(name):
    checks.append(name)

def err(msg):
    errors.append(msg)

plan = json.load(open(f'{R}/plan.json', encoding='utf8'))
schema = json.load(open(f'{R}/plan.schema.json', encoding='utf8'))
order = json.load(open(f'{R}/task-order.json', encoding='utf8'))

# 1 Schema
check('JSON schema')
import jsonschema
for e in jsonschema.Draft202012Validator(schema).iter_errors(plan) if schema.get('$schema', '').endswith('2020-12/schema') \
        else jsonschema.validators.validator_for(schema)(schema).iter_errors(plan):
    err(f"Schema: {'/'.join(map(str, e.path))}: {e.message[:160]}")

# 2 IDs
check('unique IDs and typed references')
COLL = {'sources': 'SRC', 'requirements': 'REQ', 'decisions': 'DEC', 'risks': 'RISK', 'milestones': 'MS',
        'tasks': 'TASK', 'tests': 'TEST', 'blockers': 'BLOCK', 'flows': 'FLOW'}
ids = {}
for coll, pre in COLL.items():
    for x in plan[coll]:
        if x['id'] in ids:
            err(f"Doppelte ID {x['id']}")
        if not x['id'].startswith(pre + '-'):
            err(f"ID {x['id']} passt nicht zu {coll}")
        ids[x['id']] = coll
IDRE = re.compile(r'^(SRC|REQ|DEC|RISK|MS|TASK|TEST|BLOCK|FLOW)-[A-Z0-9]+(?:-[A-Z0-9]+)*$')

def walk(o, key=''):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, k)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v, key)
    elif isinstance(o, str) and (key.endswith('_id') or key.endswith('_ids') or key == 'depends_on') and IDRE.match(o):
        yield key, o

for coll in COLL:
    for x in plan[coll]:
        for k, ref in walk({kk: vv for kk, vv in x.items() if kk != 'id'}):
            if ref not in ids:
                err(f"{x['id']}.{k}: unbekannte Referenz {ref}")
if plan['entry_flow_id'] not in ids:
    err('entry_flow_id unbekannt')

by = {x['id']: x for c in COLL for x in plan[c]}
tasks = {t['id']: t for t in plan['tasks']}

# 3 Abdeckung
check('planned requirement/task/test coverage')
for r in plan['requirements']:
    if r['disposition'] != 'planned':
        continue
    if not any(r['id'] in t['requirement_ids'] for t in plan['tasks']):
        err(f"{r['id']} ohne Task")
    if not any(r['id'] in t['requirement_ids'] for t in plan['tests']):
        err(f"{r['id']} ohne Test")

# 4 DAG + Meilensteine
check('task DAG and milestone consistency')
indeg = {t: 0 for t in tasks}
succ = defaultdict(list)
for t in tasks.values():
    for d in t['depends_on']:
        succ[d].append(t['id'])
        indeg[t['id']] += 1
q = deque(sorted(k for k, v in indeg.items() if v == 0))
seen = []
while q:
    n = q.popleft()
    seen.append(n)
    for s in succ[n]:
        indeg[s] -= 1
        if indeg[s] == 0:
            q.append(s)
if len(seen) != len(tasks):
    err('Zyklus in Task-Abhaengigkeiten')
pos = {t: i for i, t in enumerate(order['order'])}
if set(pos) != set(tasks):
    err('task-order.json order != Taskmenge')
wave = {t: i for i, w in enumerate(order['dependency_waves']) for t in w}
for t in tasks.values():
    for d in t['depends_on']:
        if pos.get(d, -1) >= pos.get(t['id'], -1):
            err(f"order: {d} nicht vor {t['id']}")
        if wave.get(d, -1) >= wave.get(t['id'], -1):
            err(f"Welle: {d} nicht vor {t['id']}")
for m in plan['milestones']:
    for tid in m['task_ids']:
        if tasks[tid]['milestone_id'] != m['id']:
            err(f"{tid} milestone_id != {m['id']}")
for t in tasks.values():
    if t['id'] not in by[t['milestone_id']]['task_ids']:
        err(f"{t['id']} fehlt in {t['milestone_id']}.task_ids")

# 5 Blocker
check('blocker consistency')
for b in plan['blockers']:
    if b['status'] == 'open':
        for tid in b['affected_task_ids']:
            t = tasks[tid]
            if t['status'] != 'blocked' or b['id'] not in t['blocker_ids']:
                err(f"{b['id']}: {tid} nicht als blocked mit Blocker markiert")
        if b['id'] in tasks[b['resolution_task_id']]['blocker_ids']:
            err(f"{b['id']}: Klaerungsaufgabe selbst blockiert")
for t in tasks.values():
    for bid in t['blocker_ids']:
        if t['id'] not in by[bid]['affected_task_ids']:
            err(f"{t['id']} referenziert {bid}, dort nicht gelistet")
    if t['status'] == 'blocked' and not t['blocker_ids']:
        err(f"{t['id']} blocked ohne Blocker")

# 6 PAP
check('PAP start/end/branch/reachability and subprocess references')
for f in plan['flows']:
    nodes = {n['id']: n for n in f['nodes']}
    out = defaultdict(list)
    for e in f['edges']:
        if e['from'] not in nodes or e['to'] not in nodes:
            err(f"{f['id']}: Kante mit unbekanntem Knoten")
        out[e['from']].append(e)
    starts = [n for n in nodes.values() if n['kind'] == 'start']
    if len(starts) != 1:
        err(f"{f['id']}: {len(starts)} Startknoten")
    if not any(n['kind'] == 'end' for n in nodes.values()):
        err(f"{f['id']}: kein Endknoten")
    for n in nodes.values():
        if n['kind'] == 'end' and out[n['id']]:
            err(f"{f['id']}/{n['id']}: Endknoten mit Ausgang")
        if n['kind'] != 'end' and not out[n['id']]:
            err(f"{f['id']}/{n['id']}: Sackgasse")
        if n['kind'] == 'decision' and (len(out[n['id']]) < 2 or not all(e['label'] for e in out[n['id']])):
            err(f"{f['id']}/{n['id']}: Entscheidung ohne beschriftete Verzweigung")
        if n['kind'] == 'subprocess' and n.get('subprocess_id') not in ids:
            err(f"{f['id']}/{n['id']}: Unterprozess unbekannt")
    if starts:
        reach, st = set(), [starts[0]['id']]
        while st:
            c = st.pop()
            if c in reach:
                continue
            reach.add(c)
            st += [e['to'] for e in out[c]]
        if reach != set(nodes):
            err(f"{f['id']}: unerreichbar {sorted(set(nodes) - reach)}")
    # Schleifen als Warnung
    color = {}
    def dfs(u):
        color[u] = 1
        for e in out[u]:
            if color.get(e['to']) == 1 or (e['to'] not in color and dfs(e['to'])):
                return True
        color[u] = 2
        return False
    if starts and dfs(starts[0]['id']):
        warnings.append(f"{f['id']}: loop present; termination and correctness require semantic review")
    for ext in ('mmd', 'dot', 'svg'):
        path = f"{R}/pap/{f['id']}.{ext}"
        if not os.path.exists(path):
            err(f'fehlt {path}')
    mmd = open(f"{R}/pap/{f['id']}.mmd", encoding='utf8').read()
    for n in nodes.values():
        lab = n['label']
        for ch in '()<>':  # Mermaid-Maskierung wie im Generator: Zeichen -> #<dezimal>;
            lab = lab.replace(ch, f'#{ord(ch)};')
        if lab not in mmd and n['label'] not in mmd:
            err(f"{f['id']}/{n['id']}: Label nicht im Mermaid-Diagramm")

# 7 Dokumente
check('required document headings and ID coverage')
DOCS = ['01-entwicklungsplan.md', '02-implementierungsplan.md', '03-vorgehensplan.md', '04-projektplan.md',
        '05-ablaufplan.md', '06-programmablaufplan.md']
alltext = ''
for d in DOCS:
    t = open(f'{R}/{d}', encoding='utf8').read()
    alltext += t
    if len(re.findall(r'^## ', t, re.M)) < 4:
        err(f'{d}: zu wenige Kapitel')
    if f"**Paket:** {plan['project']['package_version']}" not in t:
        err(f'{d}: Paketversion im Kopf weicht ab')
for i in ids:
    if not i.startswith('SRC') and not re.search(re.escape(i) + r'(?![0-9])', alltext):
        err(f'ID {i} in keinem Plan-Dokument')

# 8 Traceability
check('traceability.csv consistency')
rows = list(csv.DictReader(open(f'{R}/traceability.csv', encoding='utf8', newline='')))
if {r['requirement_id'] for r in rows} != {r['id'] for r in plan['requirements']}:
    err('traceability: REQ-Menge abweichend')
for row in rows:
    req = by[row['requirement_id']]
    exp_tasks = sorted(t['id'] for t in plan['tasks'] if req['id'] in t['requirement_ids'])
    exp_tests = sorted(t['id'] for t in plan['tests'] if req['id'] in t['requirement_ids'])
    if sorted(filter(None, row['task_ids'].split(';'))) != exp_tasks:
        err(f"traceability {req['id']}: task_ids abweichend")
    if sorted(filter(None, row['test_ids'].split(';'))) != exp_tests:
        err(f"traceability {req['id']}: test_ids abweichend")
    if row['acceptance'] != req['acceptance'] or row['status'] != req['status']:
        err(f"traceability {req['id']}: acceptance/status abweichend")
    exp_bl = sorted(b['id'] for b in plan['blockers'] if b['status'] == 'open' and req['id'] in b['requirement_ids'])
    if sorted(filter(None, row['open_blocker_ids'].split(';'))) != exp_bl:
        err(f"traceability {req['id']}: open_blocker_ids abweichend")

if any(d['status'] == 'open' for d in plan['decisions']):
    warnings.append('Open decisions exist; verify material decisions are recorded as blockers')

counts = {k: len(plan[k]) for k in ('requirements', 'tasks', 'tests', 'milestones', 'risks', 'blockers', 'flows', 'decisions', 'sources')}
result = {
    'schema_version': '1.0',
    'package_version': plan['project']['package_version'],
    'validated_at': '2026-11-28',
    'validator': 'nachweise/pruefung/validate_package.py (Nachbau; Original-Builder nicht im Paket)',
    'structural_validation': 'passed' if not errors else 'failed',
    'checks': checks,
    'counts': counts,
    'svg_rendered': [f['id'] for f in plan['flows'] if os.path.exists(f"{R}/pap/{f['id']}.svg")],
    'svg_note': 'SVG-Dateien aus Paket 1.0 unverändert übernommen; Knoten/Kanten seit 1.0 unverändert (nur Flow-Beschreibungen geändert).',
    'warnings': warnings,
    'errors': errors,
    'semantic_review': 'See qualitaetsbericht.md; this script does not verify correctness, implementation, or approval.',
}
print(json.dumps({k: result[k] for k in ('structural_validation', 'counts', 'warnings', 'errors')}, ensure_ascii=False, indent=1))

if '--write' in sys.argv:
    if errors:
        sys.exit('Fehler – nichts geschrieben')
    json.dump(result, open(f'{R}/validation.json', 'w', encoding='utf8'), ensure_ascii=False, indent=2)
    files = []
    for pat in ('*.md', '*.json', '*.csv', 'pap/*', 'quellen/*', 'nachweise/*.md', 'nachweise/pruefung/*.py'):
        for f in sorted(glob.glob(f'{R}/{pat}')):
            rel = os.path.relpath(f, R).replace(os.sep, '/')
            if rel == 'manifest.json' or os.path.isdir(f):
                continue
            b = open(f, 'rb').read()
            files.append({'path': rel, 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()})
    files.sort(key=lambda x: x['path'])
    json.dump({'schema_version': '1.0', 'project': plan['project']['name'], 'package_version': plan['project']['package_version'],
               'files': files}, open(f'{R}/manifest.json', 'w', encoding='utf8'), ensure_ascii=False, indent=2)
    print(f'validation.json und manifest.json ({len(files)} Dateien) geschrieben')
sys.exit(1 if errors else 0)
