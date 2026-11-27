# Nextcloud Metrics – Fachliches und technisches Konzept

**Version:** 1.0  
**Datum:** 27.11.2026  
**Status:** Fachlich ausgearbeitet; technische Machbarkeitsnachweise offen  
**Konzeptart:** Eigenständige Nextcloud-App für Instanzadministratoren

## 1. Zusammenfassung

Nextcloud Metrics stellt Administratoren in einer eigenständigen App eine Übersicht über den physischen Speicherplatz des Daten-Dateisystems, die Benutzeranzahl und die individuellen Benutzerquotas bereit. Das Dashboard orientiert sich funktional und optisch an der ownCloud Metrics-App, erhält aber eine eigene Implementierung und Gestaltung im Nextcloud-Stil.

Die Metriken werden ausschließlich beim Öffnen der App bei fehlendem oder ungültigem Cache beziehungsweise durch eine manuelle Aktualisierung erfasst. Ein instanzweiter Cache besitzt eine Gültigkeit von 15 Minuten. Unabhängige HTTP-Abfragen und eine Stapelverarbeitung der Benutzerquotas ermöglichen eine fortlaufende, nicht blockierende Ergebnisanzeige. Es gibt keine Hintergrundjobs und keine externe Metriken-API.

## 2. Ausgangslage und Problemstellung

Physische Dateisystemkapazität und logische Benutzerquotas sind unterschiedliche Größen. Nextcloud berücksichtigt bei Benutzerquotas seine eigenen Speicherregeln; beispielsweise werden bestimmte Metadaten, Papierkorbinhalte und Dateiversionen nicht dem normalen Benutzerquota zugerechnet [S1]. Daher ist die Summe der Benutzerverbräuche kein Ersatz für die Dateisystemauslastung.

Große Benutzerbestände, externe Benutzerverzeichnisse und unterschiedliche Nextcloud-Versionen machen eine vollständige Erfassung anspruchsvoll. Die App muss diese Unterschiede transparent behandeln, ohne Konten oder Benutzerdateien zu verändern.

## 3. Ziele und Erfolgskriterien

- Eine verständliche administrative Übersicht über sämtliche geforderten Metriken bereitstellen.
- Cache-Daten sofort anzeigen, ohne die Datenerfassung abzuwarten.
- Fertige Metrikmodule und Benutzerstapel unabhängig voneinander anzeigen und speichern.
- Instanzweit höchstens eine aktive Aktualisierung koordinieren.
- Alle über die Nextcloud-Benutzerverwaltung verfügbaren Benutzer berücksichtigen.
- Ausschließlich vollständige, erfolgreiche Aktualisierungen als frisch kennzeichnen.
- Nur Instanzadministratoren dürfen die App sehen und benutzen.
- Die App muss mit allen zum jeweiligen App-Release offiziell gepflegten Nextcloud-Hauptversionen kompatibel sein.

## 4. Zielgruppen und Beteiligte

| Rolle | Berechtigungen |
|---|---|
| Instanzadministrator | Dashboard öffnen, Metriken einsehen, suchen, sortieren, Seiten wechseln, aktualisieren |
| Gruppenadministrator / delegierter Administrator ohne globale Adminrechte | Kein Zugriff |
| Regulärer Benutzer / nicht angemeldeter Benutzer | Kein Zugriff |
| Betreiber | Installation, Cache- und Nextcloud-Konfiguration, Betrieb und Fehlerdiagnose |
| Entwickler / Tester | Umsetzung, Kompatibilitäts- und Sicherheitsnachweise |

Die App ist ein reines Auswertungswerkzeug. Änderungen an Benutzerkonten, Quotas, Dateien oder Instanzkonfiguration sind nicht vorgesehen.

## 5. Leistungsumfang und Abgrenzung

**Version 1.0:** Dashboard, physische Dateisystemmetriken, Benutzeranzahl, vollständige Quota-Tabelle, instanzweiter Cache, AppData-Fallback, manuelle und öffnungsabhängige Aktualisierung, Fortschritts- und Fehleranzeige, Administratorzugriff.

Unterstützt werden lokale Dateisysteme einschließlich serverseitig eingebundener NFS-/SMB-Dateisysteme und Container-Volumes, sofern die Kapazität über den Dateisystempfad sinnvoll verfügbar ist. Bei gemeinsam genutzten Dateisystemen werden bewusst die Werte des gesamten Dateisystems angezeigt.

**Nicht enthalten:** Object Storage als primärer Datenspeicher (Erweiterung vorbereitet), historische Metriken, Exportfunktion, externe Monitoring-/OCS-API, periodische Hintergrundabfragen, externe Dienste zur Metrikenerfassung, Shell-Befehle, rekursive Dateisystemscans, eigene Cache-Datenbanktabellen, Änderungen an Benutzerkonten oder Quotas. Zusätzliche Funktionen außerhalb dieser Version bedürfen einer neuen Entscheidung.

## 6. Anforderungen

Alle nachfolgenden Anforderungen sind aus den bestätigten Vorgaben abgeleitet. Technische Detailentscheidungen und Vorschläge stehen in Kapitel 12.

| ID | Muss-Anforderung | Prüfkriterium |
|---|---|---|
| A-01 | Eigenständige App, eigener Navigationspunkt, nur globale Administratoren | Normalbenutzer und Gruppenadmins sehen die App nicht; direkte Requests werden verweigert |
| A-02 | Gesamtkapazität, belegter und verfügbarer physischer Speicher | Werte entsprechen der definierten Dateisystemsicht |
| A-03 | Anzahl aller Benutzer der Instanz | Eindeutige Benutzerkennungen aller verfügbaren Backends werden berücksichtigt |
| A-04 | Benutzerübersicht mit ID, Anzeigename, Status, Gesamtquota, Belegung und Restquota | Alle Felder je Benutzer sichtbar; unbekannte Werte nicht als Null dargestellt |
| A-05 | Unbegrenztes Quota korrekt anzeigen | Gesamtquota und Restquota: Unbegrenzt; Belegung separat |
| A-06 | Suche, Sortierung, Paginierung, grafische Auslastung | Bedienung arbeitet ausschließlich auf Cache-Daten |
| A-07 | Instanzweiter Cache, gemeinsame Gültigkeit von 900 Sekunden | Gültige Daten werden beim Öffnen ohne neue Erfassung geladen |
| A-08 | Automatische Aktualisierung beim Öffnen bei fehlendem/ungültigem Cache | Alle drei Module werden gestartet |
| A-09 | Manuelle Aktualisierung unabhängig vom Cache-Alter | Ein Klick startet einen gemeinsamen Durchlauf; Button bleibt bis zum Endzustand gesperrt |
| A-10 | Parallele HTTP-Abfragen und Stapelverarbeitung | Fertige Module und Stapel sind vor dem Gesamtabschluss sichtbar |
| A-11 | Erfolgreiche Teilergebnisse speichern; alte Werte bei Fehler behalten | Fehler eines Moduls löscht keine erfolgreichen Daten |
| A-12 | Strikte Vollständigkeit | Gemeinsamer Erfolgszeitstempel ändert sich nur bei vollständiger erfolgreicher Erfassung aller Metriken und Benutzer |
| A-13 | Instanzweit eine Aktualisierung | Konkurrierende Administratoren starten keine separaten Durchläufe |
| A-14 | Abbruch und Neustart | Unterbrochene Durchläufe werden nicht fortgesetzt; bereits gespeicherte Werte bleiben erhalten |
| A-15 | Nextcloud-Cache mit AppData-Fallback | Ohne geeignetes Cache-Backend werden Metriken über AppData gespeichert, sofern die Koordination sicher möglich ist |
| A-16 | Nextcloud-eigene Datenquellen; PHP-Ausnahme für physische Speicherwerte | Keine externe Metrikenquelle, kein Shell-Aufruf, keine direkte Abfrage von Core-Datenbanktabellen |
| A-17 | Unterstützte Nextcloud-Versionen und erweiterbare Storage-Provider | Freigabetests pro unterstützter Hauptversion; Storage-Provider austauschbar |
| A-18 | Keine externe Metriken-API und keine Hintergrundjobs | Ausschließlich geschützte UI-Endpunkte, keine registrierten Erfassungsjobs |
| A-19 | Keine Initialisierung oder Veränderung von Benutzerkonten/-verzeichnissen | Auch Abfragen nicht initialisierter Benutzer bleiben frei von solchen Seiteneffekten |

## 7. Lösungs- und Umsetzungskonzept

### 7.1 Architektur

Vorgeschlagene Komponenten (Bezeichnungen sind Arbeitsnamen):

| Komponente | Aufgabe |
|---|---|
| Dashboard (Vue/Nextcloud-UI) | Anzeige, Aktualisieren, Suche, Sortierung, Paginierung, Fortschritt |
| PageController / MetricsController | App-Seite und geschützte, interne HTTP-Routen |
| RefreshCoordinator | Gemeinsame Aktualisierungs-ID, Zustände, Sperren, Timeout und Abschlussprüfung |
| StorageMetrics | Physische Speicherwerte als zusammengehöriges Ergebnis |
| UserMetrics | Benutzeranzahl und Vollständigkeit der Zählung |
| QuotaMetrics | Benutzerinventar, stapelweise Quota-Erfassung und Einzelstatus |
| StorageProviderInterface | Einheitlicher Vertrag für physische Speichermetriken |
| LocalStorageProvider | Dateisystembasierte Erfassung in Version 1.0 |
| UserBackendAdapter / QuotaAdapter | Nextcloud-Benutzerverwaltung und versionsabhängige Quota-Lesefunktionen |
| CacheManager | Speicherung, Lesen, Gültigkeit und Schema-Version |
| NextcloudCacheBackend / AppDataCacheBackend | Primärspeicher und Fallback über Nextcloud-Schnittstellen |

Backend in PHP mit Nextcloud AppFramework, Frontend mit Nextcloud-kompatiblen Vue-Komponenten als Umsetzungsvorschlag. Die konkrete Bibliotheks- und PHP-Version richtet sich nach der Kompatibilitätsmatrix. Die Module verwenden typisierte Ergebnisobjekte mit Status, Daten, Erfassungszeit und Fehlercode. Abhängigkeiten werden über Nextclouds Dependency Injection bezogen. Eine spätere Object-Storage-Implementierung muss nur den Provider-Vertrag erfüllen; deren Kapazitätssemantik wird separat entschieden.

### 7.2 Physische Speichermetriken

Das Datenverzeichnis wird serverseitig aus Nextclouds Konfiguration (z. B. OCP\IConfig) ermittelt. Es wird niemals als frei wählbarer Pfad aus einem Browser-Request übernommen. Die zugelassenen PHP-Funktionen `disk_total_space()` und `disk_free_space()` liefern Gesamtkapazität beziehungsweise verfügbaren Speicher für diesen Pfad [S2].

| Feld | Definition |
|---|---|
| totalBytes | Gesamtkapazität |
| freeBytes | Für den abfragenden Prozess verfügbarer Speicher |
| usedBytes | totalBytes minus freeBytes |
| utilizationPercent | usedBytes / totalBytes × 100 bei positiver Kapazität |

Diese operative Belegungsdefinition kann reservierte Blöcke einschließen und ist nicht zwingend identisch mit der Summe tatsächlich belegter Dateiblöcke. Dateisystem-, Projekt- oder Exportquotas können die gemeldete Kapazität beeinflussen. Die Anzeige wird als „Dateisystem des Datenverzeichnisses“ beschriftet. Negative, widersprüchliche, nicht numerische oder fehlgeschlagene Messwerte führen zu einem Modulfehler; es wird kein Ersatzpfad gemessen. Keine Summierung externer Benutzer-Mounts. Bei Object Storage darf der lokale App- oder Konfigurationsspeicher nicht irreführend als Instanzkapazität ausgegeben werden.

### 7.3 Benutzeranzahl und Quota-Erfassung

Die Benutzerverwaltung erfolgt über öffentliche Nextcloud-Schnittstellen, insbesondere OCP\IUserManager und OCP\IUser. `IUser::getQuota()` beziehungsweise versionsabhängig `getQuotaBytes()` liefern das effektive Quota inklusive Standardquota [S3]. Zählmethoden können Backends ohne Zählunterstützung auslassen [S4]; eine bloße Summe der gemeldeten Backend-Zahlen reicht daher nicht als Vollständigkeitsnachweis. Ein versionskompatibler, paginierter Inventarisierungsweg mit Deduplizierung nach UID muss für lokale, deaktivierte und externe Konten geprüft werden. Benutzer ohne bisherige Anmeldung sind nicht auszuschließen.

Die Zählung startet unabhängig vom Quota-Modul. Falls eine schnelle Zählung keine nachweislich vollständige Abdeckung erreicht, wird das Ergebnis erst durch eine vollständige Inventarisierung bestätigt; unvollständige Zahlen sind als solche zu kennzeichnen. Das Quota-Modul verarbeitet das Inventar stapelweise. Jede Zeile besitzt folgende Felder:

| Feld | Bedeutung |
|---|---|
| uid, displayName | Eindeutige Kennung, Anzeigename |
| enabled | Aktiviert, deaktiviert oder unbekannt |
| quotaKind | limited, unlimited oder unknown |
| quotaBytes, usedBytes, freeBytes | Bytewerte oder null bei nicht ermittelbaren Werten; unlimited separat typisiert |
| utilizationPercent | Prozentwert bei positivem endlichem Quota und bekanntem Verbrauch |
| status, observedAt, errorCode | Aktualität, Erfassungszeit, gegebenenfalls Fehler |

Endliches Restquota = max(0, Gesamtquota − Belegung). Überzogene Quotas zeigen eine Auslastung über 100 % an; der Balken ist auf 100 % begrenzt. Bei einem Nullquota gibt es keine Division durch null. Unbegrenztes Quota wird für Gesamt- und Restquota als „Unbegrenzt“ dargestellt; die Belegung muss trotzdem ermittelt werden. Unbekannt ist niemals Null oder unbegrenzt. Für die Belegung ist die logische Quota-Semantik von Nextcloud maßgeblich; keine eigenen Dateigrößensummen.

**Machbarkeitsgrenze:** Eine universell nebenwirkungsfreie Abfrage der belegten Quotas aller Benutzer ist noch nicht nachgewiesen. Der aktuelle Nextcloud-Quellcode enthält bei `getUserFolder()` Pfade, die Benutzerordner erzeugen oder eine verzögerte Initialisierung verwenden können [S5]. Deshalb darf dieser Aufruf nicht ungeprüft eingesetzt werden. Der Quota-Adapter muss je unterstützter Version einen zulässigen Leseweg nachweisen; eine nicht ermittelbare Belegung wird als Fehler mit gegebenenfalls letztem bekannten Wert angezeigt. Nach Q17 ist selbst bei dauerhaft fehlenden Werten kein vollständiger Erfolg zulässig. Keine Zwangsinitialisierung, keine direkte Core-Tabellenabfrage und kein erfundener Nullwert als Umgehung.

### 7.4 Aktualisierungsablauf

1. Beim Öffnen lädt das Frontend den Cache-Status, die vorhandenen Speichermetriken, die Benutzerzahl und die erste Tabellenseite. Vorhandene Daten sind sofort sichtbar.
2. Ein gültiger Cache benötigt keine Erfassung. Bei fehlendem oder ungültigem Cache wird ein Refresh angefordert. Der manuelle Button fordert unabhängig vom Alter einen Refresh an.
3. Der Koordinator erstellt atomar einen instanzweiten Durchlauf oder liefert die ID des bereits aktiven Durchlaufs. Weitere Admins schließen sich diesem an.
4. Das Frontend stößt StorageMetrics, UserMetrics und QuotaMetrics über unabhängige asynchrone Requests an. QuotaMetrics erhält begrenzte, serverseitig kontrollierte Stapel. Vorübergehend offene Requests dürfen andere Module nicht durch einen unnötig gehaltenen PHP-Session-Lock blockieren [S6].
5. Jedes erfolgreiche Modul und jeder erfolgreiche Stapel wird validiert, gespeichert und direkt angezeigt. Einzelne Benutzerfehler stoppen nicht die Bearbeitung der übrigen Benutzer.
6. Weitere geöffnete Admin-Clients lesen den gemeinsamen Status und die Cache-Ergebnisse über kurze UI-Anfragen. Sie dürfen nur noch nicht beanspruchte Arbeit des gleichen Durchlaufs übernehmen; keine doppelten Stapel.
7. Der Koordinator prüft Abschluss, Vollständigkeit, Fehlerfreiheit und Konsistenz des Benutzerinventars. Erst danach wird der gemeinsame Erfolgszeitstempel gesetzt. Bei Fehlern bleiben die erfolgreichen Teilergebnisse und frühere gültige Einzelwerte erhalten.
8. Der Button wird nach einem terminalen Zustand (Erfolg, Teilfehler, Fehler, Abbruch) freigegeben. Keine automatischen Endlosschleifen. Es gibt keine Hintergrundjobs und keine automatische periodische Neuerfassung bei dauerhaft geöffneter App.

Wenn kein Admin-Client den Durchlauf weiter antreibt, laufen höchstens bereits gestartete Requests aus. Der Koordinator erkennt den Abbruch anhand einer zeitlich begrenzten Aktivitätsmarke. Ein neuer Durchlauf beginnt erst nach sicherer Freigabe und verarbeitet alle Module neu; er setzt den alten Durchlauf nicht fort. Abgelaufene IDs dürfen keine Cache-Werte oder Erfolgszeitstempel mehr schreiben. Ein geschlossener Browser kann nicht in jedem Fall einen sofortigen Abbruch garantieren.

### 7.5 Cache, Koordination und Datenkonsistenz

Primärer Cache: Nextclouds `OCP\ICacheFactory` mit instanzweit gemeinsamem Backend, z. B. `createDistributed()` nach Eignungsprüfung [S7]. Ein rein prozesslokaler oder in einer Clusterumgebung nur knotenlokaler Cache genügt nicht. Bei fehlendem geeignetem Backend verwendet die App `OCP\Files\IAppData` [S8]. Es gibt keine direkte Redis-/Memcached-Anbindung und keine eigenen Cache-Datenbanktabellen. Ein Speicherbackend wird pro Durchlauf eindeutig gewählt; ein Wechsel während eines aktiven Durchlaufs ist nicht zulässig. Bei Speicherverlust werden fehlende Daten neu erfasst. Kein Rückgriff auf ungeprüfte ältere Daten des anderen Backends als aktuellen Cache.

Der gemeinsame Cache-Metadatensatz enthält Schema-Version, letzten vollständigen Erfolgszeitstempel, aktuelle Durchlauf-ID, Zustand, Modulstatus, Fortschritt und Verweise auf Metrik-/Benutzerdaten. Einzelwerte behalten ihre Erfassungszeit. Große Benutzerbestände werden in begrenzten Blöcken statt als ein unbeschränktes Cache-Objekt gespeichert. Eine vollständig erfasste Benutzerliste ersetzt den früheren Bestand; bei unvollständiger Erfassung werden alte, nicht bestätigte Benutzer nicht fälschlich als gelöscht behandelt. Neu hinzugekommene und geänderte Benutzer werden im nächsten Durchlauf erfasst. Die Werte sind Beobachtungen über einen Erfassungszeitraum, kein transaktionaler Snapshot der gesamten Instanz.

**Gültigkeitsregel:** frisch, wenn ein vollständig erfolgreicher Durchlauf vorliegt, dessen Abschluss höchstens 900 Sekunden zurückliegt, alle benötigten Cache-Daten verfügbar sind und kein nachfolgender Durchlauf fehlgeschlagen oder abgebrochen ist. Die letzte Bedingung ist eine vorgeschlagene Präzisierung der strikten Regel, damit eine misslungene manuelle Aktualisierung keinen gemischten Datenstand als vollständig aktuell erscheinen lässt. Die physische Aufbewahrungsdauer wird unabhängig vom Gültigkeitsfenster festgelegt. Es gibt keinen historischen Metrikenspeicher. Cache-Daten können durch das Backend früher entfernt werden; die App muss das erkennen.

Die zentrale Koordination muss auch ohne verteilten Cache funktionieren. Als Kandidat für kurze atomare Zustandsübergänge dient `OCP\Lock\ILockingProvider` mit einem app-spezifischen Schlüssel [S9]. Unter einer kurzen exklusiven Sperre werden Durchlauf-ID, Aktivitätsfrist, Arbeitsansprüche und Ergebnisübernahme geprüft und aktualisiert. Lange Metrikabfragen laufen außerhalb dieser globalen Sperre. Nur atomar beanspruchte Stapel dürfen verarbeitet werden; Commit und Abschluss prüfen stets die aktuelle Durchlauf-ID (Fencing). Abgelaufene Arbeitsansprüche dürfen erst nach sicher begrenzter Ausführungszeit ersetzt werden. Die Sperre muss nach Ausnahmefehlern freigegeben werden. Ein einzelnes `isLocked()` vor einem Schreibzugriff oder eine ungeschützte Cache-Datei reichen nicht aus. Die atomare Zustandsablage und das Sperrverhalten einschließlich Clusterbetrieb und AppData-Fallback sind durch einen Prototyp nachzuweisen. Wenn keine sichere Koordination möglich ist, werden keine neuen Aktualisierungen gestartet; bereits verfügbare Daten bleiben gekennzeichnet lesbar.

### 7.6 Dashboard und Bedienung

Eigene App-Navigation nur für globale Administratoren; ein serverseitiger Berechtigungstest ist unabhängig von der Navigation verpflichtend. Vorgeschlagenes Layout:

- Kopfbereich: Titel „Metrics“, letzter vollständiger Aktualisierungszeitpunkt, Cache-Status und Aktualisieren-Schaltfläche.
- Übersicht: drei Speicherkarten (Gesamt, Belegt, Frei), grafische Auslastung und Benutzeranzahl.
- Benutzerübersicht: Suchfeld, sortierbare Spalten (UID, Anzeigename, Status, Gesamtquota, Belegt, Frei, Auslastung), Seitennavigation und Statusanzeige.
- Während einer Aktualisierung: modulbezogene Ladeanzeigen und Fortschritt der Quota-Verarbeitung. Ein vorhandener alter Wert bleibt sichtbar; neue Teilergebnisse ersetzen die entsprechenden Werte unmittelbar.
- Bei Fehler: verständliche Meldung, Kennzeichnung veralteter/fehlender Daten sowie Zeitpunkt der letzten erfolgreichen Erfassung. Unbekannte Werte werden mit „Nicht verfügbar“ dargestellt.

Gestaltungsprinzipien: Nextcloud-Theme, responsiv, Hell-/Dunkelmodus, Tastaturbedienung, übersetzbare Texte, ausreichender Kontrast. Farben nie als einzige Statusinformation. Keine Kopie von ownCloud-Code, Icons oder Layout. Interne Berechnungen in Bytes, konsistente lokalisierte Anzeige der Einheiten und Sortierung nach Rohwerten statt formatierter Zeichenketten. Tabellenbedienung liest ausschließlich Cache-Daten; eine UI-Filteränderung löst keine Erfassung aus. Bei laufender Verarbeitung wird eine Tabelle als unvollständig markiert. Unbegrenzte und unbekannte Werte erhalten eine explizite stabile Sortierregel.

### 7.7 Interne HTTP-Schnittstellen und Sicherheit

Die folgenden Routen sind konzeptionelle, nicht öffentlich dokumentierte App-interne UI-Routen; endgültige Pfade und DTOs werden in der Implementierung festgelegt.

| Methode / Route | Zweck |
|---|---|
| GET / | Geschützte App-Seite |
| GET /state | Cache-Status und Übersicht |
| GET /users | Cache-Tabelle mit Suche, Sortierung und Paginierung |
| POST /refresh | Start oder Anschluss an einen Durchlauf |
| POST /refresh/storage | Beanspruchung und Verarbeitung des Speichermoduls |
| POST /refresh/users | Beanspruchung und Verarbeitung der Benutzerzahl |
| POST /refresh/quota-batch | Nächsten serverseitig begrenzten Benutzerstapel verarbeiten |
| GET /refresh/status | Status, Fortschritt und aktualisierte Cache-Informationen |

Alle Routen prüfen den globalen Adminstatus bei jeder Anfrage, auch bei einer laufenden Aktualisierung. Nextcloud-Authentifizierung und CSRF-Schutz bleiben aktiviert; keine öffentliche Route, keine Freigabe für normale oder delegierte Gruppenadministratoren [S6]. Die UI verwendet die angemeldete Nextcloud-Sitzung, keine eigenen API-Schlüssel, Servicekonten oder externen Authentifizierungsmethoden. Es wird keine externe Integrations-API angeboten; die internen HTTP-Routen sind technisch dennoch HTTP-Schnittstellen und nicht als absolut unaufrufbar außerhalb des Browsers zu verstehen.

Parameter werden typisiert und validiert, Stapelgrenzen serverseitig erzwungen und parallele Arbeiten begrenzt. Keine vom Client frei vorgegebenen Speicherpfade oder beliebigen UID-Arbeitslisten. Cache-Daten dürfen nicht über öffentliche HTTP-/DAV-Pfade abrufbar sein. Sensible Antworten erhalten geeignete No-Store-Header; Metriken werden nicht in Browser-LocalStorage gespeichert. Anzeigenamen werden escaped; Fehlermeldungen enthalten keine Secrets oder internen Pfade. Logging erfolgt über Nextclouds Logging-System mit minimalen personenbezogenen Angaben.

## 8. Organisation, Ressourcen und Machbarkeit

Voraussetzungen sind eine unterstützte Nextcloud-Installation, ein funktionsfähiges PHP-/Webserver-Setup, Zugriff auf das Daten-Dateisystem und entweder ein geeigneter gemeinsamer Cache oder funktionsfähiges AppData samt sicherer Koordination. LDAP und weitere Benutzer-Backends bleiben Aufgabe der Nextcloud-Konfiguration. Es werden keine neuen externen Dienste vorgeschrieben.

Die Freigabematrix wird bei jedem App-Release anhand des offiziellen Wartungsplans erstellt; Nextcloud pflegt mehrere Hauptversionen gleichzeitig [S10]. Der genaue Versionsbereich wird vor Implementierung beziehungsweise Release aus den tatsächlich gepflegten Releases ermittelt, nicht aus dem `master`-Branch abgeleitet. App-Metadaten deklarieren die getesteten Versionsgrenzen. Vorgeschlagen sind Tests mit den von diesen Versionen unterstützten PHP- und Datenbankvarianten sowie repräsentativen Cache-/Dateisystem-Konfigurationen. Betriebsgröße, Budget, Aufwand, Entwicklerzuordnung, App-ID, Lizenz und Veröffentlichungsweg sind noch offen.

## 9. Risiken, Qualität und Schutzmaßnahmen

| ID | Risiko | Maßnahme |
|---|---|---|
| R-01 | Quota-Abfrage initialisiert Benutzerordner oder ist nicht verfügbar | Nebenwirkungsfreien Leseweg nachweisen; andernfalls fehlenden Wert kennzeichnen und keinen Erfolg melden |
| R-02 | Benutzer-Backend liefert unvollständige oder veränderte Listen | Deduplizierung, Abdeckungsprüfung, kontrollierte Paginierung, Konsistenzprüfung; unvollständige Zählung kennzeichnen |
| R-03 | Cache-Eviction, Größenlimit oder AppData-Ausfall | Blöcke, Integritätsprüfung, kontrollierter Neuaufbau, keine falsche Frische |
| R-04 | Konkurrenz, abgelaufene Sperren, verspätete Ergebnisse | Atomare Koordination, Durchlauf-ID, Arbeitsansprüche, Timeouts und Commit-Fencing |
| R-05 | Hohe Last oder PHP-/Proxy-Timeout | Begrenzte Stapel, kontrollierte Parallelität, keine rekursiven Scans, keine Endlosschleifen |
| R-06 | Irreführende physische Kapazität | Klare Dateisystembeschriftung, Prüfung von Mount-/Quota-Semantik, kein falscher Ersatzpfad |
| R-07 | Offenlegung personenbezogener Metriken | Strikter Adminzugriff, CSRF, No-Store, keine Telemetrie, keine öffentlichen Cache-Dateien |
| R-08 | API-Brüche bei Nextcloud-Updates | Öffentliche APIs bevorzugen, Adapter, automatisierte Versionsmatrix |
| R-09 | Dauerhaft ungültiger Cache aufgrund strikter Vollständigkeit | Transparente Fehleranzeige und keine automatischen Retry-Schleifen; Vorgabe nicht abschwächen |

Benutzerkennungen, Anzeigenamen, Status und Quotas sind administrativ relevante personenbezogene Informationen. Datenminimierung, Schutz des AppData-Bestands, Löschung veralteter Cache-Blöcke und Entfernung bei Deinstallation sind vorzusehen; rechtliche/betriebliche Aufbewahrungsanforderungen wurden nicht geprüft. Die App darf weder Benutzer- noch Instanzdaten für eigene Zwecke übermitteln.

## 10. Roadmap und nächste Schritte

| ID | Schritt | Ergebnis |
|---|---|---|
| M-01 | Unterstützte Versionsmatrix und API-Prototypen prüfen | Nachweis für Quota-Lesen, vollständige Benutzerauflistung und Nebenwirkungsfreiheit |
| M-02 | Cache-/AppData- und Locking-Prototyp erstellen | Sicherer gemeinsamer Durchlauf, insbesondere ohne verteilten Cache |
| M-03 | App-Grundgerüst und Administratorzugriff implementieren | Geschützte Navigation, Seite und interne Routen |
| M-04 | Storage-Provider und Benutzer-/Quota-Adapter implementieren | Typisierte Metrikergebnisse, Fehlerfälle, Stapelverarbeitung |
| M-05 | CacheManager und RefreshCoordinator implementieren | Gültigkeit, Teilergebnisse, konkurrierende Anfragen und Abbruch |
| M-06 | Dashboard und Quota-Tabelle implementieren | Progressive Anzeige, Interaktionen und Fehlerzustände |
| M-07 | Automatisierte Integrations-, Last- und Sicherheitstests | Freigabenachweise je unterstützter Version |
| M-08 | Paketierung, Installations-/Betriebsdokumentation, Pilotbetrieb | Releasefähiges App-Paket nach bestandener Abnahme |

M-01 und M-02 sind Machbarkeits-Gates. Bei einem nicht lösbaren Konflikt muss vor der Produktfreigabe eine Anforderungsänderung ausdrücklich beschlossen werden. Termine und konkrete Verantwortliche sind nicht festgelegt. Object Storage bleibt eine separate spätere Ausbaustufe.

## 11. Validierung, Abnahme und Weiterentwicklung

| Test | Erwartetes Ergebnis |
|---|---|
| T-01 | Erststart ohne Cache startet drei unabhängige Module; Teilergebnisse erscheinen sofort |
| T-02 | Frischer Cache wird beim Öffnen ohne neue Erfassung genutzt; nach mehr als 900 Sekunden wird aktualisiert |
| T-03 | Manueller Refresh bei frischem Cache startet einen vollständigen Durchlauf; Button bleibt gesperrt |
| T-04 | Zwei Administratoren und parallele Browser-Tabs teilen eine Durchlauf-ID und erzeugen keine doppelten Stapel |
| T-05 | Fehler eines Moduls oder Benutzers lässt erfolgreiche Werte bestehen, setzt keinen neuen Erfolgszeitstempel |
| T-06 | Unterbrechung, Timeout und verspätete Antwort: kein Überschreiben des neuen Durchlaufs; nächste Aktualisierung startet neu |
| T-07 | Cache ohne verteiltes Backend nutzt AppData; ohne sichere Sperre verweigert die App den Refresh |
| T-08 | Lokaler Datenträger, NFS, SMB und Container-Volume liefern die definierte Dateisystemsicht; Object Storage wird nicht fehlinterpretiert |
| T-09 | Endliches, Standard-, Null-, überzogenes, unbegrenztes und unbekanntes Quota werden korrekt unterschieden |
| T-10 | Lokale, deaktivierte, externe und noch nicht angemeldete Benutzer werden erfasst; keine Benutzerordner werden initialisiert |
| T-11 | Suche, Sortierung und Paginierung arbeiten auf Cache-Daten, auch während unvollständiger Erfassung |
| T-12 | Nicht-Admins, Gruppenadmins, anonyme und unzulässige CSRF-Requests erhalten keine Metriken; entzogenes Adminrecht wirkt sofort bei der nächsten Anfrage |
| T-13 | Cache-Verlust, beschädigte Daten, Backend-Wechsel und App-Update ergeben keine fälschlich frischen Daten |
| T-14 | Repräsentativer großer Benutzerbestand: begrenzte Request-Dauer, kontrollierter Speicherbedarf und weiterhin bedienbare UI |
| T-15 | Alle offiziell unterstützten Hauptversionen bestehen die erforderlichen Tests; keine externen Erfassungsendpunkte/-jobs |

Vorgeschlagene Startwerte für Lasttests: 100, 1.000 und 10.000 Testbenutzer, initial 50 Benutzer je Quota-Stapel und höchstens ein aktiver Quota-Stapel je Durchlauf. Diese Zahlen sind keine vereinbarten Leistungsgrenzen; sie sind nach Messung anzupassen. Zeitbudgets, Speichergrenzen, Abfrage-Timeout, Lease-Laufzeit und Cache-Aufbewahrungsdauer sind vor Freigabe anhand der Pilotumgebung festzulegen. Eine feste Aktualisierungsdauer kann ohne konkrete Umgebung nicht garantiert werden.

## 12. Entscheidungen, Annahmen und offene Punkte

| Frage | Bestätigte Entscheidung |
|---|---|
| Q00 | Keine Erinnerungen oder früheren Gespräche verwenden |
| Q01 | Physischer Speicherplatz |
| Q02 | Lokale Dateisysteme; spätere Object-Storage-Erweiterung vorbereiten |
| Q03 | Nextcloud-APIs; PHP-Ausnahme für physische Speicherwerte |
| Q04 | Gesamtes Dateisystem anzeigen |
| Q05 | Unbegrenztes Quota anzeigen |
| Q06 | Alle offiziell unterstützten Nextcloud-Hauptversionen |
| Q07 | Parallele asynchrone HTTP-Abfragen; ersetzt das zunächst gewählte Hybridverfahren |
| Q08 | Instanzweiter Cache mit gemeinsamem Zeitstempel (ersetzt die entfallene Frage zu Hintergrundjobs) |
| Q09 | Erfolgreiche Teilergebnisse speichern |
| Q10 | Eine gemeinsame Aktualisierung |
| Q11 | Stapelverarbeitung mit Teilergebnissen |
| Q12 | Nextcloud-Cache-System |
| Q13 | Fallback auf Nextcloud-AppData |
| Q14 | Unterbrochene Aktualisierung abbrechen und neu starten |
| Q15 | Anzeigename, Status, Suche, Sortierung, Paginierung, grafische Quota-Auslastung |
| Q16 | Alle Nextcloud-Benutzer-Backends |
| Q17 | Strikte vollständige Aktualisierung |

**Vorgeschlagene, nicht ausdrücklich bestätigte Details:** Vue/PHP-Komponentenstruktur, Arbeitsnamen und interne Routen, Zustandsmodell mit Durchlauf-IDs, Fehler als zusätzliche Cache-Ungültigkeitsbedingung, kurze koordinierende Sperren, Byte-Datenmodell, Layout-Details und Lasttestwerte. Sie konkretisieren die bestätigten Anforderungen, sind aber keine nachgewiesenen Implementierungsentscheidungen.

**Offene Punkte und Blocker:**

- O-01 (Freigabeblocker): Quota-Verbrauch für sämtliche Benutzer ohne Konto-/Ordnerinitialisierung über zulässige Nextcloud-Funktionen nachweisen. Dauerhaft unbekannte Werte verhindern nach Q17 einen vollständigen Erfolg.
- O-02 (Freigabeblocker): Atomare, instanzweite Koordination und konsistente AppData-Schreibvorgänge ohne geeignetes Cache-Backend nachweisen. Auch Cache-Eviction darf keine konkurrierenden Durchläufe ermöglichen.
- O-03 (Freigabeblocker): Vollständigkeit der Benutzerenumeration über alle tatsächlich eingesetzten Backends und unterstützten Versionen nachweisen; keine allgemeine Garantie für beliebige Drittanbieter-Backends.
- O-04: Konkrete Versions-/PHP-/Datenbankmatrix, Cache-Aufbewahrung, Stapelgröße, Zeitlimits und Skalierungsziele anhand von Tests festlegen.
- O-05: App-ID, endgültiger Name, Lizenz, Release-Verfahren, Sprachen und konkrete UI-Gestaltung festlegen. Die Referenz-App von ownCloud wurde nicht visuell oder lizenzrechtlich untersucht.

Es wurden öffentliche Dokumentation und ausgewählte aktuelle Nextcloud-Quellcodeabschnitte geprüft, jedoch keine Nextcloud-Testinstanz betrieben und keine Implementierung erstellt. Die Machbarkeits-Gates sind deshalb ausdrücklich offen.

## 13. Quellen und Änderungsverlauf

Öffentliche Referenzen, geprüft am 27.11.2026 (Quellcode aus `master` ist nur ein Hinweis und kein Beleg für alle stabilen Versionen):

- [S1] Nextcloud User Manual – Storage quota: https://docs.nextcloud.com/server/stable/user_manual/en/files/quota.html
- [S2] PHP-Handbuch – https://www.php.net/manual/en/function.disk-total-space.php und https://www.php.net/manual/en/function.disk-free-space.php
- [S3] Nextcloud IUser: https://github.com/nextcloud/server/blob/master/lib/public/IUser.php
- [S4] Nextcloud IUserManager: https://github.com/nextcloud/server/blob/master/lib/public/IUserManager.php und https://github.com/nextcloud/server/blob/master/lib/private/User/Manager.php
- [S5] Nextcloud Root / getUserFolder: https://github.com/nextcloud/server/blob/master/lib/private/Files/Node/Root.php
- [S6] Nextcloud Developer Manual – Controllers: https://docs.nextcloud.com/server/stable/developer_manual/basics/controllers.html
- [S7] Nextcloud Memory caching: https://docs.nextcloud.com/server/stable/admin_manual/configuration_server/caching_configuration.html und https://github.com/nextcloud/server/blob/master/lib/public/ICacheFactory.php
- [S8] Nextcloud IAppData: https://github.com/nextcloud/server/blob/master/lib/public/Files/IAppData.php
- [S9] Nextcloud ILockingProvider: https://github.com/nextcloud/server/blob/master/lib/public/Lock/ILockingProvider.php
- [S10] Nextcloud Maintenance and release schedule: https://docs.nextcloud.com/server/stable/admin_manual/release_schedule.html

Version 1.0 (27.11.2026): Erstfassung auf Grundlage der Ausgangsanforderungen und der Antworten Q00–Q17. Keine früheren Gespräche oder Erinnerungen verwendet.
