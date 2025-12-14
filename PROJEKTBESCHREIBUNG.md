# Zeiterfassung-Ahmad – Projektueberblick

## Ziel
RFID-gestuetztes Zeiterfassungssystem fuer Auszubildende: Ein Leser sendet jeden Scan als HTTP-POST an den Flask-Server. Daraus entstehen An-, Ab- und Pausenbuchungen, die direkt in MySQL landen, im Kiosk-Frontend angezeigt und fuer Berichte ausgewertet werden.

## Aktueller Funktionsstand
- RFID-Endpoint `/rfid` (POST, JSON) mit optional `simulate_time` zum Testen ohne Hardware; unbekannte RFIDs werden auto-angelegt, Ereignisse toggeln zwischen IN/OUT bzw. BREAK_START/BREAK_END und liefern Arbeits-/Pausenzeit im Response.
- Reset-Endpoint `/rfid/reset_today` (POST, JSON) zum Loeschen heutiger oder aller Buchungen eines Mitarbeiters.
- Kiosk-UI `/` mit Live-Status, Tageswerten und Navigation zu Registrierung, Mitarbeitendenliste, RFID-Protokoll und Berichten.
- Mitarbeitenden-Verwaltung: anlegen (`/register`), bearbeiten (`/employee/<id>/edit`), loeschen einzelner Eintraege (`/delete_log`) oder kompletter Daten (`/delete_all_logs`).
- Ereignisprotokoll `/rfid_protokoll` inkl. Aufraeumen ueber `/delete_events` (alles, nach Jahr oder nach Monat `YYYY-MM`).
- Bericht `/report` mit Chart.js-Frontends und JSON-Datenquelle `/report/data` (filterbar nach Zeitraum und Mitarbeiter); spaete Starts werden in Minuten mitgefuehrt und in Abwesenheitstage umgerechnet.
- Health-Endpoints: `/health` (Alive) und `/dbcheck` (MySQL-Verbindungstest).

## Systemarchitektur
- Backend: Python 3.13, Flask 3, Jinja2-Templates, JSON-Routen, Connection-Pool ueber `mysql.connector`.
- Zeitzone: Europe/Berlin (pytz); Datums-/Zeitberechnung in Python, Speicherung als naive DATETIME.
- Konfiguration: `.env` per `python-dotenv` (FLASK_SECRET, MYSQL_HOST/PORT/USER/PASSWORD/DB).
- Frontend: Klassisches HTML/CSS (Styles in `static/style.css`), Chart.js nur auf der Berichtseite, Assets unter `static/images/`.

## Datenmodell (erwartet)
| Tabelle      | Zweck                          | Kernspalten                                                 |
|--------------|--------------------------------|------------------------------------------------------------|
| `employees`  | Stammdaten der Mitarbeitenden  | `id` (PK), `name`, `rfid_key` (UNIQUE), `beruf`, `email`, `created_at` |
| `events`     | Chronologisches Ereignislog    | `id` (PK), `employee_id` (FK), `timestamp`, `event_type`    |
| `logs`       | Historische Im-/Export-Tabelle | `id`, `name`, `rfid`, `beruf`, `email`, `timestamp`        |
| `vacations`* | Urlaubskalender (fakultativ)   | `id` (PK), `employee_id` (FK), `date_from`, `date_to`, `reason` |

\* Die App wertet Urlaub ueber `vacations` aus; das aktuelle SQL-Skript legt die Tabelle noch nicht an (siehe TODO).

## Wichtige Routen
| Route | Methode(n) | Beschreibung |
|-------|------------|--------------|
| `/` | GET | Kiosk-UI mit Eingabefeld, Status und Tageswerten. |
| `/health` | GET | Alive-Ping mit Serverzeit. |
| `/dbcheck` | GET | Testet MySQL-Verbindung. |
| `/register` | GET/POST | Neue Mitarbeitende erfassen. |
| `/employee/<id>/edit` | GET/POST | Stammdaten nachtraeglich pflegen. |
| `/protokolle` | GET | Mitarbeitenden-Uebersicht. |
| `/delete_log` | POST | Mitarbeiter + Ereignisse loeschen (per RFID). |
| `/delete_all_logs` | POST | Alle Mitarbeitenden + Events entfernen. |
| `/rfid_protokoll` | GET | Chronologisches Ereignisprotokoll (letzte 100). |
| `/delete_events` | POST | Events loeschen: alles, Jahr (JJJJ) oder Monat (YYYY-MM). |
| `/report` | GET | Berichtseite mit Filterformular und Diagramm. |
| `/report/data` | GET (JSON) | Aggregierte Reportdaten (Zeitraum + Mitarbeiterfilter). |
| `/rfid/reset_today` | POST (JSON) | Buchungen eines Mitarbeiters fuer heute oder komplett leeren. |
| `/rfid` | POST (JSON) | Hauptschnittstelle fuer RFID-Scans; liefert Status + Arbeits-/Pausenzeit. |

## Ablauf eines RFID-Scans
1) JSON senden: `{ "rfid_key": "...", "simulate_time": "HH:MM" }` (simulate_time optional).
2) Mitarbeiter wird gefunden oder automatisch angelegt (`get_or_create_employee`).
3) Tagesereignisse werden geladen, letztes Ereignis bestimmt den Folgestatus (IN -> OUT, sonst OUT -> IN). BREAK_START/BREAK_END und das historische BREAK-Toggle werden unterstuetzt.
4) Info-Text je nach Uhrzeit: frueh (04:30-07:59) positives Feedback, spaet (08:01-17:00) Warnung beim ersten spaeten IN, sonst Standardmeldung; Feierabend-Hinweis nachmittags.
5) Ereignis wird gespeichert, danach `calc_work_pause` berechnet Arbeits- und Pausenzeit des Tages (MINUTES_PER_ABSENCE = 480 fuer Spaet-Umrechnung im Bericht).
6) Response enthaelt `status`, `msg`, aktuelles Ereignis (`event`), sowie `work_today` und `pause_today` im Human-Format.

## Berichtlogik
- `build_report_data` iteriert ueber Werktage des gewaehlten Zeitraums, ordnet Events pro Mitarbeiter/Tag und berechnet Arbeits-/Pausenzeit mit `compute_work_and_pause`.
- Tagesstatus: `present` (vollstaendig IN/OUT), `partial` (unvollstaendig, zaehlt als abwesend), `absent` (keine Events), `vacation` (wenn Tag in `vacations` liegt).
- Verspaetungen: Minuten nach 08:00 beim ersten IN; Summe wird zu Abwesenheitstagen umgerechnet (je 480 Minuten = 1 Tag) und zu `effective_absence_days` addiert.
- JSON liefert pro Mitarbeiter Totals (anwesend/abwesend/Urlaub/Spaetminuten) plus Tagesdetails und den Zeitraum.

## Einrichtung & Start
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
`.env` mit DB-Zugang und sicherem `FLASK_SECRET` fuellen. Server hoert lokal auf `http://127.0.0.1:5000` (Debug an, kein Reload auf Windows damit der Pool nicht doppelt startet).

## Bekannte Besonderheiten / TODOs
- Tabelle `vacations` fehlt im SQL-Skript; bei Bedarf mit FK auf `employees` anlegen, damit Urlaube im Bericht erscheinen.
- Zeitregeln (frueh/spaet/Feierabend) sind hart kodiert; konfigurierbare Schwellen waeren sinnvoll.
- `logs`-Tabelle wird aktuell kaum genutzt; Datenhaltung und Loeschlogik ggf. vereinheitlichen.
- Seed-Daten im SQL enthalten doppelte/ungewohnte Events; fuer produktive Nutzung bereinigen.
- Automatisierte Tests/CI fehlen (Pytest/Flake8 empfehlenswert).

## Verzeichnisueberblick
- `app.py` – Flask-App mit Routing, RFID-Logik, Reports und DB-Hilfen.
- `templates/` – HTML-Views (Kiosk, Registrierung, Mitarbeitenden, RFID-Protokoll, Berichte, Edit-Formular).
- `static/style.css` – Styles fuer Kiosk/Report; Bilder unter `static/images/`.
- `sql/zeiterfassung_database.sql` – Schema + Beispiel-Daten (ohne `vacations`).
- `backup/` – Historische Versionen (nur Entwicklung).
