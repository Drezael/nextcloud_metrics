# Prototypen und Testharness (TASK-001 bis TASK-004, TASK-006)

**Wegwerfcode** für Machbarkeitsnachweise – kein Produktcode, nicht unreviewt in die App übernehmen (03-vorgehensplan). Ergebnisse und Bewertung: [`../nachweise/`](../nachweise/README.md).

| Verzeichnis | Inhalt |
|---|---|
| `lab/` | Isoliertes Docker-Labor (Nextcloud 33.0.11/34.0.6/35.0.3 je Knoten a+b, MariaDB 11.4, Redis 7.4, OpenLDAP), Fixtures |
| `lib/` | Probe-Bootstrap (`boot.php`), Ausführung im Container (`probe.sh`), Nebenwirkungs-Snapshots (`snapshot.py`) |
| `task-001/` | Quellen-Checkout, API-Inventar, Laufzeitprofile, Systemanforderungen |
| `task-002/` | Inventar-Prototyp (Cursor-Walker, Fault-Backends), Lauf + Ergebnisse |
| `task-003/` | Quota-Leseweg C1, Negativnachweis, Lauf + Ergebnisse |
| `task-004/` | Koordinator (Sperre, Kontrollzustand AppData A/B bzw. IAppConfig, Claims, Fencing), Race-/Crash-Suite + Ergebnisse |
| `task-006/` | Lesende Referenz- und App-ID-Prüfung |

## Reproduktion (WSL2 / Linux mit Docker)

```bash
bash prototypes/lab/setup.sh            # Labor starten, Instanzen installieren (.env wird generiert)
bash prototypes/lab/fixtures.sh         # synthetische Konten + LDAP
python3 prototypes/task-002/run_task002.py
python3 prototypes/task-003/run_task003.py
python3 prototypes/task-004/run_task004.py 33 34 35
docker compose -p ncmlab -f prototypes/lab/compose.yml --profile nodeb down -v   # Abbau
```

Hinweise: Der Harness liest zur **Prüfung** von Nebenwirkungen Core-Tabellen direkt und injiziert Fehler über die Labor-DB – das ist ausschließlich Testtechnik, kein zulässiger App-Erfassungsweg (A-16). Keine Ports werden nach außen veröffentlicht; nur synthetische Testdaten.
