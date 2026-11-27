#!/bin/bash
# TASK-001: Offizielle Systemanforderungen (PHP/DB/Webserver) je gepflegter Hauptversion abrufen.
for v in 33 34 35; do
  url="https://docs.nextcloud.com/server/$v/admin_manual/installation/system_requirements.html"
  echo "=== Nextcloud $v system requirements ($url, abgerufen $(date -u +%Y-%m-%dT%H:%MZ))"
  curl -sL -A generic-client "$url" | python3 -c "
import re,html,sys
t=sys.stdin.read()
t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
t=re.sub(r'</tr>','\n',t); t=re.sub(r'</t[dh]>',' | ',t); t=re.sub(r'<li>','\n- ',t)
t=re.sub(r'<[^>]+>','',t); t=html.unescape(t); t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
for kw in ('MySQL','PHP Runtime','PostgreSQL','SQLite','Oracle','Redis','Webserver','Apache','nginx'):
    for m in re.finditer(kw,t):
        line=t[max(0,t.rfind('\n',0,m.start())):t.find('\n',m.end())].strip()
        print('  ',line[:300]); break
"
done
