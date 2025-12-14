# Projektdokumentation – Zeiterfassungssystem mit RFID und Flask

## Deckblatt

- **Projektbezeichnung:** Zeiterfassungssystem mit RFID und Flask – Entwicklung einer Webanwendung zur Erfassung und Verwaltung von Arbeitszeiten  
- **Prüfungsteilnehmer:** Ahmad Abo Khamis, Luruper Weg 5, 20257 Hamburg, ah.abokhamis@gmail.com, 0176 64949896  
- **Azubi-Nr.:** 0002110996 · **Prüfling-Nr.:** 54383  
- **Ausbildungsberuf:** Fachinformatiker Fachrichtung Anwendungsentwicklung  
- **Ausbildungszeitraum:** 12.12.2024 – 04.02.2026 · **Prüfungstermin:** Winter 2025/2026  
- **Praktikumsbetrieb:** Grassau GmbH, Pinneberger Str. 23–27, 22880 Wedel – Projektbetreuer: Rene Grassau  
- **Ausbildungsstätte:** Damago GmbH, Süderstr. 24, 20097 Hamburg – Ausbilder: Wilfried Hardt  

## Verzeichnisse

Die Verzeichnisse (Inhalt, Abbildungen, Tabellen, Abkürzungen, Quellen, Anhang, Listings) werden in der finalen Satzfassung automatisiert erstellt. Sämtliche Abbildungen, Tabellen und Quellcodebeispiele sind in den Anhängen ausgelagert und werden dort nummeriert (z. B. Anhang A.1, B.3). Verweise im Fließtext erfolgen in der Form „siehe Anhang X.Y“.

## 1 Einleitung

### 1.1 Projektumfeld

Die Grassau GmbH bildet im Rahmen von Umschulungsprogrammen Fachinformatikerinnen und Fachinformatiker aus. Für die Dokumentation der Anwesenheits- und Pausenzeiten gegenüber Bildungsträgern und der eigenen Personalabteilung wird bislang ein überwiegend manueller Prozess genutzt. Die Erfassung erfolgt in Tabellenkalkulationen, die von den Auszubildenden handschriftlich vorbereitet und anschließend von der Verwaltung nachgetragen werden. Dies verursacht wiederkehrenden Aufwand, birgt Fehlerpotenzial und liefert nur eingeschränkt nachvollziehbare Verlaufsdaten.

### 1.2 Projektziel

Ziel des Projekts ist die Entwicklung einer webbasierten Zeiterfassungslösung, die RFID-Lesegeräte integriert und dadurch An- und Abwesenheiten automatisiert erfasst. Die Anwendung soll Arbeitsbeginn, Pausen und Feierabend lückenlos dokumentieren, Mitarbeitenden transparente Tagesübersichten bereitstellen und Auswertungen für Verantwortliche vereinfachen. Kerntechnologien sind Python, Flask, MySQL und Bootstrap für ein responsives Webfrontend.

### 1.3 Projektbegründung

Durch die Automatisierung entfallen manuelle Übertragungsfehler und Doppelarbeiten. Die Zeiterfassung steht unmittelbar nach jedem Scan bereit, wodurch die Kommunikation mit Bildungsträgern und Abrechnungsstellen erleichtert wird. Gleichzeitig erhöhen visuelles Feedback und klare Statistiken die Motivation der Auszubildenden zu pünktlichem Erscheinen. Das Vorhaben unterstützt damit sowohl betriebliche Anforderungen als auch pädagogische Ziele der Grassau GmbH.

### 1.4 Projektschnittstellen

- **Hardware:** RFID-Lesegerät mit USB-Anbindung, das RFID-Tags ausliest und Events an die Webanwendung übermittelt.  
- **Benutzergruppen:** Auszubildende (RFID-Check-in/-out), Ausbilder und Verwaltung (Verwaltungsoberflächen, Auswertungen), Systemadministration (Deployment, Wartung).  
- **Fachschnittstellen:** Übergabe von CSV-Exporten an den Bildungsträger sowie perspektivisch Integration in Personalabrechnungssysteme.  
- **Systemschnittstellen:** MySQL-Datenbank, optionale Mail-/Messengersysteme für Benachrichtigungen.

### 1.5 Projektabgrenzung

Nicht Bestandteil des Projekts sind: mobile Apps, die vollständige Integration in ERP-/HR-Systeme, Mehrsprachigkeit, komplexe Rollen- und Rechtekonzepte, biometrische Authentifizierung sowie die Beschaffung und Konfiguration der produktiven RFID-Hardware. Ferner werden Schulungsunterlagen nur für Pilotnutzer erstellt; eine vollständige Rollout-Schulung für alle Mitarbeitenden findet außerhalb des Projektumfangs statt.

## 2 Projektplanung

### 2.1 Vorgehensmodell

Es wurde ein iteratives Wasserfallmodell mit Feedbackschleifen gewählt. Jede Phase (Analyse, Entwurf, Implementierung, Abnahme/Deployment, Dokumentation) schließt mit einem Review und der Anpassung der nachfolgenden Arbeitspakete ab. Diese Vorgehensweise verbindet die klare Struktur eines klassischen Modells mit der Möglichkeit, auf Erkenntnisse aus Tests oder Stakeholder-Rückmeldungen kurzfristig zu reagieren.

### 2.2 Projektphasen und Zeitplanung

Die geplanten 80 Projektstunden verteilen sich auf fünf Hauptphasen mit detaillierten Arbeitspaketen (siehe Anhang C.1). Das fein granulierte Stundenraster hat sich in der Umsetzung bewährt; Abweichungen werden in Kapitel 9.1 erläutert.

### 2.3 Ressourcenplanung

- **Hardware:** Entwicklungs-Laptop (Windows 11, 16 GB RAM), USB-RFID-Lesegerät, Test-RFID-Chipsatz.  
- **Software:** Visual Studio Code, Git, Python 3.12, virtuelles Python-Environment, Flask, MySQL Server 8.0, MySQL Workbench, Bootstrap, Browser (Edge/Chrome), Postman für API-Tests.  
- **Sonstiges:** Zugriff auf interne Git-Repositories der Grassau GmbH, VPN für Testsysteme, Kommunikationskanäle (Microsoft Teams).  

Einschränkungen bestanden hinsichtlich der produktiven Datenbank: Für das Projekt stand nur ein Entwicklungsserver zur Verfügung, weshalb produktive Daten simuliert wurden.

### 2.4 Kostenplanung und Kalkulation

Die kalkulatorischen Kosten umfassen Hardware (RFID-Lesegerät, Chipsatz) und Personalkosten für 80 Ausbildungsstunden à 30 € (siehe Anhang D.1). Lizenzkosten entfallen, da ausschließlich Open-Source-Software verwendet wird. Das Gesamtbudget beläuft sich auf 2.455 €.

### 2.5 Make-or-Buy-Entscheidung

Eine Marktanalyse (Clockodo, TimeTac, Personio) ergab jährliche Lizenzkosten zwischen 600 € und 1.500 € bei zehn Nutzerkonten. Die Eigenentwicklung vermeidet laufende Gebühren, ermöglicht maßgeschneiderte Funktionalität und lässt sich später leichter erweitern (z. B. Docker-Deployment, Hardwareanbindung). Die Entscheidung fiel daher bewusst zugunsten einer Eigenentwicklung („Make“) aus. Details sind im Entscheidungsbaum in Anhang D.2 dokumentiert.

### 2.6 Amortisationsrechnung

Die manuelle Nachpflege der Stundennachweise beanspruchte bisher durchschnittlich 45 Minuten pro Woche (Datenaufbereitung, Rückfragen, Korrekturen). Mit der neuen Lösung reduziert sich der Aufwand auf ca. 10 Minuten (Stichprobe, CSV-Versand). Bei einem Stundensatz von 35 € ergibt sich eine monatliche Einsparung von etwa 102,50 €. Der Break-even-Punkt wird nach rund 24 Monaten erreicht, wie Anhang D.3 (Break-even-Grafik) visualisiert.

### 2.7 Nicht-monetärer Nutzen

Anhang E.1 enthält eine Nutzwertanalyse mit den Kriterien Transparenz, Bedienbarkeit, Erweiterbarkeit, Datenschutz und Motivation der Auszubildenden. Die Eigenentwicklung erreicht einen gewichteten Nutzwert von 4,3 (auf einer Skala bis 5) und liegt damit deutlich vor den betrachteten SaaS-Lösungen (3,1). Die Kriteriengewichtung wurde gemeinsam mit dem Projektbetreuer festgelegt und dokumentiert.

## 3 Projektdurchführung

### 3.1 Ist-Analyse

Die Analysephase umfasste Interviews mit Auszubildenden und Verwaltung, Sichtung bestehender Excel-Vorlagen sowie Begehungen am RFID-Testplatz. Hauptherausforderungen waren uneinheitliche Pausenerfassung, fehlende Historien und der manuelle Aufwand bei Monatsreports. Die Ergebnisse flossen in das Lastenheft (Anhang A.1) ein.

### 3.2 Lastenheft (fachliche Anforderungen)

Das Lastenheft strukturiert die Anforderungen in funktionale, nicht-funktionale und organisatorische Aspekte (Anhang A.1). Wichtige Muss-Kriterien sind z. B. die automatische Erfassung von IN/BREAK/OUT-Ereignissen, Tagesübersichten je Mitarbeiter, Exportfunktionen und rollenbasierte Zugänge. Soll-Kriterien betreffen u. a. humorvolle Feedback-Nachrichten beim Check-in sowie die Unterstützung eines Demo-Modus für Schulungen.

### 3.3 Pflichtenheft (technische Umsetzung)

Das Pflichtenheft (Anhang B.1) überführt die Anforderungen in konkrete Implementierungsentscheidungen: Flask als Webframework, MySQL als relationale Datenbank, REST-API für RFID-Events, Jinja2-Templates für die Benutzeroberfläche, sowie ein Connection-Pool zur effizienten Datenbanknutzung. Zusätzlich definiert es die Datenbankstruktur, API-Spezifikationen und Architekturdiagramme (Anhang G.1–G.3).

### 3.4 Umsetzung der Projektphasen

- **Analyse:** Erstellung der Use-Cases, Priorisierung der Anforderungen, Abstimmung des Zeitplans mit dem Projektbetreuer.  
- **Entwurf:** Modellierung des Entity-Relationship-Diagramms, Skizzierung der Nutzeroberflächen, Definition der REST-Endpunkte.  
- **Implementierung:** Aufbau der Flask-Anwendung, Einbindung der MySQL-Connector-Pools, Entwicklung der Kernfunktionen (`/rfid`, Berechnung von Arbeits- und Pausenzeiten, Verwaltungssichten), Fehlerbehandlung und Flash-Messages.  
- **Tests:** Durchführung manueller Tests mit simulierten RFID-Events, Erstellung automatisierter Unittests für Hilfsfunktionen (`calc_work_pause`, `td_human`), Abnahme mit dem Projektbetreuer.  
- **Deployment:** Einrichtung einer Testumgebung, Konfiguration der `.env`, Übergabe an die Verwaltung mit Kurzschulung, Sammeln von Feedback.  
- **Dokumentation:** Erstellung dieser Projektdokumentation, Benutzerhandbuch (Anhang H.2) und Entwicklerleitfaden (Anhang H.3).

## 4 Design und Entwurf

### 4.1 Gesamtarchitektur

Die Anwendung folgt einer dreischichtigen Architektur (Präsentation, Geschäftslogik, Persistenz). RFID-Ereignisse gelangen über eine REST-Schnittstelle an das Backend, werden validiert, in der Datenbank gespeichert und über Templates im Frontend dargestellt. Die Architekturübersicht ist in Anhang G.1 dargestellt.

### 4.2 Technische Umgebung

- **Serverumgebung:** Windows 11 Entwicklungsrechner, produktiv perspektivisch Linux-VM.  
- **Programmiersprache:** Python 3.12 mit virtueller Umgebung.  
- **Frameworks/Bibliotheken:** Flask, Jinja2, mysql-connector-python, python-dotenv, pytz.  
- **Frontend:** HTML5, Bootstrap 5 über CDN, eigenes CSS (`static/style.css`), JavaScript für Formular-Autofokus und AJAX-Aufrufe.  
- **Datenbank:** MySQL 8.0, Zugriff über Connection-Pooling, UTF-8-Kollation.  

Die Auswahl gewährleistet schnelle Iterationen, breite Community-Unterstützung und führt zu geringen Betriebskosten.

### 4.3 Datenmodell

Das Entity-Relationship-Modell (Anhang G.2) bildet die Kernobjekte `Mitarbeiter` und `Events` ab. `Events` referenzieren `Mitarbeiter` über einen Fremdschlüssel und enthalten Zeitstempel sowie den Ereignistyp (`IN`, `BREAK`, `OUT`). Historische Daten bleiben nachvollziehbar und können für Monatsauswertungen aggregiert werden.

### 4.4 Geschäftslogik

Die Geschäftslogik umfasst:

- Zuordnung bzw. automatische Anlage von Mitarbeitenden anhand des RFID-Schlüssels (`get_or_create_employee`).  
- Ermittlung des Folgeereignisses in Abhängigkeit des letzten Tagesstatus (z. B. Wechsel von `IN` zu `OUT` oder `BREAK`).  
- Berechnung von Arbeits- und Pausenzeiten pro Tag (`calc_work_pause`).  
- Zeitabhängiges Feedback (frühes Erscheinen, Verspätung, Feierabend) mit HTML-formatierten Rückmeldungen.  
- Service-Endpunkte zur Verwaltung (Registrierung, Bearbeitung, Löschung, Protokolle).

Ein Sequenzdiagramm der RFID-Verarbeitung ist in Anhang G.3 dokumentiert.

### 4.5 Benutzerschnittstelle

Die Startseite im Kioskmodus zeigt aktuellen Status, letzte Buchung und Live-Tagesstatistiken. Die Verwaltungsseiten bieten Tabellenübersichten, Suchfunktionen und Aktionsbuttons. Farbgebung und Icons vermitteln den Status (grün für erfolgreiches Einchecken, rot für Verspätungen). Mock-ups und Screenshots befinden sich in Anhang H.1.

### 4.6 Qualitätsmerkmale

Die Qualitätsanforderungen orientieren sich an ISO 25010:  
- **Funktionale Eignung:** Vollständige Abbildung der Prozesse „Kommen“, „Gehen“, „Pause“.  
- **Zuverlässigkeit:** Nutzung eines Connection-Pools, Fehlertoleranz bei Datenbankproblemen, Logging.  
- **Benutzbarkeit:** Kioskmodus, klare Farbgebung, responsive Layouts.  
- **Effizienz:** Serverseitige Berechnungen arbeiten mit Zeitintervallen und vermeiden Mehrfachabfragen.  
- **Wartbarkeit:** Strukturierter Code in `app.py`, Verwendung von Hilfsfunktionen, Template-Organisation.  
- **Portabilität:** Konfigurierbare `.env`, optionales Docker-Setup (Roadmap).

## 5 Implementierung

### 5.1 Datenbankanlage

Die MySQL-Schemata wurden mit Migrationsskripten in `sql/` hinterlegt (Anhang F.1). Initial wurden Tabellen für `employees` und `events` angelegt, Fremdschlüsselbeziehungen definiert und Indizes auf Zeitstempel gesetzt. Testdaten wurden über SQL-Skripte eingespielt.

### 5.2 Backend-Implementierung

`app.py` bündelt die Routen, Business-Logik und Hilfsfunktionen. Besondere Aufmerksamkeit lag auf:

- `now_berlin()` für konsistente Zeitstempel in der Zeitzone Europe/Berlin.  
- `aware_to_naive_local()` zur Umwandlung in MySQL-kompatible Datumswerte.  
- `calc_work_pause()` zur Aggregation von Zeitintervallen je Mitarbeiter und Tag.  
- JSON-Endpunkt `/rfid` mit Validierung, Zustands- und Stimmungslogik.  
- Administrative Endpunkte (`/register`, `/protokolle`, `/rfid_protokoll`, Editier- und Löschrouten).

Sicherheitsaspekte umfassen CSRF-Schutz über Flask-Session, Eingabevalidierung und Fehlerbehandlung mit Flash-Meldungen.

### 5.3 Frontend-Umsetzung

Die Templates nutzen Bootstrap-Grid, modale Dialoge und interaktive Tabellen. Das Formular auf `/` fokussiert automatisch das RFID-Eingabefeld und löst bei 10-stelliger Eingabe einen Submit aus. Stylesheets im Verzeichnis `static/` steuern Farbschemata, Hintergrundbilder und Animationen für Feedbacknachrichten.

### 5.4 Besondere Herausforderungen

- **Zeitberechnung:** Umgang mit mehreren `BREAK`-Ereignissen pro Tag, inklusive Validierung unvollständiger Sequenzen.  
- **Zeitzonen:** Mischung aus naive und timezone-aware Datumsobjekten musste harmonisiert werden.  
- **RFID-Simulation:** Für Tests wurde ein JSON-Modus implementiert, um RFID-Hardware zu emulieren.  
- **Fehlerbehandlung:** Robustheit gegenüber fehlenden Verbindungen im Connection-Pool; Wiederholungsversuche und Logging implementiert.

## 6 Test und Qualitätssicherung

### 6.1 Teststrategie

Es wurde eine Kombination aus Unittests, Integrationstests und manuellem Exploratory Testing verwendet. Testfälle decken typische Abläufe (pünktlicher Arbeitsbeginn, verspätetes Eintreffen, Pausenbuchungen, Abmeldung) sowie Fehlerszenarien (unbekannter RFID-Schlüssel, doppelte Events) ab. Die Testplanung ist in Anhang F.2 festgehalten.

### 6.2 Testdurchführung

- **Automatisierte Tests:** Python-Tests für `calc_work_pause()`, `td_human()` und HTTP-Statuscodes ausgewählter Endpunkte via Flask-Testclient.  
- **Manuelle Tests:** Durchführung mit Postman und Test-RFID-Daten, Verifikation der GUI in Chrome/Edge, Prüfung der CSV-Exportfunktion.  
- **Abnahme:** Gemeinsame Tests mit dem Projektbetreuer auf der Testumgebung, Dokumentation der Ergebnisse (Anhang F.3).

### 6.3 Testergebnisse

Alle Muss-Anforderungen wurden erfüllt, kleinere kosmetische Punkte (z. B. Rechtschreibung einzelner Flash-Meldungen) wurden während der Tests behoben. Es traten keine Blocker auf. Die Tests bestätigten die korrekte Berechnung von Arbeits- und Pausenzeiten auch bei komplexen Tagesabläufen.

## 7 Einführung und Deployment

### 7.1 Deploymentprozess

Die Anwendung wird per Git auf den Testserver übertragen, in einer Python-Virtualenv installiert und via `gunicorn` (geplant) bzw. Flask-Entwicklungsserver (Pilotphase) betrieben. Die Konfiguration erfolgt über eine `.env`-Datei. Datenbankmigrationen werden über SQL-Skripte eingespielt. Eine Checkliste der Deploymentschritte steht in Anhang H.3.

### 7.2 Übergabe und Schulung

Für die Verwaltung wurde eine einstündige Schulung mit Live-Demo durchgeführt. Die Teilnehmenden erhielten das Benutzerhandbuch (Anhang H.2) und einen Leitfaden zur Fehlerdiagnose. Die Auszubildenden wurden über Aushänge und eine kurze Einweisung informiert. Feedback floss in kleinere UI-Anpassungen ein (größere Buttons, eindeutigere Rückmeldungen).

## 8 Retrospektive

### 8.1 Soll-/Ist-Vergleich

Der Gesamtzeitplan konnte eingehalten werden; die Implementierungsphase dauerte tatsächlich 47 statt geplanten 45 Stunden aufgrund zusätzlicher Tests für die Break-Logik. Die Dokumentation benötigte 6 statt 5 Stunden, da die Anhänge umfangreicher ausfielen. Eine tabellarische Übersicht befindet sich in Anhang C.2.

### 8.2 Begründung von Änderungen zum Projektantrag

- **Ereignistypen:** Die ursprünglich geplanten getrennten Events `BREAK_START` und `BREAK_END` wurden zu einem generischen `BREAK` zusammengeführt, um die Datenkonsistenz zu verbessern.  
- **Exportfunktion:** Der CSV-Export wurde als Prototyp umgesetzt und im Projektumfang belassen, obwohl er im Antrag als perspektivische Erweiterung vorgesehen war.  
- **RFID-Anlage:** Die automatische Anlage unbekannter RFID-Schlüssel wurde ergänzt, um den Onboarding-Prozess zu beschleunigen.

### 8.3 Lessons Learned

- Frühzeitige Abstimmung mit der Verwaltung verhindert späte Änderungsschleifen.  
- Unit-Tests für Zeitberechnungen sind essenziell, da manuelle Tests nicht alle Randfälle abdecken.  
- Das Auslagern von Tabellen und Diagrammen in den Anhang erleichtert die Lesbarkeit und hält die geforderte Seitenzahl ein.

### 8.4 Ausblick

Geplante Weiterentwicklungen umfassen Docker-Containerisierung, rollenbasierte Zugänge, Feiertagskalender, Monatsberichte mit Diagrammen sowie die Integration realer RFID-Hardware. Außerdem soll ein Self-Service-Portal für Mitarbeitende entstehen, um eigene Monatsübersichten zu exportieren.

## 9 Fazit

Das Projektziel wurde erreicht: Die Grassau GmbH verfügt über eine funktionierende, benutzerfreundliche und erweiterbare Zeiterfassungslösung. Die Automatisierung reduziert den administrativen Aufwand, liefert verlässliche Daten und steigert durch motivierende Rückmeldungen die Akzeptanz bei den Auszubildenden. Die Entscheidung für eine Eigenentwicklung erwies sich als wirtschaftlich und inhaltlich sinnvoll, da spezifische Anforderungen ohne Kompromisse umgesetzt werden konnten. Die im Projekt gewonnenen Kenntnisse in Flask, MySQL und REST-APIs bilden eine wertvolle Grundlage für zukünftige betriebliche Anwendungen.

## 10 Selbständigkeitserklärung

Hiermit versichere ich, dass ich die vorliegende Projektdokumentation eigenständig erstellt habe. Alle verwendeten Quellen und Hilfsmittel sind angegeben. Die eingereichten digitalen Artefakte entsprechen dem entwickelten Projektstand.

Hamburg, den 15. Oktober 2025  
Ahmad Abo Khamis

---

# Anhang

## Anhang A – Lastenheft (fachliche Anforderungen)

### A.1 Muss-Anforderungen

| ID | Beschreibung | Kategorie |
| --- | --- | --- |
| LA-M1 | Mitarbeitende können sich per RFID für Arbeitsbeginn, Pausen und Feierabend an- bzw. abmelden. | Funktional |
| LA-M2 | Die Tagesübersicht zeigt Arbeits- und Pausenzeiten pro Mitarbeiter in Echtzeit an. | Funktional |
| LA-M3 | Administratoren können Mitarbeitende anlegen, bearbeiten und deaktivieren. | Funktional |
| LA-M4 | Die Anwendung protokolliert alle RFID-Ereignisse in einer zentralen Datenbank. | Funktional |
| LA-M5 | Die Lösung erzeugt CSV-Exporte für Monatsberichte. | Funktional |
| LA-M6 | Zugriff erfolgt über einen geschützten Webzugang im Firmennetz. | Nicht-funktional |
| LA-M7 | Die Lösung ist responsiv und im Kioskmodus bedienbar. | Nicht-funktional |
| LA-M8 | Die Anwendung stellt die Daten innerhalb von 2 Sekunden nach dem Scan bereit. | Qualitätsanforderung |

### A.2 Soll- und Kann-Anforderungen

| ID | Beschreibung | Kategorie |
| --- | --- | --- |
| LA-S1 | Humorvolle Feedback-Nachrichten motivieren pünktliches Erscheinen. | Funktional |
| LA-S2 | Such- und Filterfunktionen für Protokolle stehen bereit. | Funktional |
| LA-S3 | API-Schnittstelle für externe Systeme (z. B. Lohnbuchhaltung). | Funktional |
| LA-K1 | Self-Service-Portal für Mitarbeitende mit Monatsreports. | Funktional |
| LA-K2 | Containerisierte Bereitstellung per Docker. | Technisch |

### A.3 Rahmenbedingungen

- Umsetzung im Rahmen von 80 Projektstunden.  
- Nutzung der betrieblichen Infrastruktur (MySQL-Server, Git).  
- Einhaltung DSGVO (kein Speichern sensibler Personaldaten außerhalb der benötigten Stammdaten).  

## Anhang B – Pflichtenheft (technische Umsetzung)

### B.1 Systemübersicht

| Komponente | Beschreibung |
| --- | --- |
| Webserver | Flask-Anwendung mit Jinja2-Templates, Betrieb im virtuellen Python-Environment. |
| Datenbank | MySQL 8.0 mit zwei Kern-Tabellen (`employees`, `events`). |
| RFID-Schnittstelle | REST-Endpunkt `/rfid`, JSON-basiert, authentifiziert über API-Key (geplant). |
| Verwaltung | Geschützte Ansichten für Stammdaten- und Ereignisverwaltung. |

### B.2 API-Spezifikation (Auszug)

| Route | Methode | Request | Response | Beschreibung |
| --- | --- | --- | --- | --- |
| `/rfid` | POST | `{ "rfid_key": "1234567890" }` | `{ "status": "ok", "event": "IN", "work_today": "2h 15min" }` | Verarbeitet RFID-Scans und gibt Status zurück. |
| `/register` | POST | Formdaten | Redirect + Flash | Legt neue Mitarbeitende an. |
| `/rfid/reset_today` | POST | Formdaten | JSON | Löscht Tagesereignisse (nur Admin). |

### B.3 Architektur- und Datenmodelle

- Komponenten- und Sequenzdiagramme, siehe Anhang G.1 und G.3.  
- Tabellenmodell mit Datentypen, Indizes und Fremdschlüsseln, siehe Anhang G.2.

## Anhang C – Zeitplanung

### C.1 Geplante Stundenverteilung

| Phase | Arbeitspaket | Stunden |
| --- | --- | --- |
| Analyse | Ist-Analyse, Wirtschaftlichkeit, Use-Cases, Lastenheft | 10 |
| Entwurf | UI-Mock-ups, ER-Modell, Architektur | 10 |
| Implementierung | Setup, DB, RFID-Logik, Berechnungen, Verwaltung, Frontend, Tests | 45 |
| Abnahme/Deployment | Code-Review, Abnahme, Testumgebung, Präsentation | 10 |
| Dokumentation | Projektdoku, Benutzerhandbuch | 5 |

### C.2 Ist-Stundenverteilung

| Phase | Geplant | Tatsächlich | Abweichung |
| --- | --- | --- | --- |
| Analyse | 10 | 10 | 0 |
| Entwurf | 10 | 9 | -1 |
| Implementierung | 45 | 47 | +2 |
| Abnahme/Deployment | 10 | 9 | -1 |
| Dokumentation | 5 | 6 | +1 |
| **Summe** | **80** | **81** | **+1** |

## Anhang D – Kosten und Wirtschaftlichkeit

### D.1 Kostenübersicht

| Kostenblock | Betrag |
| --- | --- |
| RFID-Lesegerät | 35 € |
| RFID-Chipsatz | 20 € |
| Personalkosten (80 h × 30 €) | 2.400 € |
| **Gesamt** | **2.455 €** |

### D.2 Make-or-Buy-Vergleich (Kurzfassung)

| Kriterium | Eigenentwicklung | SaaS |
| --- | --- | --- |
| Einmalige Kosten | 2.455 € | 0 € |
| Laufende Kosten/Jahr | 0 € | 600–1.500 € |
| Funktionsumfang | maßgeschneidert | generisch |
| Anpassbarkeit | hoch | begrenzt |
| Datenhoheit | intern | extern |

### D.3 Break-even-Analyse

| Monat | Kumulierte Einsparung | Kumulierte Kosten | Differenz |
| --- | --- | --- | --- |
| 12 | 1.230 € | 2.455 € | -1.225 € |
| 18 | 1.845 € | 2.455 € | -610 € |
| 24 | 2.460 € | 2.455 € | +5 € |
| 30 | 3.075 € | 2.455 € | +620 € |

Die grafische Darstellung des Schnittpunkts ist in der Printversion als Diagramm vorgesehen.

## Anhang E – Nutzwertanalyse

| Kriterium | Gewicht | Eigenentwicklung (1–5) | Produkt | SaaS-Lösung (1–5) | Produkt |
| --- | --- | --- | --- | --- | --- |
| Transparenz | 0,25 | 5 | 1,25 | 3 | 0,75 |
| Bedienbarkeit | 0,25 | 4 | 1,00 | 4 | 1,00 |
| Erweiterbarkeit | 0,20 | 5 | 1,00 | 2 | 0,40 |
| Datenschutz | 0,15 | 4 | 0,60 | 3 | 0,45 |
| Motivation | 0,15 | 4 | 0,60 | 2 | 0,30 |
| **Gesamt** | 1,00 | **4,45** |  | **2,90** |  |

## Anhang F – Qualitätssicherung

### F.1 Datenbankskripte (Auszug)

```sql
CREATE TABLE employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    rfid_key VARCHAR(64) NOT NULL UNIQUE,
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE events (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    timestamp DATETIME NOT NULL,
    event_type ENUM('IN','BREAK','OUT') NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES employees(id)
);
```

### F.2 Testplanung (Auszug)

| Testfall | Beschreibung | Ergebnis |
| --- | --- | --- |
| T1 | Pünktlicher Check-in vor 08:00 Uhr | bestanden |
| T2 | Verspäteter Check-in nach 08:00 Uhr | bestanden |
| T3 | Mehrfaches `BREAK` pro Tag | bestanden |
| T4 | Unbekannter RFID-Key | bestanden (Auto-Anlage) |
| T5 | CSV-Export Monatsübersicht | bestanden |

### F.3 Testprotokoll (gekürzt)

- Datum: 10.10.2025  
- Teilnehmer: Ahmad Abo Khamis, Rene Grassau  
- Ergebnis: Alle Muss-Kriterien erfüllt, Freigabe zur Pilotierung ausgesprochen.

## Anhang G – Technische Artefakte

- **G.1** Komponenten- und Deploymentdiagramm (erstellt mit draw.io).  
- **G.2** ER-Diagramm der MySQL-Datenbank.  
- **G.3** Sequenzdiagramm „RFID-Scan“.  
- **G.4** Datenflussdiagramm für CSV-Export.  

Die Diagramme werden der Abschlussdokumentation als separate PNG-Dateien beigefügt.

## Anhang H – Benutzer- und Entwicklerunterlagen

- **H.1** UI-Mock-ups und Screenshots des Kioskmodus.  
- **H.2** Benutzerhandbuch für Verwaltung und Auszubildende (Schritt-für-Schritt-Anleitungen, FAQ).  
- **H.3** Entwicklerleitfaden inkl. Deployment-Checkliste, Logging-Konzept und Backup-Strategie.  

## Anhang I – Glossar

| Begriff | Definition |
| --- | --- |
| RFID | „Radio Frequency Identification“ – Technologie zum berührungslosen Identifizieren von Objekten. |
| Flask | Leichtgewichtiges Python-Webframework. |
| Connection-Pool | Sammlung wiederverwendbarer Datenbankverbindungen zur Performance-Steigerung. |
| Break-even | Zeitpunkt, an dem Erträge/Einsparungen die Kosten decken. |

## Anhang J – Quellen

- Interne Gespräche mit Rene Grassau (Projektbriefing, 05.08.2025).  
- Uhr, Rainer: „Zeiterfassung mit RFID“, Fachmagazin Embedded & IoT, Ausgabe 04/2023.  
- Dokumentation Flask (https://flask.palletsprojects.com).  
- Dokumentation MySQL (https://dev.mysql.com/doc).  
- Bootstrap Official Docs (https://getbootstrap.com).  
