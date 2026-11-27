# TASK-004 – Instanzweite Koordination und AppData (BLOCK-002-Prototyp)

**Status:** Prototyp durchgeführt; Race-/Crash-Nachweis auf 33/34/35 mit zwei Knoten. **Überwiegend positiv**, BLOCK-002 bleibt formal **offen** wegen E-03 (Wiederanlauf/Arbeitsschranke), E-04/E-05 (Festlegungen) und ausstehender Gate-Abnahme.
**Bezug:** REQ-007, REQ-011–REQ-016 · DEC-008, DEC-010, DEC-012, DEC-013, DEC-020, DEC-025, DEC-029 · RISK-003, RISK-004, RISK-005 · TEST-004, TEST-006, TEST-007 (Prototypfälle) · FLOW-002, FLOW-006, FLOW-008, FLOW-009 · Vorgänger TASK-001

## 1. Prototyp

`prototypes/task-004/Coordinator.php` (Probe `coord_probe.php`, Lauf `run_task004.py`):

- **Sperre:** `ILockingProvider::acquireLock('ncm_proto/coordination', EXCLUSIVE)` mit begrenztem Warten (3 s, Jitter), Freigabe in `finally`; lange Arbeit außerhalb der Sperre. Kein `isLocked()`-Vorabtest.
- **Fail-closed:** `filelocking.enabled=false` ⇒ `BLOCKED` (öffentliche Konfigurationsprüfung; die zusätzliche Klassenprüfung auf `NoopLockingProvider` nur als Prototypbeleg).
- **Kontrollzustand** unabhängig vom evictierbaren Cache: Kandidat **AppData A/B** (zwei Slots, Revision + SHA-256, Schreiben immer in den nicht aktuellen Slot ⇒ Teilwrite zerstört nie den letzten gültigen Zustand) und Kandidat **IAppConfig** (lazy, `clearCache(true)` vor jedem Lesen wegen knotenlokalem Cache).
- **Zustandsmaschine:** `startOrJoin` (START/JOIN/BUSY_DRAIN/BLOCKED), Claims mit Zufallstoken und Lease, Ersatz eines Claims erst nach `deadline + grace` (Drain, DEC-029), Commit nur bei aktueller Generation + passendem Token + innerhalb Lease (Fencing).

## 2. Profile und Tests

Profile: **P1** DB-Locking, kein verteilter Cache (Fallback-Fall, T-07) · **P2** Redis (`memcache.distributed` + `memcache.locking`) · **P3** `filelocking.enabled=false`.

| Test | Inhalt |
|---|---|
| T1 | 16 Start-Requests (8 je Knoten) exakt gleichzeitig (Barriere) ⇒ genau 1 START, alle übrigen JOIN derselben Generation |
| T2 | 16 parallele Claims auf dieselbe Arbeit ⇒ genau 1 CLAIMED |
| T3 | 8 Prozesse auf 2 Knoten beanspruchen und committen 9 freie Stapel ⇒ jeder Stapel genau einmal |
| T4 | Lease 4 s, Grace 3 s: alter Claim arbeitet 10 s; Übernahme vor Grace-Ende abgelehnt, nach Grace erlaubt; verspäteter Commit des alten Claims abgelehnt |
| T4b | Aufgegebener Lauf mit offenem Claim: Start vor Drain-Ende ⇒ BUSY_DRAIN, danach ⇒ START (neue Generation, kein Fortsetzen) |
| T5 | Prozess hält Sperre und wird per SIGKILL beendet ⇒ Sperrdauer messen (TTL im Labor 15 s) |
| T6 | Absturz mitten im Schreiben des AppData-Kontrollzustands (halbe Datei) ⇒ Wiederherstellung aus anderem Slot |
| T7 | Redis `FLUSHALL` während aktiver Generation ⇒ Kontrollzustand bleibt, Payload-Verlust erkennbar |
| P3 | Schutzprüfung verweigert Start; zum Beleg zusätzlich Start-Race **ohne** Schutzprüfung |

## 3. Ergebnisse (tatsächlich ausgeführt, 28.11.2026, Lauf 2 – maßgeblich)

**Gesamt: 78/78 Prüfungen bestanden (26 je Version), 0 Fehlschläge.** Rohdaten `prototypes/task-004/results/nc{33,34,35}.json`, Konsolenausgabe `run-output.txt`.

| Test | P1 AppData | P1 AppConfig | P2 AppData | P2 AppConfig | 33 / 34 / 35 |
|---|---|---|---|---|---|
| T1 Start-Race (16 Req., 2 Knoten) | 1 START + 15 JOIN, 1 Generation | dto. | dto. | dto. | bestanden / bestanden / bestanden |
| T2 Claim-Race gleiche Arbeit | 1 CLAIMED + 15 NO_FREE_WORK | dto. | dto. | dto. | bestanden ×3 |
| T3 9 Stapel, 8 Prozesse | 9 Claims, 9 verschieden, alle COMMITTED, je Stapel genau 1 Claim | dto. | dto. | dto. | bestanden ×3 |
| T4 Fencing | Übernahme vor Grace: NO_FREE_WORK; nach Grace: CLAIMED+COMMITTED; alter Commit: REJECTED_FOREIGN_OR_DONE | dto. | dto. | dto. | bestanden ×3 |
| T4b Neustart nach Aufgabe | Serverzeit ≤ Drain-Ende ⇒ BUSY_DRAIN; danach START | dto. | dto. | dto. | bestanden ×3 |

| Test | P1 (DB-Locking) | P2 (Redis-Locking) |
|---|---|---|
| T5 Absturz mit Sperre (TTL 15 s) | 19–21 Versuche blockiert; Sperre **nach TTL nicht frei**; frei erst nach Core-Job `CleanupFileLocks` (33/34/35) | blockiert, frei nach 15,3–15,8 s (≈ TTL) (33/34/35) |
| T6 Teilwrite AppData | Rev. 1 bleibt gültig, W1 `pending`, Neu-Claim ⇒ Rev. 2 (33/34/35) | – |
| T7 Redis FLUSHALL | – | Payload weg (erkannt), Generation erhalten, Start ⇒ JOIN – AppData und AppConfig (33/34/35) |

| P3 (`filelocking.enabled=false`) | 33 | 34 | 35 |
|---|---|---|---|
| Schutzprüfung / Start mit Schutz | unsafe / BLOCKED | unsafe / BLOCKED | unsafe / BLOCKED |
| Start-Race **ohne** Schutz (nur Beleg) | 1 START (zufällig serialisiert) | **7 START** | 1 START (erster Lauf: **15 START**) |

Lauf 1 (27.11.2026) enthielt einen Fehlschlag in NC 35/P1/AppConfig/T4b (Prüfzeitpunkt zu knapp, ohne Zeitstempel nicht analysierbar); nach Korrektur des Testaufbaus (Zeitpunkte relativ zur Server-Deadline, Zeitstempel-Protokoll) wurde die **gesamte** Suite wiederholt (Lauf 2) – siehe Testprotokoll.

## 4. Befunde

1. **Single-Flight, Claim-Eindeutigkeit, Fencing und Drain** funktionieren knotenübergreifend mit DB-Locking (ohne verteilten Cache) und mit Redis-Locking, für beide Kontrollzustands-Speicher.
2. **Noop-Locking ist real gefährlich:** Ohne Schutzprüfung entstanden bei gleichzeitigen Starts mehrere Generationen (NC 35 Lauf 1: 15 START; NC 34 Lauf 2: 7 START; in anderen Läufen zufällig serialisiert – fehlende Kollision ist kein Sicherheitsbeleg). Die Konfigurationsprüfung muss zwingend vor jedem Start laufen.
3. **Absturz in der Sperre (E-03):** Redis-Locking gibt die Sperre nach TTL frei. **DB-Locking gibt abgelaufene Sperren nicht selbst frei** (`acquireLock` verlangt `lock = 0`); erst der Core-Job `CleanupFileLocks` (5-min-Intervall, Nextcloud-Cron) löscht sie. Bis dahin bleibt der Refresh korrekt gesperrt (fail-closed), aber Default-TTL ≥ 3600 s.
4. **Fencing schützt nur Schreibwirkungen.** Ein über `Lease + Grace` hinaus hängender Request kann nach Übernahme parallel *lesen* (doppelte Last); er kann nichts mehr publizieren (T4 belegt). Eine harte Zeitschranke liefert PHP selbst nicht zuverlässig (E-03).
5. **Teilwrite (T6):** A/B-Slots mit Prüfsumme stellen den letzten gültigen Zustand wieder her; der abgebrochene Übergang gilt als nicht erfolgt.
6. **Eviction (T7):** Kontrollzustand in AppData bzw. IAppConfig überlebt `FLUSHALL`; im Cache abgelegte Payload ist weg und wird als fehlend erkannt ⇒ keine falsche Frische, Neuaufbau nötig.
7. **Cache-Eignung (E-05):** `isAvailable()` ist auch ohne verteilten Cache `true` (APCu) – keine taugliche Eignungsprüfung.

## 5. Protokollvorschlag für atomare Publikation und Recovery (nicht freigegeben)

1. Jeder zustandsändernde Request: Sicherheitsprüfung → Sperre (≤ 3 s warten, sonst `busy`) → Kontrollzustand frisch lesen (AppData A/B bzw. AppConfig nach `clearCache`) → prüfen/ändern → in neuen Slot schreiben → Sperre in `finally` freigeben.
2. Payload-Blöcke werden **vor** dem Commit unveränderlich (Name mit Generation + Hash) geschrieben; der Commit referenziert sie nur. Fehlt ein referenzierter Block beim Lesen ⇒ nicht frisch, Neuaufbau.
3. Backend-Wahl je Generation im Kontrollzustand festgehalten; kein Wechsel während einer Generation.
4. Neue Generation nur, wenn keine Arbeit der alten innerhalb `deadline + grace` liegt; sonst `BUSY_DRAIN`. Abgebrochene Generationen werden nicht fortgesetzt.
5. Worker prüft seine Deadline vor jeder Einheit (z. B. je UID) und bricht ab, statt die Lease zu überziehen.
6. Konkrete Werte (Lease, Grace, Sperrwartezeit, TTL-Vorgaben) erst in TASK-005 aus Messungen; dort auch E-03.

## 6. Abnahmekriterium und Grenzen

„Genau eine aktive Generation, keine doppelten Claims, kein alter Commit; ohne gemeinsame sichere Sperre verweigert App den Start“ → **im Prototyp erfüllt** (alle Versionen, beide Locking-Arten, beide Speicher). Offen für die Gate-Freigabe: E-03 bis E-05.

Nicht geprüft: echte getrennte Hosts mit Uhrabweichung (Knoten teilen die Host-Uhr), Shared-Storage über NFS für AppData, PostgreSQL/Oracle, Memcached/Redis-Cluster, Last mit vielen gleichzeitigen Admins, Session-Lock im Web-Request (TEST-020), Datenbank-Failover.
