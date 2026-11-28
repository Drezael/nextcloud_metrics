# 03 – Vorgehensplan

**Projekt:** Nextcloud Metrics · **Ziel:** App 1.0

**Konzeptquelle:** SRC-001, Konzept 1.0 vom 27.11.2026; SRC-002 Entscheidung E-01, SRC-003 Entscheidung E-07 und Abnahme TASK-001 vom 28.11.2026 · **Paket:** 1.2 · **Datum:** 28.11.2026

**Status:** vorläufig (`provisional`), prüfbereite Soll-Planung; kein Implementierungs- oder Freigabenachweis.

## Entwicklungsmodell und Begründung

Iterativ mit expliziten Machbarkeits- und Release-Gates. Die Anforderungen sind weitgehend entschieden, jedoch sind Quota-Lesen, vollständige Enumeration und clusterfähige Koordination ohne Datenbanktabellen unbelegt. Deshalb zuerst kleine wegwerfbare Prototypen an konkreten Release-Tags; erst nach Nachweis die betroffenen Produktionsmodule. Unabhängige UI-Fixtures und Build-Arbeiten können parallel laufen, sofern beauftragt. Die kurzen Inkremente minimieren Nacharbeit bei API-Unterschieden. Kein Scrum-Zwang, keine feste Sprintlänge ohne Teamkapazität.

## Arbeitsorganisation und Rollen

| Rolle | Aufgabe / Entscheidungsrecht |
|---|---|
| Produktverantwortung (offen) | Bestätigt Anforderungen, Design, App-ID/Lizenz und Änderungen; entscheidet bei nicht lösbarem Gate; allein keine technische Freigabe. |
| Architektur (offen) | Matrix und technische Verträge, Koordinationsnachweis, ADRs; darf Muss-Vorgaben nicht ändern. |
| Backend (offen) | Isolierte Adapter, Sperren, DTOs und Controller; keine verbotene Datenerfassung. |
| Frontend (offen) | UI, Cache-first, progressiver Refresh, Accessibility; arbeitet gegen DTOs. |
| QA / Security (offen) | Unabhängige Test-/Race-/Privacy-Review, Reproduktion, Freigabeempfehlung. |
| Betrieb / Release (offen) | Test-/Pilotprofile, Lastgrenzen, Release und Rückfall; Änderung nur nach Betreiber-/Produktfreigabe. |

KI-Agenten werden wie beauftragte Mitwirkende behandelt, nicht als autonome Entscheider. Jeder Auftrag nennt TASK-ID, Zielartefakt, erlaubten Arbeitsbereich, Vorgänger und Prüfvertrag. Kein Zugriff auf produktive Konten oder ungefragte Agenten-/Dienst-Ausführung. Übergabe mit Commit/Diff, Tests und offenen Punkten; eine menschliche Rolle bewertet Gateresultate.

## Arbeitszyklus und Standards

1. Intake: Task aus `plan.json`/`task-order.json` auswählen; Ist-Stand und Auftrag prüfen.
2. Refinement: REQ/DEC/RISK/TEST/FLOW und benötigte API-Versionen lesen; Ready nur bei erfüllten Vorgängern und ohne offene zugeordnete Blocker.
3. Umsetzung: kleiner Branch/isolierte Änderung nach vereinbartem Repo-Standard, keine fremden Codeänderungen. Fixtures und negative Fälle von Beginn an; API-Signaturen gegen konkrete Tags prüfen.
4. Review: unabhängige Prüfung von Vertrag, Berechtigung, Seiteneffekten, Datenintegrität, Timeout und Versionskompatibilität. Bei koordinationskritischen Änderungen zusätzlich Race-/Crash-Test.
5. Integration: reproduzierbarer Build, zugehörige Tests, keine neue Warnung ohne Begründung; keine blockierten Aufgaben als fertig markieren.
6. Demo/Feedback: Admin-Dashboard gegen synthetische Daten, Lade- und Fehlerzustände und Tabelle vorführen; Benutzeroberfläche separat akzeptieren.
7. Done: Nachweis, Artefakt, Ergebnis und Planabweichungen dokumentieren; Status im Projekttracking fortschreiben.

Vorschlag für Commit-Referenz: `TASK-012: normalize quota values`; konkrete Branch-/CI-Politik wird im Repository-Setup vereinbart. Prototypcode nicht unreviewt in Produktcode übernehmen.

## Qualitätssicherung und Schutzmaßnahmen

Unit-Tests für Quota- und Storage-Semantik, Gültigkeit (Fake Clock), DTOs und Zustände. Integration je stabilem Tag für Backendabdeckung, nebenwirkungsfreies Lesen, Session-Gate, AppData/Cache. E2E für progressive UI und Multi-Admin. Race-/Fault-Injection für Sperren, alte Commits, Crash und Eviction. Security-Prüfung aller Routen und Datenschutz-Lifecycle; Lastprofil erst nach Messung freigeben. Keine Freigabe allein aufgrund grüner Unit-Tests.

Fehlerklassifizierung (Vorschlag): kritisch = unberechtigter Zugriff, Konten-/Dateiveränderung, Datenabfluss, unkontrollierte konkurrierende Arbeit; hoch = falsche Frische, unvollständiger Erfolg, Datenverlust oder unsupported Version, die als unterstützt gemeldet wird; mittel = klar gekennzeichneter, begrenzter Funktionsfehler; niedrig = Darstellungsproblem ohne fachliche Auswirkung. Kritische/hohe Defekte verhindern Release. Jede Behebung enthält Reproduktion und Regressionstest. Bei einem Prototyp, der keine Anforderung erfüllt, nicht „Test erfolgreich“ vermerken: Befund dokumentieren, Blocker offen halten. Kein ungefragtes Umstellen auf SQL, Cron oder externen Dienst.

Schutz: Testkonten synthetisch, keine produktiven personenbezogenen Daten in Git/CI/Logs; keine eigene Authentisierung, No-Store/CSRF, Adminrechte je Request. Asset- und Lizenzprüfung TASK-006/025. Rechtliche Prüfung der Aufbewahrung durch zuständige Rolle noch offen.

## Änderungs- und Entscheidungsmanagement

Änderung als Vorschlag mit Ausgangs-REQ und Ursache erfassen. Auswirkungen auf Datenmodell, UI, Versionen, Sicherheit, Test, Flow, Tasks, Gates und Release prüfen. Produktverantwortung entscheidet fachlich, Architektur/QA bestätigen Machbarkeit; bei Sicherheits-/Betriebsänderung zusätzlich Betreiber. Q07-A ersetzt Hybridverfahren, Q17-C bleibt strikt. O-01/O-02/O-03 nicht durch stille Vereinfachung auflösen. Beispiel: dauerhaft nicht lesbare Quota eines nie angemeldeten Benutzers → BLOCK-001 bleibt offen; Optionen zur Anforderungsänderung dokumentieren, nicht automatisch auswählen. (So geschehen: Entscheidungsvorlage E-01 aus TASK-003, von der Produktverantwortung als Option B entschieden → DEC-031, Paket 1.1.) Nach Entscheidung REQ-/DEC-/BLOCK-Status und zugehörige Tests/Flows in allen Plänen und JSON aktualisieren, IDs erhalten, Paketversion erhöhen, Builder erneut ausführen und Team informieren.

## Messung, Feedback und Verbesserung

Vorgeschlagene Statusmetriken: abgenommene Tasks/REQ, offene Blocker/Defekte, getestete stabile Versionen, reproduzierte Race-/Recovery-Fälle und beobachtete Performance. Keine Fortschrittsprozente aus geschätzten Aufgaben ableiten. Je Integrationsinkrement kurze Review der tatsächlichen Messwerte (p50/p95/max Requestdauer, RAM, Cache-Größe, Abbruch, UI-Reaktionszeit), Feedback zu Quota-Darstellung und Fehlertext. Grenzwerte in TASK-026 mit Betreiber beschließen. Nach Meilenstein retrospektiv unnötige Last, API-Kompatibilitätsprobleme und Defektursachen auswerten. Statusbericht: letzter nachgewiesener Stand, nächste zulässige Aufgaben, Gatebefund, Abweichung, benötigte Entscheidung. Keine Termine oder Kapazität versprochen.
