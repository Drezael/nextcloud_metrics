#!/bin/bash
# TASK-006: Lesende Pruefung der Referenz-App (ownCloud Metrics) und App-ID-Kollisionen im Nextcloud App Store.
# Es wird kein Code/Asset uebernommen; nur Metadaten werden ausgewertet.
set -uo pipefail
OUT=${1:-/tmp/ncm-task006}; mkdir -p "$OUT"; cd "$OUT"
UA="generic-client"
echo "## ownCloud metrics: Repository-Metadaten"
curl -s -A "$UA" https://api.github.com/repos/owncloud/metrics | python3 -c "
import json,sys; r=json.load(sys.stdin)
for k in ['full_name','description','archived','default_branch','pushed_at','license']:
    print(k, '=', r.get(k) if k!='license' else (r.get('license') or {}).get('spdx_id'))"
echo "## Lizenzdatei / info.xml (Ausschnitt)"
for f in LICENSE COPYING appinfo/info.xml; do
  code=$(curl -s -A "$UA" -o "ref_$(basename $f)" -w "%{http_code}" "https://raw.githubusercontent.com/owncloud/metrics/master/$f")
  echo "$f http=$code"
done
[ -f ref_info.xml ] && grep -E "<id>|<name>|<licence>|<license>|<author|<category>|<dependencies>|<owncloud" ref_info.xml | head -20
[ -f ref_LICENSE ] && head -3 ref_LICENSE
echo "## Asset-Liste der Referenz (nur Dateinamen)"
curl -s -A "$UA" "https://api.github.com/repos/owncloud/metrics/git/trees/master?recursive=1" | python3 -c "
import json,sys; t=json.load(sys.stdin).get('tree',[])
for e in t:
    p=e['path']
    if p.split('.')[-1].lower() in ('svg','png','jpg','ico','woff','woff2','ttf'): print(' ',p)
print('files total:',len(t))"
echo "## App-Store-Kollisionen (Nextcloud)"
curl -s -A "$UA" https://apps.nextcloud.com/api/v1/apps.json -o apps.json
python3 - <<'EOF'
import json
apps=json.load(open('apps.json'))
ids={a['id'] for a in apps}
cands=['metrics','nextcloud_metrics','ncmetrics','storage_metrics','storagemetrics','admin_metrics','instance_metrics','quota_metrics','quotametrics','serverinfo']
for c in cands: print(f"  {c}: {'BELEGT' if c in ids else 'frei'}")
names=[(a['id'], (a.get('translations',{}).get('en',{}) or {}).get('name','')) for a in apps]
hits=[n for n in names if 'metric' in n[0].lower() or 'metric' in n[1].lower()]
print('  Apps mit "metric" in ID/Name:', hits)
EOF
