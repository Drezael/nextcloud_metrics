# 06 – Programmablaufplan (PAP)

**Projekt:** Nextcloud Metrics · **Ziel:** App 1.0

**Konzeptquelle:** SRC-001, Konzept 1.0 vom 27.11.2026; SRC-002 Entscheidung E-01, SRC-003 Entscheidung E-07 und Abnahme TASK-001 vom 28.11.2026 · **Paket:** 1.2 · **Datum:** 28.11.2026

**Status:** vorläufig (`provisional`), prüfbereite Soll-Planung; kein Implementierungs- oder Freigabenachweis.

## Geltungsbereich und Notation

PAP beschreibt die Soll-Logik der Nextcloud-App, nicht den Entwicklungszeitplan. Die Diagramme werden ausschließlich aus den Knoten/Kanten in `plan.json` generiert (Mermaid, DOT, SVG). Keine Ausführungsnachweise. Rollen: globaler Administrator als UI-Trigger, Nextcloud-Webprozess mit Admin-/CSRF-Gate, RefreshCoordinator, Metrikmodule, CacheManager und geprüfte Nextcloud-Adapter. Inputs: UI-Ereignis, serverseitige Zeit, Cache-/ControlState, Storage-/Backenddaten. Outputs: Dashboard und Status, Cache-Blöcke, terminale Zustände.

Legende: Oval Start/Ende; Rechteck Aktion; Raute Entscheidung mit exklusiven Ja/Nein-Pfaden; Parallelogramm Ein-/Ausgabe; Doppel-/3D-Rechteck Unterprozess. Pfeile zeigen Kontrollfluss, nicht alle Datenflüsse. Parallelität wird als UI-Aktion mit unabhängigen Requests und terminalem Join im Abschluss modelliert, nicht als mehrere unbeschriftete ausgehende Kanten. Lock-/Fehlerdetails in Detailflows.

## Gesamtablauf

[FLOW-001 – Gesamtablauf](pap/FLOW-001.svg). Öffnen → Adminprüfung → Cache lesen (FLOW-009) → vorhandene Werte sofort anzeigen → frischer Cache ohne Trigger endet ohne Abfrage. Manueller Klick, ungültiger Cache oder aktiver Lauf führt zu Start/Join (FLOW-002). Autorisierte UI stößt freie Storage-, Count-/Inventar- und Quota-Claims unabhängig an; Quota-Stapel folgen gültigem Inventar, nicht dem Storage-Ergebnis. FLOW-003/004/005 lesen, FLOW-006 publiziert Ergebnisse, FLOW-007 prüft terminalen Join und strikte Vollständigkeit. FLOW-008 behandelt abgebrochene/abgelaufene Generationen. Status-Polling nur während aktiver UI; kein neuer periodischer Erfassungslauf. Bei terminalem Ergebnis Button frei; bei unsicherer Koordination Start verweigert.

## Detailabläufe und Unterprozesse

### FLOW-001 – Dashboard: Öffnen, Aktualisieren und Ergebnisanzeige

UI-Hauptablauf. Verzweigung für initiales Öffnen, manuellen Start und aktiven Lauf. FLOW-002 koordiniert Start; Module werden unabhängig über HTTP gestartet; Storage (003), Inventar/Count (004), Quota-Stapel (005), Commit (006) und Abschluss (007) bilden die serverseitigen Detailflüsse. Kein persistenter Client-Hintergrundprozess. Bei JOIN werden nur noch freie Claims gestartet; bei NOOP Cache neu lesen und nicht als Fehler melden.

**Voraussetzungen:** Angemeldeter Nextcloud-Client; keine Vorabannahme über Adminstatus.. **Eingaben:** Öffnen oder manueller Klick, Cache-/Statusantworten. **Ausgaben:** Dashboard mit aktuellen, alten oder fehlenden Werten, Terminaler UI-Status oder Zugriff verweigert.

**Schleifen / Abbruch:** Status-Schleife nur bei aktiver Generation und offener autorisierter UI. Pollintervalle/Timeouts begrenzt; terminaler Zustand, Navigation oder Sessionverlust beendet Schleife. Keine periodische Neuerfassung.

**Schrittfolge (Knoten und Verzweigungen):**

| Knoten | Art | Aktion / Entscheidung | Nachfolger |
|---|---|---|---|
| N-001 | start | App öffnen / manueller Klick | → N-002 |
| N-002 | decision | Globaler Admin? | Nein → N-003; Ja → N-004 |
| N-003 | end | Zugriff verweigert | Endzustand |
| N-004 | subprocess | Cache lesen und prüfen → Unterprozess FLOW-009 | → N-005 |
| N-005 | input_output | Vorhandene Werte anzeigen | → N-006 |
| N-006 | decision | Aktiver Lauf / manuell / ungültig? | Nein → N-007; Ja → N-008 |
| N-007 | end | Cache anzeigen; kein Refresh | Endzustand |
| N-008 | subprocess | Start oder Join → Unterprozess FLOW-002 | → N-009 |
| N-009 | decision | Aktive Generation erhalten? | Nein → N-010; Ja → N-011 |
| N-010 | end | NOOP: Cache; sonst Fehler anzeigen | Endzustand |
| N-011 | action | Button sperren; freie Modulclaims parallel anstoßen | → N-012 |
| N-012 | action | Freie Claims / Status / Cache lesen | → N-013 |
| N-013 | input_output | Fertige Ergebnisse und Fortschritt anzeigen | → N-014 |
| N-014 | decision | Terminal oder Client beendet? | Nein → N-015; Ja → N-016 |
| N-015 | action | Begrenzt nächsten UI-Schritt planen | → N-012 |
| N-016 | end | Endstatus / UI geschlossen | Endzustand |

**Trace:** REQ-001, REQ-006, REQ-007, REQ-008, REQ-009, REQ-010, REQ-011, REQ-012, REQ-013, REQ-014, REQ-018, REQ-023; Tasks TASK-008, TASK-014, TASK-015, TASK-019, TASK-020, TASK-021, TASK-022; Tests TEST-001, TEST-002, TEST-003, TEST-004, TEST-005, TEST-006, TEST-011, TEST-012, TEST-016, TEST-020. Diagramm: [SVG](pap/FLOW-001.svg), [Mermaid](pap/FLOW-001.mmd), [DOT](pap/FLOW-001.dot).

### FLOW-002 – Refresh-Start und Single-Flight

Der Start ist autorisiert und serverseitig atomar. Wiederaufnahme eines abgelaufenen Laufs nur nach FLOW-008; Wahl des Datenbackends nach FLOW-009. Automatische Anfrage prüft Frische erneut unter Koordination. Join liefert vorhandene Generation und keine zusätzliche Arbeit.

**Voraussetzungen:** Globaler Admin und gültiger CSRF-POST; Backend-Kandidat ermittelt.. **Eingaben:** manual oder auto, Aktivitäts- und Manifeststatus. **Ausgaben:** Generation-ID (neu oder Join), No-op / busy / blockiert.

**Schleifen / Abbruch:** Keine unbeschränkte Lock-Warteschleife. Timeout meldet busy/blocked; UI darf begrenzt Status lesen.

**Schrittfolge (Knoten und Verzweigungen):**

| Knoten | Art | Aktion / Entscheidung | Nachfolger |
|---|---|---|---|
| N-001 | start | Refresh-Anforderung | → N-002 |
| N-002 | decision | Admin, CSRF, gültige Eingabe? | Nein → N-003; Ja → N-004 |
| N-003 | end | 403 / ungültig | Endzustand |
| N-004 | decision | Gemeinsame Koordination sicher? | Nein → N-005; Ja → N-006 |
| N-005 | end | Refresh blockiert | Endzustand |
| N-006 | action | Kurze exklusive Sperre; Zustand erneut lesen | → N-007 |
| N-007 | decision | Aktiver, nicht abgelaufener Lauf? | Ja → N-008; Nein → N-010 |
| N-008 | action | Bestehende Generation zurückgeben; Lock lösen | → N-009 |
| N-009 | end | JOIN | Endzustand |
| N-010 | decision | Alter Lauf / Arbeit nicht sicher beendet? | Ja → N-011; Nein → N-013 |
| N-011 | action | Lock lösen; Recovery erforderlich | → N-012 |
| N-012 | end | BUSY / blockiert (FLOW-008) | Endzustand |
| N-013 | decision | Auto und Cache frisch? | Ja → N-014; Nein → N-016 |
| N-014 | action | Lock lösen; keine Arbeit | → N-015 |
| N-015 | end | NOOP | Endzustand |
| N-016 | action | Neue Generation, Modulzustände, Lease und Backend festlegen; Lock lösen | → N-017 |
| N-017 | end | START | Endzustand |

**Trace:** REQ-007, REQ-008, REQ-009, REQ-013, REQ-014, REQ-015; Tasks TASK-004, TASK-014, TASK-015, TASK-017, TASK-019; Tests TEST-002, TEST-003, TEST-004, TEST-006, TEST-007. Diagramm: [SVG](pap/FLOW-002.svg), [Mermaid](pap/FLOW-002.mmd), [DOT](pap/FLOW-002.dot).

### FLOW-003 – Physische Dateisystemmetriken

Erfasst zusammengehörige Storage-Werte außerhalb der globalen Sperre nach atomarem Modulclaim. Die zwei PHP-Standardfunktionen sind die einzige ausdrücklich zugelassene Ausnahme für die Datenerfassung. Veröffentlichung erfolgt nach FLOW-006.

**Voraussetzungen:** Autorisierter Request, aktuelle Generation, reservierter Storage-Claim.. **Eingaben:** Serverseitiger Datenpfad und Storage-Typ. **Ausgaben:** StorageResult: total/free/used und Prozent oder Fehler.

**Schleifen / Abbruch:** Keine Schleife und kein rekursiver Scan.

**Schrittfolge (Knoten und Verzweigungen):**

| Knoten | Art | Aktion / Entscheidung | Nachfolger |
|---|---|---|---|
| N-001 | start | Storage-Claim erhalten | → N-002 |
| N-002 | action | Nextcloud-Konfiguration lesen | → N-003 |
| N-003 | decision | Unterstütztes Dateisystem? | Nein → N-004; Ja → N-005 |
| N-004 | action | Unsupported / Fehlerresultat | → N-009 |
| N-005 | action | Kapazität und freien Speicher abfragen | → N-006 |
| N-006 | decision | Numerisch, plausibel, kein Fehler? | Nein → N-007; Ja → N-008 |
| N-007 | action | Messfehler setzen; kein Ersatzpfad | → N-009 |
| N-008 | action | used = total - free; Prozent falls total > 0 | → N-009 |
| N-009 | subprocess | Validiertes Resultat veröffentlichen → Unterprozess FLOW-006 | → N-010 |
| N-010 | end | Modulstatus | Endzustand |

**Trace:** REQ-002, REQ-010, REQ-011, REQ-016, REQ-017; Tasks TASK-010, TASK-015, TASK-019; Tests TEST-001, TEST-005, TEST-008, TEST-015. Diagramm: [SVG](pap/FLOW-003.svg), [Mermaid](pap/FLOW-003.mmd), [DOT](pap/FLOW-003.dot).

### FLOW-004 – Benutzerinventar und Count

Paginierter, geprüfter Nextcloud-Adapter (BLOCK-003). Count darf unabhängig erscheinen, ist aber nur bei nachgewiesener Abdeckung vollständig. Inventar wird serverseitig generationbezogen bereitgestellt. Änderungen während der Erfassung werden beim Abschluss abgeglichen; kein transaktionaler Snapshot versprochen. Die Schleife beschreibt einen begrenzten Teilaufruf; bei Requestbudget-Ende und gültigem Gesamtbudget wird ein running-Zwischenstand publiziert.

**Voraussetzungen:** Nachweis TASK-002 bestanden; autorisierter Claim; begrenzte Seitengröße.. **Eingaben:** Backend-Liste, Cursor, UID-Menge. **Ausgaben:** Vollständiges oder partielles Inventar, Count und Abdeckungsstatus.

**Schleifen / Abbruch:** Seiten bis Endmarker aller Backends, Fehler, Gesamtbudget oder fehlendem Cursorfortschritt. Bei Ende des einzelnen Requestbudgets und weiter gültigem Durchlauf: Cursor und Blöcke als running speichern; nächste autorisierte UI-Anfrage setzt Seitenlauf fort. Keine Hintergrundjobs; bei abgebrochener Generation Neustart statt Fortsetzung.

**Schrittfolge (Knoten und Verzweigungen):**

| Knoten | Art | Aktion / Entscheidung | Nachfolger |
|---|---|---|---|
| N-001 | start | Inventar / Count angefordert | → N-002 |
| N-002 | action | Backend-Abdeckung / gespeicherten Cursor laden oder initialisieren | → N-003 |
| N-003 | action | Nächste begrenzte Seite lesen | → N-004 |
| N-004 | decision | Seite gültig und Fortschritt? | Nein → N-005; Ja → N-006 |
| N-005 | action | Unvollständig / Fehler markieren | → N-010 |
| N-006 | action | UIDs deduplizieren und Inventarblock speichern | → N-007 |
| N-007 | decision | Alle Backends vollständig? | Ja → N-009; Nein → N-008 |
| N-008 | decision | Weitere Seite im Requestbudget? | Ja → N-003; Nein → N-012 |
| N-009 | action | Count = eindeutige UID-Anzahl; vollständig markieren | → N-010 |
| N-010 | subprocess | Resultat / Inventar publizieren → Unterprozess FLOW-006 | → N-011 |
| N-011 | end | Inventarstatus | Endzustand |
| N-012 | decision | Gesamtbudget und Generation gültig? | Ja → N-013; Nein → N-005 |
| N-013 | action | Cursor und Blöcke als running sichern | → N-010 |

**Trace:** REQ-003, REQ-004, REQ-012, REQ-016, REQ-019; Tasks TASK-002, TASK-011, TASK-018, TASK-019; Tests TEST-010, TEST-015, TEST-019. Diagramm: [SVG](pap/FLOW-004.svg), [Mermaid](pap/FLOW-004.mmd), [DOT](pap/FLOW-004.dot).

### FLOW-005 – Quota-Stapel und Einzelstatus

Pro aktiver Generation höchstens ein aktiver Quota-Stapel nach vorgeschlagenem Profil. Inventar wird durch FLOW-004 bereitgestellt; keine vom Client frei gewählte UID. Nach geprüftem Leseweg wird jeder Benutzer unabhängig verarbeitet, danach Block über FLOW-006 veröffentlicht. Strikte Abschlussprüfung in FLOW-007. Ein Konto ohne Home-Mount gilt bei N-006 als ermittelt (Status „nicht initialisiert“, DEC-031) und wird ohne Verbrauchswert normalisiert.

**Voraussetzungen:** BLOCK-001/003 aufgelöst; Inventar vorhanden; autorisierte aktuelle Generation.. **Eingaben:** Serverseitig zugeteilter UID-Stapel, Bewiesener Quota-Adapter. **Ausgaben:** QuotaRow-Block und Fortschritt, Fehler-/Stale-Status pro UID.

**Schleifen / Abbruch:** Pro Claim endliche Anzahl UIDs (Vorschlag 50); bei Budgetende offener Rest als nicht fertig behandeln, nicht erneut doppelt claimen. Neue Stapel nur bei offener UI und gültiger Generation; kein Cron.

**Schrittfolge (Knoten und Verzweigungen):**

| Knoten | Art | Aktion / Entscheidung | Nachfolger |
|---|---|---|---|
| N-001 | start | Quota-Batch-Request | → N-002 |
| N-002 | decision | Aktuell, aktiv, freie UID-Arbeit und Inventar? | Nein → N-003; Ja → N-004 |
| N-003 | end | Busy / fertig / nicht zulässig | Endzustand |
| N-004 | action | Stapel atomar beanspruchen | → N-005 |
| N-005 | action | Nächste UID nebenwirkungsfrei lesen | → N-006 |
| N-006 | decision | Alle benötigten Werte ermittelbar? | Nein → N-007; Ja → N-008 |
| N-007 | action | Fehler markieren; alten Wert stale behalten | → N-009 |
| N-008 | action | Finite / unlimited normalisieren; Rest berechnen | → N-009 |
| N-009 | decision | Weitere UID innerhalb Budget? | Ja → N-005; Nein → N-010 |
| N-010 | decision | Stapel vollständig verarbeitet? | Nein → N-011; Ja → N-012 |
| N-011 | action | Nicht abgearbeitete UID als offen / Fehler kennzeichnen | → N-012 |
| N-012 | subprocess | Fertigen Block sicher veröffentlichen → Unterprozess FLOW-006 | → N-013 |
| N-013 | end | Batchstatus und Fortschritt | Endzustand |

**Trace:** REQ-004, REQ-005, REQ-010, REQ-011, REQ-012, REQ-013, REQ-016, REQ-019; Tasks TASK-003, TASK-012, TASK-015, TASK-016, TASK-018; Tests TEST-001, TEST-004, TEST-005, TEST-009, TEST-010, TEST-014, TEST-019. Diagramm: [SVG](pap/FLOW-005.svg), [Mermaid](pap/FLOW-005.mmd), [DOT](pap/FLOW-005.dot).

### FLOW-006 – Sicherer Commit und Fencing

Gemeinsamer Commit für Module und Stapel. Zuerst Datenvalidierung und unveränderlicher Block, danach kurzer atomarer Manifest-/Claim-Abgleich. Ein fehlgeschlagener Schreibvorgang darf keinen terminalen Erfolg hinterlassen. Fencing ersetzt keine sichere Drain-Zeit. Idempotenz wird vor Prüfung des noch offenen Claims ausgewertet, aber erst nach Generation-/Rechteprüfung. Bei fremdem Claim oder Revisionkonflikt kein Überschreiben des Manifestes.

**Voraussetzungen:** Aktueller autorisierter Request oder bereits begonnene Arbeit; bewiesene Koordination.. **Eingaben:** Generation, Claim-Token, typisiertes Ergebnis, Manifestrevision. **Ausgaben:** Veröffentlicht / idempotent / verworfen / Fehler.

**Schleifen / Abbruch:** Keine unbeschränkten Retries; bei Revisionkonflikt nur nach sicherem erneuten Lesen begrenzt erneut versuchen, sonst Fehler. Sperre in jedem Pfad lösen. Bei ungültigem Claim keine Änderung des aktiven Zustands; nur gültiger Claim mit Schreibfehler darf Fehlerstatus setzen.

**Schrittfolge (Knoten und Verzweigungen):**

| Knoten | Art | Aktion / Entscheidung | Nachfolger |
|---|---|---|---|
| N-001 | start | Ergebnis übernehmen | → N-002 |
| N-002 | decision | Schema und Ergebnis gültig? | Nein → N-003; Ja → N-004 |
| N-003 | action | Gültiges Fehlerresultat vorbereiten | → N-005 |
| N-004 | action | Unveränderlichen Ergebnisblock vorbereiten | → N-005 |
| N-005 | action | Kurze Sperre; aktuellen Zustand lesen | → N-006 |
| N-006 | decision | Generation aktuell und Rechte gültig? | Nein → N-007; Ja → N-009 |
| N-007 | action | Alten Commit verwerfen; Lock lösen | → N-008 |
| N-008 | end | STALE / abgewiesen | Endzustand |
| N-009 | decision | Claim bereits veröffentlicht? | Ja → N-010; Nein → N-012 |
| N-010 | action | Vorhandenen Status zurückgeben; Lock lösen | → N-011 |
| N-011 | end | Idempotent | Endzustand |
| N-012 | decision | Claim/Revision gültig und Block lesbar? | Nein → N-013; Ja → N-015 |
| N-013 | action | Commit ablehnen / Fehlerstatus; Lock lösen | → N-014 |
| N-014 | end | Commitfehler | Endzustand |
| N-015 | action | Referenz, Fortschritt, Claimstatus atomar publizieren; Lock lösen | → N-016 |
| N-016 | end | Resultat sichtbar | Endzustand |

**Trace:** REQ-007, REQ-010, REQ-011, REQ-012, REQ-013, REQ-014, REQ-015, REQ-023; Tasks TASK-004, TASK-013, TASK-014, TASK-015, TASK-016, TASK-017, TASK-018; Tests TEST-004, TEST-005, TEST-006, TEST-007, TEST-013. Diagramm: [SVG](pap/FLOW-006.svg), [Mermaid](pap/FLOW-006.mmd), [DOT](pap/FLOW-006.dot).

### FLOW-007 – Abschlussprüfung und gemeinsamer Zeitstempel

Serverseitiger Abschluss unter kurzer Koordinationssperre. Nur erfolgreiche, vollständige Generation mit konsistentem lesbarem Manifest und UID-Abdeckung setzt lastSuccessfulRefresh. Fehler und permanente unbekannte Werte verhindern Erfolg; der Status „nicht initialisiert“ (DEC-031) gilt als erfasst. Alte UID-Zeilen nur bei vollständiger Enumeration entfernen.

**Voraussetzungen:** Aktuelle Generation und Zugriff auf Kontrollzustand.. **Eingaben:** Modul-/Claimzustände, Inventarabdeckung, Cache-Blockreferenzen. **Ausgaben:** running, succeeded, partial/failed oder stale.

**Schleifen / Abbruch:** Kein eigenständiger Retry-Loop; laufender Zustand wird von späteren autorisierten UI-Anfragen erneut geprüft.

**Schrittfolge (Knoten und Verzweigungen):**

| Knoten | Art | Aktion / Entscheidung | Nachfolger |
|---|---|---|---|
| N-001 | start | Abschluss prüfen | → N-002 |
| N-002 | action | Sperre nehmen; Zustand erneut lesen | → N-003 |
| N-003 | decision | Aktuelle Generation? | Nein → N-004; Ja → N-006 |
| N-004 | action | Keine Änderung; Lock lösen | → N-005 |
| N-005 | end | STALE | Endzustand |
| N-006 | decision | Alle Module und Claims terminal? | Nein → N-007; Ja → N-009 |
| N-007 | action | Lock lösen; laufenden Status melden | → N-008 |
| N-008 | end | RUNNING | Endzustand |
| N-009 | decision | Alle Werte, UID-Abdeckung, Blöcke vollständig und erfolgreich? | Nein → N-010; Ja → N-013 |
| N-010 | action | Teilerfolge/alte Werte behalten; Timestamp unverändert | → N-011 |
| N-011 | action | Terminalen Teilfehler / Fehler publizieren; Lock lösen | → N-012 |
| N-012 | end | PARTIAL / FAILED | Endzustand |
| N-013 | action | Vollständiges Manifest ohne entfernte UID + Erfolgszeit atomar publizieren | → N-014 |
| N-014 | action | Lock lösen; alte nicht referenzierte Blöcke später bereinigen | → N-015 |
| N-015 | end | SUCCEEDED | Endzustand |

**Trace:** REQ-003, REQ-004, REQ-007, REQ-011, REQ-012, REQ-013, REQ-023; Tasks TASK-014, TASK-016, TASK-018, TASK-019; Tests TEST-001, TEST-005, TEST-009, TEST-010, TEST-013, TEST-016, TEST-019. Diagramm: [SVG](pap/FLOW-007.svg), [Mermaid](pap/FLOW-007.mmd), [DOT](pap/FLOW-007.dot).

### FLOW-008 – Abbruch, Lease-Ablauf und sicherer Neustart

Reaktive Prüfung beim nächsten autorisierten Aufruf, nicht durch Hintergrundjob. Die alte Generation wird nach Aktivitätsablauf beendet, aber neue Arbeit erst nach nachgewiesenem Drain erlaubt. Ein späterer Start verarbeitet alle Module neu.

**Voraussetzungen:** Kontrollzustand erreichbar; autorisierte Status-/Startanfrage.. **Eingaben:** Aktivitätsfrist, Claim-Deadlines, Drain-Nachweis. **Ausgaben:** RUNNING / ABORTED / BLOCKED / Start erlaubt.

**Schleifen / Abbruch:** Kein Timeout-Spin: bei nicht sicher beendetem Claim blockiert zurückgeben; neuer autorisierter Request darf erneut prüfen. Kein automatischer Refresh im offenen Tab.

**Schrittfolge (Knoten und Verzweigungen):**

| Knoten | Art | Aktion / Entscheidung | Nachfolger |
|---|---|---|---|
| N-001 | start | Ablauf / Wiederaufnahme prüfen | → N-002 |
| N-002 | action | Kurze Sperre; Kontrollzustand lesen | → N-003 |
| N-003 | decision | Aktivitätsfrist abgelaufen? | Nein → N-004; Ja → N-006 |
| N-004 | action | Lock lösen; laufenden Status zurückgeben | → N-005 |
| N-005 | end | RUNNING | Endzustand |
| N-006 | action | Generation terminal abbrechen; Fencing setzen; alte Werte behalten | → N-007 |
| N-007 | decision | Alte Arbeit sicher beendet / begrenzt? | Nein → N-008; Ja → N-010 |
| N-008 | action | Neustart sperren; Lock lösen | → N-009 |
| N-009 | end | BLOCKED | Endzustand |
| N-010 | action | Claims bereinigen; neue Generation erlauben; Lock lösen | → N-011 |
| N-011 | end | ABORTED / Neustart möglich | Endzustand |

**Trace:** REQ-009, REQ-013, REQ-014, REQ-015, REQ-023; Tasks TASK-004, TASK-005, TASK-015, TASK-017, TASK-019; Tests TEST-003, TEST-004, TEST-006, TEST-007, TEST-013. Diagramm: [SVG](pap/FLOW-008.svg), [Mermaid](pap/FLOW-008.mmd), [DOT](pap/FLOW-008.dot).

### FLOW-009 – Cache lesen, Backend wählen und Frische bewerten

Gültigkeit von 900 s ist keine physische Aufbewahrungsdauer. Primär nur nachweislich gemeinsames Nextcloud-Cache-Backend; AppData-Fallback ohne Backendwechsel im laufenden Durchlauf. Fehlende Sperrfähigkeit kann Lesezugriff auf alte konsistente Werte erlauben, aber keinen Start.

**Voraussetzungen:** Autorisierte UI-Anfrage; Schema und Backend-Capabilities bekannt.. **Eingaben:** Backendverfügbarkeit, Manifest und Datenblöcke, Serverzeit. **Ausgaben:** Cache-Daten mit Frische und Fehlerstatus; Startberechtigung separat.

**Schleifen / Abbruch:** Keine wiederholte Backend-Umschaltung. Bei aktiver Generation festes Backend; Verlust führt zu unvollständigem Zustand und sicherem späterem Neustart.

**Schrittfolge (Knoten und Verzweigungen):**

| Knoten | Art | Aktion / Entscheidung | Nachfolger |
|---|---|---|---|
| N-001 | start | Cache-Status lesen | → N-002 |
| N-002 | decision | Aktive Generation mit festem Backend? | Ja → N-003; Nein → N-004 |
| N-003 | action | Gebundenes Backend verwenden | → N-007 |
| N-004 | decision | Geeigneter gemeinsamer Cache? | Ja → N-005; Nein → N-006 |
| N-005 | action | Nextcloud Cache verwenden | → N-007 |
| N-006 | action | AppData-Fallback prüfen / auswählen | → N-007 |
| N-007 | decision | Manifest und referenzierte Blöcke lesbar? | Nein → N-008; Ja → N-009 |
| N-008 | input_output | Vorhandene konsistente Teilwerte; Cache ungültig | → N-012 |
| N-009 | decision | Letzter vollständiger Erfolg <=900 s und kein späterer Fehler? | Ja → N-010; Nein → N-011 |
| N-010 | input_output | Daten frisch anzeigen | → N-012 |
| N-011 | input_output | Alte Daten mit Status anzeigen; Cache ungültig | → N-012 |
| N-012 | end | Cache-Status; sichere Startfähigkeit separat | Endzustand |

**Trace:** REQ-007, REQ-008, REQ-011, REQ-012, REQ-015, REQ-021, REQ-023; Tasks TASK-004, TASK-013, TASK-014, TASK-015, TASK-020; Tests TEST-002, TEST-005, TEST-007, TEST-013, TEST-016, TEST-018. Diagramm: [SVG](pap/FLOW-009.svg), [Mermaid](pap/FLOW-009.mmd), [DOT](pap/FLOW-009.dot).

## Fehlerbehandlung, Schleifen und Sonderfälle

- Rechte/CSRF und Eingaben auf jeder internen Route prüfen. Nicht-Admin oder Sitzung weg: keine Daten/Claims, UI beendet. Keine Browsersteuerung von Pfad oder UID-Liste.
- Cache-Lesen prüft Schema und Referenzintegrität; Teilwerte markiert. Frische <=900 s nur bei vollständiger erfolgreicher Generation; DEC-019 schlägt Invalidierung bei späterem Fehler vor. Retention getrennt.
- Inventar- und Quota-Schleifen begrenzt (Cursorfortschritt, Request- und Gesamtbudget); Zwischenstand running bei weiter gültiger Generation, terminaler Fehler bei fehlender Abdeckung oder Deadline. Keine Ersetzung unbekannter Quotas durch Null. Endliche UID-Stapel; Nullquota keine Division, unlimited separat.
- Atomare Claims: parallele Admins teilen Generation. Sperre kurz, lange Abfragen außerhalb. Fehler vor Publikation darf keine lesbare Referenz auf unvollständigen Block hinterlassen. Idempotenter Wiederholungscommit nur derselbe bereits publizierte Claim in aktueller Generation; fremder Claim ohne Schreibwirkung.
- Abbruch reaktiv nach Aktivitätsfrist; kein Cron. Fencing vor verspätetem Commit; neue Generation erst nach sicherer Beendigung alter Arbeit. Ohne belegte sichere Schranke blockiert bleiben. Bereits gespeicherte Teilergebnisse behalten, kein Timestamp-Update.
- Alle Module terminal und vollständig? Nur dann Erfolg; sonst partial/failed und alter Timestamp. Dauerhaft unbekannte Benutzerwerte verhindern Erfolg (Q17). Kein Retry-Loop im dauerhaft geöffneten Tab. User-Änderung während Enumeration bei erkannter Abweichung als unvollständig markieren; kein transaktionaler Snapshot versprochen.
- Wenn Nextcloud API oder Locking-Kandidat nicht geeignet ist, Blocker offen lassen; keine unautorisierte Ausweichimplementierung.

## Daten, Zustände und Abnahmepfade

Gemeinsame Generation-ID bindet ControlState, Manifest, Modul- und Batchclaims. Separate Erfassungszeiten pro Ergebnis und ein gemeinsamer lastSuccessfulRefresh. running → succeeded/partial/failed/aborted; aborted/draining → Neustart möglich oder blocked, nie alte Arbeit fortsetzen. Backendwahl pro Generation fest; Statuslesen allein ist keine Datenerfassung.

| Pfad | Relevante Flows | Beobachtbarer Nachweis |
|---|---|---|
| Frischer/fehlender Cache, manueller Start | FLOW-001/002/009 | TEST-001/002/003/016 |
| Physischer Storage, unsupported Storage | FLOW-003 | TEST-008 |
| Alle UID, Grenzwerte und nicht initialisierte Konten | FLOW-004/005/007 | TEST-009/010/019 |
| Parallele Admins, stale Commit, sichere Abbrüche | FLOW-002/006/008 | TEST-004/006/007/013 |
| Teilergebnisse, alter Timestamp, strikter Erfolg | FLOW-005/006/007/009 | TEST-005/016 |
| Admin-Gate, Datenminimierung, Session | FLOW-001/002/006 | TEST-012/018/020 |
| Große Inventare/Batchbudget | FLOW-004/005 | TEST-014 |
| Tabelle auf Cache, UI-Zustände | FLOW-001/009 | TEST-011/017 |

Alle Flows sind Modellvorschläge, nicht verifizierte Implementierungen. BLOCK-001/002/003 müssen vor betroffener Produktumsetzung gelöst sein.

## Diagrammverzeichnis

| FLOW | Zweck | Dateien |
|---|---|---|
| FLOW-001 | Dashboard: Öffnen, Aktualisieren und Ergebnisanzeige | [SVG](pap/FLOW-001.svg) · [Mermaid](pap/FLOW-001.mmd) · [DOT](pap/FLOW-001.dot) |
| FLOW-002 | Refresh-Start und Single-Flight | [SVG](pap/FLOW-002.svg) · [Mermaid](pap/FLOW-002.mmd) · [DOT](pap/FLOW-002.dot) |
| FLOW-003 | Physische Dateisystemmetriken | [SVG](pap/FLOW-003.svg) · [Mermaid](pap/FLOW-003.mmd) · [DOT](pap/FLOW-003.dot) |
| FLOW-004 | Benutzerinventar und Count | [SVG](pap/FLOW-004.svg) · [Mermaid](pap/FLOW-004.mmd) · [DOT](pap/FLOW-004.dot) |
| FLOW-005 | Quota-Stapel und Einzelstatus | [SVG](pap/FLOW-005.svg) · [Mermaid](pap/FLOW-005.mmd) · [DOT](pap/FLOW-005.dot) |
| FLOW-006 | Sicherer Commit und Fencing | [SVG](pap/FLOW-006.svg) · [Mermaid](pap/FLOW-006.mmd) · [DOT](pap/FLOW-006.dot) |
| FLOW-007 | Abschlussprüfung und gemeinsamer Zeitstempel | [SVG](pap/FLOW-007.svg) · [Mermaid](pap/FLOW-007.mmd) · [DOT](pap/FLOW-007.dot) |
| FLOW-008 | Abbruch, Lease-Ablauf und sicherer Neustart | [SVG](pap/FLOW-008.svg) · [Mermaid](pap/FLOW-008.mmd) · [DOT](pap/FLOW-008.dot) |
| FLOW-009 | Cache lesen, Backend wählen und Frische bewerten | [SVG](pap/FLOW-009.svg) · [Mermaid](pap/FLOW-009.mmd) · [DOT](pap/FLOW-009.dot) |

Quellen der Diagramme sind die Graphdaten in `plan.json`; die erzeugten Dateien nicht unabhängig bearbeiten.
