# Entscheidungsbedarf aus TASK-001 bis TASK-006

Außer E-01 und E-07 sind alle Punkte **Vorschläge bzw. offene Fragen**. Bestätigte Anforderungen (A-01–A-19, Q00–Q17) wurden nur im Umfang von E-01 präzisiert. Nach einer Entscheidung: IDs erhalten, Plan und abgeleitete Dateien synchronisieren, neue Paketversion, formale Prüfungen wiederholen (AGENT_README).

| ID | Thema | Blocker | Entscheider | Stand |
|---|---|---|---|---|
| E-01 | Verbrauch nie initialisierter Konten unter Q17 | BLOCK-001 | Produktverantwortung | **entschieden 28.11.2026: Option B → DEC-031, Paket 1.1** |
| E-02 | LDAP-Erstregistrierung beim Auflisten vs. A-19 | BLOCK-003 | Produktverantwortung | offen |
| E-03 | Wiederanlaufzeit nach Absturz in der Sperre; Schranke für hängende Arbeit | BLOCK-002 | Architektur + Betrieb | offen |
| E-04 | Speicherort des Kontrollzustands (AppData A/B vs. IAppConfig) | BLOCK-002 | Architektur | offen |
| E-05 | Eignungsregel für den „verteilten“ Cache | BLOCK-002 | Architektur | offen |
| E-06 | Umfang der Freigabematrix (O-04) | – | Produktverantwortung + Betrieb | offen |
| E-07 | App-ID, Name, Lizenz, Sprachen, Release-Kanal (O-05) | – | Produktverantwortung | **entschieden 28.11.2026 → DEC-032, Paket 1.2** |

## E-01 – Nie initialisierte Konten (BLOCK-001)

**Befund (TASK-003):** Konten ohne bisherige Anmeldung haben in Nextcloud keinen Home-Storage; es gibt keinen Verbrauchswert, der sich zulässig lesen ließe. Der einzige Core-Weg (`getUserFolder()`) legt Ordner/Mount/Storage an (verstößt gegen A-19) und meldet 0. Unter unverändertem Q17 wird der Cache in jeder Instanz mit mindestens einem solchen Konto **nie frisch** (Labor: 32 von 42 Konten, darunter 25 von 26 LDAP-Konten).

| Option | Inhalt | Auswirkung |
|---|---|---|
| A – unverändert strikt | Status `HOME_NOT_INITIALIZED` = Fehler; kein Erfolg | Kein Plan-Change; R-09 tritt praktisch dauerhaft ein; App liefert nie „Aktuell“ in typischen LDAP-Instanzen |
| **B – eigener belegter Zustand (gewählt)** | „Nicht initialisiert – kein Speicher angelegt“ als **eigener, nachgewiesener** Endstatus (Nachweis: kein Home-Mount im Mount-Cache); Verbrauch nicht als Zahl, sondern als Status; zählt als vollständig erfasst | Präzisierung von A-04/A-12/Q17 nötig; betrifft REQ-004/012/019, DEC-017/023, TEST-005/009/010, FLOW-005/007, TASK-012/018/021 |
| C – als 0 B anzeigen, gekennzeichnet | Zahl 0 mit Hinweis | Kollidiert mit „kein erfundener Nullwert“ (Konzept 7.3); nicht empfohlen |
| D – solche Konten aus der Quota-Tabelle ausnehmen | | Verletzt A-03/A-04 („alle Benutzer“); nicht empfohlen |

**Entscheidung (28.11.2026, Produktverantwortung im Auftragsdialog, SRC-002): Option B.** Eingearbeitet als **DEC-031** (confirmed) in Paket 1.1: Konten ohne Home-Mount erhalten den Status „Nicht initialisiert – kein Speicher angelegt“, ohne Verbrauchs-/Rest-/Prozentwert (auch nicht 0), mit angezeigter Quota-Art und Gesamtquota; der Status gilt für Q17/A-12 als erfasst. Unbekannte, ungescannte, fehlerhafte oder wegen Backend-Ausfall nicht lesbare Werte verhindern weiterhin den Erfolg; keine Initialisierung zur Wertermittlung. Synchronisiert: REQ-004/012 (Abnahme präzisiert), DEC-023 (proposed), BLOCK-001-Beschreibung, RISK-009 (medium), TASK-003/012/018/021, TEST-009/010, FLOW-005/007-Beschreibung, `traceability.csv`. REQ-019 und TEST-005 blieben unverändert, weil sie durch B nicht berührt werden. **BLOCK-001 bleibt bis zur Gate-Abnahme MS-001 offen.**

## E-02 – LDAP-Erstregistrierung (BLOCK-003, A-19)

**Befund (TASK-002):** Die erste Auflistung bisher unbekannter LDAP-Konten über öffentliche APIs schreibt Nextcloud-intern Mapping (`ldap_user_mapping`), Account-Datensatz und Preferences (Anzeigename, E-Mail, Avatar-Flag, Circles-ID). Keine Ordner, Mounts, Storages, Dateien. Dasselbe tut jede Nextcloud-Benutzerliste/Existenzprüfung (auch Admin-UI, `occ`). Folgeläufe ändern nichts mehr.

Optionen: **(a)** als Core-interne Kontoregistrierung des Benutzer-Backends akzeptieren und A-19 dahin präzisieren, dass die App keine Konten-/Ordner*initialisierung* (Home, Dateien, Login-Hooks) auslöst; **(b)** nicht akzeptieren ⇒ LDAP-Konten, die Nextcloud noch nicht kennt, können nicht vollständig erfasst werden ⇒ A-03/Q16 für LDAP nicht erfüllbar.

## E-03 – Wiederanlauf und Arbeitsschranke (BLOCK-002)

**Befunde (TASK-004):**
1. Absturz (SIGKILL) *innerhalb* der kurzen Sperre: fail-closed korrekt. Mit **Redis-Locking** wird die Sperre nach TTL frei (gemessen ≈ TTL). Mit **DB-Locking** bleibt sie auch nach TTL bestehen, bis der Nextcloud-Core-Job `OCA\Files\BackgroundJob\CleanupFileLocks` (Intervall 5 min, Nextcloud-Cron) läuft. Default-TTL = max(3600 s, `max_execution_time`) ⇒ Refresh im Worst Case > 1 h blockiert.
2. Fencing verhindert verspätete **Schreibwirkungen** (belegt). Exklusivität der **Arbeit** gilt nur bis `Lease + Grace`; ein Request, der länger hängt (z. B. langsames LDAP), kann danach doppelt arbeiten (nur Leselast, keine Schreibwirkung). PHP `max_execution_time` misst unter Linux keine Wartezeit auf I/O und ist daher keine harte Schranke.

Optionen: Betriebsvorgabe (`filelocking.ttl` kleiner, oder `memcache.locking` = Redis für Mehrknoten-Profile), Runbook-Schritt, Grace aus harter Webserver-/FPM-Request-Begrenzung (`request_terminate_timeout`) ableiten, oder bei fehlender harter Schranke kein Ersatz-Claim (Lauf blockiert bis manueller Freigabe). Entscheidung DEC-029 ist erforderlich.

## E-04 – Kontrollzustand

Beide Kandidaten bestanden alle Race-/Lease-/Eviction-Tests auf zwei Knoten (TASK-004): **AppData mit A/B-Slots + SHA-256** (zusätzlich crash-sicher gegen Teilwrites belegt, T6) und **IAppConfig** (DB; erfordert `clearCache(true)` vor jedem Lesen, da knotenlokal gecacht). Konzept nennt nur AppData (Q13); IAppConfig wäre eine neue technische Festlegung (keine eigene Tabelle, aber Core-Tabelle über API). Vorschlag: AppData A/B, unabhängig davon, ob Payload im verteilten Cache liegt.

## E-05 – Eignung des verteilten Caches

**Befund (TASK-001/004):** Ohne `memcache.distributed` liefert `createDistributed()` knotenlokales APCu und `isAvailable()` ist trotzdem `true`. Vorschlag: Primär-Cache nur, wenn `memcache.distributed` konfiguriert ist und kein rein lokales Backend (APCu/Array) bezeichnet; sonst AppData-Fallback. Betrifft DEC-020, TASK-013/014, TEST-007.

## E-06 – Freigabematrix (O-04)

Geprüft: Apache mod_php + MariaDB 11.4 (+ Redis 7.4, OpenLDAP) auf 33.0.11/34.0.6/35.0.3. Zu entscheiden, welche der ungeprüften Kombinationen (PHP 8.2/8.3, PostgreSQL, Oracle, nginx/FPM, Memcached, Redis Cluster, Object Storage, NFS/SMB, AD/SAML/OIDC) Freigabebedingung sind. Zusätzlich: 36.0.0 erscheint voraussichtlich am 17.02.2027, 33 endet 02/2027.

## E-07 – Identität/Lizenz (O-05)

Vorschläge in [TASK-006](TASK-006-identitaet-lizenz-ui.md): ID `instance_metrics`, Anzeigename „Metrics“, AGPL-3.0-or-later, Englisch + Deutsch, Pilot zunächst ohne App Store. Name „Nextcloud Metrics“ markenrechtlich prüfen. Referenz-App nicht öffentlich auffindbar.

**Entscheidung (28.11.2026, Produktverantwortung im Auftragsdialog, SRC-003):** App-ID **`metrics`** mit Anzeigename **„Metrics“** (abweichend vom Vorschlag `instance_metrics`; das höhere künftige Kollisionsrisiko der kurzen ID ist damit bewusst akzeptiert), Lizenz **AGPL-3.0-or-later**, Sprachen **Englisch (Quelltexte) + Deutsch**, Release-Kanal **GitHub Releases**. Eingearbeitet als **DEC-032** (confirmed) in Paket 1.2; DEC-027 bleibt für UI-Details und Referenzvergleich offen. Kein Upload und keine Veröffentlichung ohne Release-Gate MS-008.

**Abnahme TASK-001 (28.11.2026, SRC-003):** Versionsmatrix 33.0.11/34.0.6/35.0.3 (Apache mod_php + MariaDB 11.4 + Redis 7.4) als Grundlage der Implementierung abgenommen. Die Erweiterung zur Freigabematrix bleibt als E-06 offen.
