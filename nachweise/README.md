# Nachweise – Statusbericht (TASK-001, TASK-006, TASK-002, TASK-003, TASK-004)

**Stand:** 28.11.2026 · **Paket:** 1.1 · **Konzept:** SRC-001 v1.0; Entscheidung SRC-002 (E-01)

**Paketänderungen:** Paket 1.1 arbeitet ausschließlich die Entscheidung **E-01 = Option B** als **DEC-031** ein. Synchronisiert wurden `plan.json`, die Pläne 01–06, README, AGENT_README, Qualitätsbericht, `traceability.csv`, `validation.json` und `manifest.json`; die IDs blieben erhalten. Sonst wurde keine bestätigte Anforderung geändert. Die Task-Status in `plan.json` bleiben `planned`/`blocked`, weil noch kein Gate abgenommen ist; den tatsächlichen Arbeitsstand zeigt diese Datei.

## Rückmeldung je Task (Format AGENT_README)

| Task | Tatsächlicher Status | Ergebnis | Dossier |
|---|---|---|---|
| TASK-001 | durchgeführt; Abnahme durch Architektur/QA ausstehend | Gepflegt: 33 (v33.0.11), 34 (v34.0.6), 35 (v35.0.3); reproduzierbares Docker-Labor mit Tags/Digests; API-Inventar je Tag; Lücken der Matrix benannt (E-06) | [TASK-001](TASK-001-versionsmatrix.md) |
| TASK-006 | Entscheidungsvorlage; **Freigabe ausstehend** | Referenz-App öffentlich nicht auffindbar (keine Übernahme); ID/Name/Lizenz/Kanal vorgeschlagen; UI-Briefing | [TASK-006](TASK-006-identitaet-lizenz-ui.md) |
| TASK-002 | Prototyp durchgeführt; Gate-Bewertung ausstehend | Database + LDAP auf 33/34/35: erfasste = erwartete UID-Menge (42/42); Fault-Fälle erkannt; LDAP-Erstregistrierung als Seiteneffekt (E-02) | [TASK-002](TASK-002-BLOCK-003-inventar.md) |
| TASK-003 | Prototyp durchgeführt; fachlich durch DEC-031 geklärt; Gate-Bewertung ausstehend | Leseweg C1 nebenwirkungsfrei und wertgleich; nie initialisierte Konten erhalten nach DEC-031 einen eigenen Status (10 ok / 32 nicht initialisiert / 0 unbekannt) | [TASK-003](TASK-003-BLOCK-001-quota.md) |
| TASK-004 | Prototyp durchgeführt; Gate-Bewertung ausstehend | 78/78 Race-/Lease-/Crash-/Eviction-Prüfungen auf 33/34/35, 2 Knoten, DB- und Redis-Locking; Noop-Locking wird verweigert; offen: Wiederanlauf nach Absturz bei DB-Locking (TTL + Core-Cron), Arbeitsschranke (E-03), E-04/E-05 | [TASK-004](TASK-004-BLOCK-002-koordination.md) |

## Blocker

| Blocker | Status | Begründung |
|---|---|---|
| BLOCK-001 | **offen** (fachlich geklärt, technisch belegt) | E-01 entschieden (DEC-031); Leseweg C1 auf 33/34/35 belegt; es fehlt nur die Gate-Abnahme MS-001 durch Architektur/QA |
| BLOCK-002 | **offen** (Nachweis überwiegend positiv) | Atomarität, Single-Flight, Fencing, Teilschreibvorgänge und Eviction auf 2 Knoten belegt; offen: E-03, E-04, E-05 und Gate-Abnahme |
| BLOCK-003 | **offen** (Nachweis positiv für Database/LDAP) | Gate-Abnahme, Festlegung der eingesetzten Backends und Entscheidung E-02 erforderlich |

## Formale Paketprüfung

`python3 nachweise/pruefung/validate_package.py --write`: Schema, IDs/Referenzen, Abdeckung, DAG/Meilensteine, Blocker, PAP, Dokument-IDs und Traceability sind bestanden. Die Warnungen sind dieselben wie in 1.0 (drei Flows mit Schleifen, offene Entscheidungen). Ergebnis: `../validation.json`.

## Nächste zulässige Aufgaben

- **Ohne weitere Entscheidung zulässig:** keine neuen Implementierungsaufgaben.
- **Nach Freigabe E-07 und Abnahme TASK-001:** TASK-007, danach TASK-008/TASK-009.
- **Nach Gate-Abnahme MS-001 (BLOCK-001 und BLOCK-003, letzteres zusätzlich E-02):** TASK-011/TASK-012 werden freigabefähig.
- **Weiterhin blockiert:** TASK-005, 011–019, 022–029.

Weitere Dokumente: [Entscheidungsbedarf](entscheidungsbedarf.md) · [Testprotokoll](testprotokoll.md) · Prototypen und Rohdaten: [`../prototypes/`](../prototypes/README.md)
