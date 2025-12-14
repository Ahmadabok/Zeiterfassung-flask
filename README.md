# Zeiterfassung Terminal (RFID)

Flask-basierte Kiosk-App fuer Arbeitszeit und Pausen, angebunden an MySQL und bedienbar per RFID-Reader plus Web-Admin.

## Features
- POST-Endpunkt `/rfid` speichert IN/OUT und Pausen; optional `simulate_time` zum Testen ohne Hardware.
- Kiosk-UI (`/`) zeigt Status, Tageszeiten, Summen fuer Arbeit und Pause.
- Admin-Ansichten `/register`, `/protokolle`, `/rfid-protokoll` fuer Stammdaten und Logs.
- Verbindungspool zu MariaDB/MySQL, Zeitzone Europe/Berlin, `.env` fuer Secrets.

## Projektstruktur
- `app.py` zentrale Flask-App mit Routing, DB-Layer und Berechnungen.
- `templates/` HTML fuer Kiosk, Registrierung und Protokolle.
- `static/` CSS/Assets fuer Frontend.
- `sql/zeiterfassung_database.sql` Schema + Beispieldaten.
- `tools/md_to_docx.py` Helfer fuer Dokumentationsexporte.
- `Screenshots/` optionale Referenzbilder.

## Voraussetzungen
- Python 3.13 (virtuelle Umgebung `.venv` liegt bereit)
- MySQL oder MariaDB mit Schreibrechten
- PowerShell-Befehle immer aus dem Projektstamm ausfuehren

## Einrichtung
```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```
`.env` anpassen:
```env
FLASK_SECRET=<zufallsstring>
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=<user>
MYSQL_PASSWORD=<passwort>
MYSQL_DB=zeiterfassung
```

## Datenbank
Erstbefuellung:
```powershell
mysql -h <host> -u <user> -p < datenbankname > sql\zeiterfassung_database.sql
```
Legt `employees`, `events`, `logs` an und fuellt Demo-Daten.

## Starten
```powershell
python app.py
```
Laeuft lokal auf `http://127.0.0.1:5000/` (Debug an). Zeitzone Europa/Berlin; bei Bedarf in `app.py` aendern.

## Nutzung
- `GET /` Kiosk: Scan des RFID-Schluessels, Rueckmeldung plus Tageswerte.
- `GET /register` Mitarbeiter anlegen oder RFID-Schluessel zuweisen.
- `GET /protokolle` Uebersicht aller Buchungen nach Mitarbeitenden.
- `GET /rfid-protokoll?rfid_key=<id>` Detail-Log eines Tags.
- `POST /rfid` JSON wie `{ "rfid_key": "1234567890", "simulate_time": "08:15" }`.

## Pflege & Tipps
- Syntax-Check: `python -m py_compile app.py`
- Verbindungsthemen: MySQL-Dienst pruefen und Zugangsdaten in `.env` aktualisieren.
- Bei fehlerhaften Daten Tabellen loeschen und SQL-Skript neu einspielen.
