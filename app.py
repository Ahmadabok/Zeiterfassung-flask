# -*- coding: utf-8 -*-
from __future__ import annotations

import os
from collections import defaultdict
from contextlib import contextmanager, closing
from datetime import date, datetime, timedelta

import pytz
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from mysql.connector import pooling

# ------------------ Konfiguration ------------------
load_dotenv()
BASE_TZ = pytz.timezone("Europe/Berlin")

app = Flask(__name__, static_folder="static", template_folder="templates")
# Hinweis: setze FLASK_SECRET in .env fuer echte Deployments
app.secret_key = os.getenv("FLASK_SECRET", "BitteUnbedingtAendern!")

dbconfig = dict(
    host=os.getenv("MYSQL_HOST", "localhost"),
    port=int(os.getenv("MYSQL_PORT", 3306)),
    user=os.getenv("MYSQL_USER", "ahmad"),
    password=os.getenv("MYSQL_PASSWORD", ""),
    database=os.getenv("MYSQL_DB", "zeiterfassung"),
    charset="utf8mb4",
    autocommit=True,  # Inserts sofort sichtbar
)

# DB-Pool (klein halten auf Windows-Dev)
cnx_pool = pooling.MySQLConnectionPool(pool_name="zeit_pool", pool_size=5, **dbconfig)

@contextmanager
def get_db():
    """Liefert eine Verbindung aus dem Pool und schliesst sie danach sicher."""
    conn = cnx_pool.get_connection()
    try:
        yield conn
    finally:
        try:
            conn.close()
        except Exception:
            pass

# ------------------ Konstanten ------------------
IN = "IN"
BREAK = "BREAK"
OUT = "OUT"
BREAK_START = "BREAK_START"
BREAK_END = "BREAK_END"
WORK_START_MINUTES = 8 * 60
MINUTES_PER_ABSENCE = 8 * 60

# Konfigurierbare Schwellen (fuer flexible Zeitregeln, Defaults via .env ueberschreibbar)
def env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default

EARLY_START_MINUTES = env_int("EARLY_START_MINUTES", 4 * 60 + 30)
EARLY_END_MINUTES = env_int("EARLY_END_MINUTES", 7 * 60 + 59)
LATE_START_MINUTES = env_int("LATE_START_MINUTES", WORK_START_MINUTES + 1)
LATE_END_MINUTES = env_int("LATE_END_MINUTES", 17 * 60)
FEIERABEND_START_MINUTES = env_int("FEIERABEND_START_MINUTES", 16 * 60)
LATE_FEIERABEND_START_MINUTES = env_int("LATE_FEIERABEND_START_MINUTES", 17 * 60)
FEIERABEND_END_MINUTES = env_int("FEIERABEND_END_MINUTES", 21 * 60)

# ------------------ Helpers ------------------
def now_berlin() -> datetime:
    return datetime.now(BASE_TZ)

def aware_to_naive_local(dt: datetime) -> datetime:
    """Konvertiert Aware-Datetime nach naiv (fuer MariaDB)."""
    return dt.replace(tzinfo=None) if dt.tzinfo is not None else dt

def td_human(td: timedelta) -> str:
    s = int(td.total_seconds())
    h, r = divmod(s, 3600)
    m = r // 60
    return f"{h}h {m:02d}min"

def ensure_datetime(value) -> datetime | None:
    """Wandelt DB-Werte verlaesslich in naive datetime-Objekte um."""
    if isinstance(value, datetime):
        return value.replace(tzinfo=None)
    if value is None:
        return None
    text = str(value)
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%S.%f%z",
    ]
    for fmt in formats:
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed.replace(tzinfo=None)
        except ValueError:
            continue
    return None

def normalize_event_type(raw: str | None) -> str:
    label = (raw or "").strip().upper()
    if label in {"IN", "CHECK_IN"}:
        return IN
    if label in {"OUT", "CHECK_OUT"}:
        return OUT
    if label in {"BREAK_START", "PAUSE_START"}:
        return BREAK_START
    if label in {"BREAK_END", "PAUSE_END"}:
        return BREAK_END
    if label in {"BREAK", "PAUSE"}:
        return BREAK
    return label

def iter_workdays(start_date: date, end_date: date):
    current = start_date
    while current <= end_date:
        if current.weekday() < 5:
            yield current
        current += timedelta(days=1)

def human_time(ts: datetime | None) -> str:
    return ts.strftime("%H:%M") if ts else "-"

def parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None

def current_month_range(ref: date | None = None) -> tuple[date, date]:
    base = ref or now_berlin().date()
    start = base.replace(day=1)
    if start.month == 12:
        next_month = date(start.year + 1, 1, 1)
    else:
        next_month = date(start.year, start.month + 1, 1)
    end = next_month - timedelta(days=1)
    return start, end

def compute_work_and_pause(events: list[tuple[datetime, str]]) -> tuple[timedelta, timedelta]:
    """
    Erwartet sortierte Events (timestamp, normalized type) und liefert kumulierte
    Arbeits- und Pausenzeit. Unterstuetzt BREAK_START/BREAK_END und BREAK als Toggle.
    """
    work_total = timedelta()
    pause_total = timedelta()
    work_start: datetime | None = None
    break_start: datetime | None = None
    expecting_break_end = False

    for ts, etype in events:
        if etype == IN:
            if break_start:
                pause_total += ts - break_start
                break_start = None
                expecting_break_end = False
            if work_start is None:
                work_start = ts

        elif etype == BREAK_START:
            if work_start:
                work_total += ts - work_start
                work_start = None
            if break_start is None:
                break_start = ts
                expecting_break_end = True

        elif etype == BREAK_END:
            if break_start:
                pause_total += ts - break_start
                break_start = None
            if work_start is None:
                work_start = ts
            expecting_break_end = False

        elif etype == BREAK:
            if expecting_break_end:
                if break_start:
                    pause_total += ts - break_start
                    break_start = None
                if work_start is None:
                    work_start = ts
                expecting_break_end = False
            else:
                if work_start:
                    work_total += ts - work_start
                    work_start = None
                break_start = ts
                expecting_break_end = True

        elif etype == OUT:
            if work_start:
                work_total += ts - work_start
                work_start = None
            if break_start:
                pause_total += ts - break_start
                break_start = None
            expecting_break_end = False

    return work_total, pause_total

def get_or_create_employee(rfid_key: str) -> int:
    """Gibt die employee_id zu einem RFID zurueck, legt ggf. automatisch an."""
    with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
        cur.execute("SELECT id FROM employees WHERE rfid_key=%s", (rfid_key,))
        row = cur.fetchone()
        if row:
            return row["id"]
        cur.execute(
            "INSERT INTO employees (name, rfid_key) VALUES (%s, %s)",
            (f"Mitarbeiter {rfid_key[-4:]}", rfid_key),
        )
        return cur.lastrowid

def find_employee_id(rfid_key: str) -> int | None:
    """Liefert die employee_id zu einem RFID, ohne automatisch anzulegen."""
    with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
        cur.execute("SELECT id FROM employees WHERE rfid_key=%s", (rfid_key,))
        row = cur.fetchone()
        return row["id"] if row else None

def calc_work_pause(emp_id: int, day: str) -> tuple[timedelta, timedelta]:
    """
    Berechnet Arbeits- und Pausenzeit fuer einen Tag anhand der Sequenz
    IN -> BREAK -> IN/OUT. (Dein vereinfachtes BREAK-Modell)
    """
    with get_db() as conn, closing(conn.cursor()) as cur:
        cur.execute(
            """
            SELECT event_type, timestamp
            FROM events
            WHERE employee_id=%s AND DATE(timestamp)=%s
            ORDER BY timestamp
            """,
            (emp_id, day),
        )
        rows = cur.fetchall()

    normalized: list[tuple[datetime, str]] = []
    for etype_raw, ts_raw in rows:
        ts_dt = ensure_datetime(ts_raw)
        etype = normalize_event_type(etype_raw)
        if ts_dt is None or not etype:
            continue
        normalized.append((ts_dt, etype))

    normalized.sort(key=lambda item: item[0])
    return compute_work_and_pause(normalized)

def load_employee_directory(employee_id: int | None = None) -> list[dict]:
    query = "SELECT id, name, rfid_key FROM employees"
    params: tuple = ()
    if employee_id:
        query += " WHERE id=%s"
        params = (employee_id,)
    query += " ORDER BY name"

    with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
        cur.execute(query, params)
        return cur.fetchall()

def load_events_grouped(start_date: date, end_date: date, employee_id: int | None = None):
    events_map: dict[int, dict[date, list[tuple[datetime, str]]]] = defaultdict(lambda: defaultdict(list))

    query = """
        SELECT employee_id, timestamp, event_type
        FROM events
        WHERE DATE(timestamp) BETWEEN %s AND %s
    """
    params: list = [start_date, end_date]
    if employee_id:
        query += " AND employee_id = %s"
        params.append(employee_id)
    query += " ORDER BY employee_id, timestamp"

    with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
        cur.execute(query, tuple(params))
        for row in cur:
            ts = ensure_datetime(row["timestamp"])
            etype = normalize_event_type(row["event_type"])
            emp_id = row["employee_id"]
            if ts is None or not etype or emp_id is None:
                continue
            events_map[int(emp_id)][ts.date()].append((ts, etype))

    # Sort events within each day for deterministic processing
    for emp_events in events_map.values():
        for day_events in emp_events.values():
            day_events.sort(key=lambda item: item[0])

    return events_map

def load_vacations_map(start_date: date, end_date: date) -> dict[int, set[date]]:
    vacations: dict[int, set[date]] = defaultdict(set)
    query = """
        SELECT employee_id, date_from, date_to
        FROM vacations
        WHERE date_to >= %s AND date_from <= %s
    """
    with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
        cur.execute(query, (start_date, end_date))
        for row in cur:
            emp_id = row["employee_id"]
            date_from = row["date_from"]
            date_to = row["date_to"]
            if emp_id is None or date_from is None or date_to is None:
                continue
            current = max(date_from, start_date)
            last = min(date_to, end_date)
            while current <= last:
                if current.weekday() < 5:
                    vacations[int(emp_id)].add(current)
                current += timedelta(days=1)
    return vacations

def build_report_data(start_date: date, end_date: date, employee_id: int | None = None) -> dict:
    employees = load_employee_directory(employee_id)
    events_map = load_events_grouped(start_date, end_date, employee_id if employee_id else None)
    vacations_map = load_vacations_map(start_date, end_date)

    employees_data: list[dict] = []

    for emp in employees:
        emp_id = emp["id"]
        days_details: list[dict] = []
        present_days = 0
        absent_days = 0
        vacation_days = 0
        late_minutes_total = 0

        for day in iter_workdays(start_date, end_date):
            vacation_days_set = vacations_map.get(emp_id, set())
            if day in vacation_days_set:
                vacation_days += 1
                days_details.append(
                    {
                        "date": day.isoformat(),
                        "status": "vacation",
                        "first_in": "-",
                        "last_out": "-",
                        "work_minutes": 0,
                        "pause_minutes": 0,
                        "work_human": "0h 00min",
                        "pause_human": "0h 00min",
                        "late_minutes": 0,
                    }
                )
                continue

            day_events = events_map.get(emp_id, {}).get(day, [])
            if day_events:
                work_td, pause_td = compute_work_and_pause(day_events)
                first_in = next((ts for ts, etype in day_events if etype == IN), None)
                last_out = next((ts for ts, etype in reversed(day_events) if etype == OUT), None)
                has_full_cycle = first_in is not None and last_out is not None and first_in <= last_out
                status = "present" if has_full_cycle else "partial"
                if status == "present":
                    present_days += 1
                else:
                    absent_days += 1  # partial zaehlt als abwesend laut Vorgabe

                late_minutes = 0
                if first_in:
                    minutes_since_midnight = first_in.hour * 60 + first_in.minute
                    late_minutes = max(0, minutes_since_midnight - WORK_START_MINUTES)
                    late_minutes_total += late_minutes
            else:
                work_td = timedelta()
                pause_td = timedelta()
                first_in = None
                last_out = None
                status = "absent"
                late_minutes = 0
                absent_days += 1

            days_details.append(
                {
                    "date": day.isoformat(),
                    "status": status,
                    "first_in": human_time(first_in),
                    "last_out": human_time(last_out),
                    "work_minutes": int(work_td.total_seconds() // 60),
                    "pause_minutes": int(pause_td.total_seconds() // 60),
                    "work_human": td_human(work_td),
                    "pause_human": td_human(pause_td),
                    "late_minutes": late_minutes,
                }
            )

        late_equiv_days = late_minutes_total // MINUTES_PER_ABSENCE
        effective_absence = absent_days + late_equiv_days

        employees_data.append(
            {
                "id": emp_id,
                "name": emp["name"],
                "rfid_key": emp["rfid_key"],
                "totals": {
                    "present_days": present_days,
                    "absent_days": absent_days,
                    "vacation_days": vacation_days,
                    "late_minutes": late_minutes_total,
                    "late_human": td_human(timedelta(minutes=late_minutes_total)),
                    "late_equivalent_days": late_equiv_days,
                    "effective_absence_days": effective_absence,
                },
                "days": days_details,
            }
        )

    return {
        "range": {
            "start": start_date.isoformat(),
            "end": end_date.isoformat(),
        },
        "employees": employees_data,
    }

# ------------------ Routen ------------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/health")
def health():
    return {"status": "ok", "time": now_berlin().isoformat()}

@app.route("/dbcheck")
def dbcheck():
    try:
        with get_db() as conn, closing(conn.cursor()) as cur:
            cur.execute("SELECT 1")
            row = cur.fetchone()
        return {"db": "ok", "result": row[0] if row else None}
    except Exception as e:
        return {"db": "error", "msg": str(e)}, 500

# ------------------ Registrierung ------------------
@app.route("/register")
def register():
    return render_template("register.html")

@app.route("/register", methods=["POST"])
def register_submit():
    try:
        name = request.form.get("name", "").strip()
        rfid = request.form.get("rfid", "").strip()
        beruf = request.form.get("beruf", "").strip()
        email = request.form.get("email", "").strip()

        if not name or not rfid:
            flash("Name und RFID-Code sind erforderlich!", "danger")
            return redirect(url_for("register"))

        with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
            # RFID doppelt?
            cur.execute("SELECT id FROM employees WHERE rfid_key=%s", (rfid,))
            if cur.fetchone():
                flash("RFID-Code bereits registriert!", "danger")
                return redirect(url_for("register"))

            # Anlegen
            cur.execute(
                "INSERT INTO employees (name, rfid_key, beruf, email, created_at) "
                "VALUES (%s, %s, %s, %s, %s)",
                (name, rfid, beruf or None, email or None, aware_to_naive_local(now_berlin())),
            )

        flash(f"Mitarbeiter '{name}' erfolgreich registriert!", "success")
        return redirect(url_for("index"))

    except Exception as e:
        flash(f"Fehler bei der Registrierung: {str(e)}", "danger")
        return redirect(url_for("register"))

# ------------------ Mitarbeiter-Protokolle ------------------
@app.route("/protokolle")
def protokolle():
    try:
        with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute(
                """
                SELECT id, name, rfid_key, beruf, email, created_at
                FROM employees
                ORDER BY created_at DESC
                """
            )
            logs = cur.fetchall()
        return render_template("protokolle.html", logs=logs)
    except Exception as e:
        flash(f"Fehler beim Laden der Protokolle: {str(e)}", "danger")
        return render_template("protokolle.html", logs=[])

@app.route("/delete_log", methods=["POST"])
def delete_log():
    try:
        rfid_key = request.form.get("rfid_key")
        if rfid_key:
            with get_db() as conn, closing(conn.cursor()) as cur:
                # erst Events, dann Mitarbeiter loeschen
                cur.execute(
                    "DELETE FROM events WHERE employee_id = (SELECT id FROM employees WHERE rfid_key=%s)",
                    (rfid_key,),
                )
                cur.execute("DELETE FROM employees WHERE rfid_key=%s", (rfid_key,))
            flash("Eintrag erfolgreich geloescht!", "success")
        else:
            flash("RFID-Key fehlt!", "danger")
    except Exception as e:
        flash(f"Fehler beim Loeschen: {str(e)}", "danger")
    return redirect(url_for("protokolle"))

@app.route("/delete_all_logs", methods=["POST"])
def delete_all_logs():
    try:
        with get_db() as conn, closing(conn.cursor()) as cur:
            cur.execute("DELETE FROM events")
            cur.execute("DELETE FROM employees")
        flash("Alle Protokolle erfolgreich geloescht!", "success")
    except Exception as e:
        flash(f"Fehler beim Loeschen aller Protokolle: {str(e)}", "danger")
    return redirect(url_for("protokolle"))



@app.route("/employee/<int:emp_id>/edit")
def edit_employee(emp_id: int):
    try:
        with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute(
                "SELECT id, name, rfid_key, beruf, email FROM employees WHERE id=%s",
                (emp_id,),
            )
            employee = cur.fetchone()
        if not employee:
            flash("Mitarbeiter nicht gefunden.", "danger")
            return redirect(url_for("protokolle"))
        return render_template("edit_employee.html", employee=employee)
    except Exception as e:
        flash(f"Fehler beim Laden des Datensatzes: {str(e)}", "danger")
        return redirect(url_for("protokolle"))


@app.route("/employee/<int:emp_id>/edit", methods=["POST"])
def update_employee(emp_id: int):
    name = request.form.get("name", "").strip()
    rfid = request.form.get("rfid", "").strip()
    beruf = (request.form.get("beruf") or "").strip() or None
    email = (request.form.get("email") or "").strip() or None

    if not name or not rfid:
        flash("Name und RFID-Code sind erforderlich!", "danger")
        return redirect(url_for("edit_employee", emp_id=emp_id))

    try:
        with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute("SELECT id FROM employees WHERE id=%s", (emp_id,))
            if not cur.fetchone():
                flash("Mitarbeiter nicht gefunden.", "danger")
                return redirect(url_for("protokolle"))

            cur.execute(
                "SELECT id FROM employees WHERE rfid_key=%s AND id<>%s",
                (rfid, emp_id),
            )
            if cur.fetchone():
                flash("RFID-Code wird bereits von einem anderen Mitarbeiter verwendet!", "danger")
                return redirect(url_for("edit_employee", emp_id=emp_id))

            cur.execute(
                "UPDATE employees SET name=%s, rfid_key=%s, beruf=%s, email=%s WHERE id=%s",
                (name, rfid, beruf, email, emp_id),
            )
        flash("Mitarbeiterdaten wurden aktualisiert.", "success")
        return redirect(url_for("protokolle"))
    except Exception as e:
        flash(f"Aktualisierung fehlgeschlagen: {str(e)}", "danger")
        return redirect(url_for("edit_employee", emp_id=emp_id))
# ------------------ RFID-Protokolle ------------------
@app.route("/rfid_protokoll")
def rfid_protokoll():
    try:
        with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute(
                """
                SELECT e.timestamp, e.event_type, emp.name, emp.rfid_key
                FROM events e
                JOIN employees emp ON e.employee_id = emp.id
                ORDER BY e.timestamp DESC
                LIMIT 100
                """
            )
            events = cur.fetchall()
        return render_template("rfid_protokoll.html", events=events)
    except Exception as e:
        flash(f"Fehler beim Laden der RFID-Protokolle: {str(e)}", "danger")
        return render_template("rfid_protokoll.html", events=[])

@app.route("/delete_events", methods=["POST"])
def delete_events():
    """
    Ereignisse loeschen: komplett, nach Jahr (JJJJ) oder Monat (YYYY-MM).
    Wird von rfid_protokoll.html aufgerufen.
    """
    scope = (request.form.get("scope") or "").strip()

    try:
        with get_db() as conn, closing(conn.cursor()) as cur:
            if scope == "all":
                cur.execute("DELETE FROM events")
                flash("Alle Ereignisse wurden geloescht.", "success")

            elif scope == "year":
                year = (request.form.get("year") or "").strip()
                if not (year.isdigit() and len(year) == 4):
                    flash("Ungueltiges Jahr. Bitte JJJJ eingeben.", "danger")
                else:
                    cur.execute("DELETE FROM events WHERE YEAR(timestamp) = %s", (year,))
                    flash(f"Ereignisse aus dem Jahr {year} wurden geloescht.", "success")

            elif scope == "month":
                ym = (request.form.get("month") or "").strip()  # erwartet 'YYYY-MM'
                if len(ym) == 7 and ym[4] == "-" and ym[:4].isdigit() and ym[5:7].isdigit():
                    cur.execute("DELETE FROM events WHERE DATE_FORMAT(timestamp, '%Y-%m') = %s", (ym,))
                    flash(f"Ereignisse aus {ym} wurden geloescht.", "success")
                else:
                    flash("Ungueltiges Monatsformat. Bitte YYYY-MM eingeben.", "danger")

            else:
                flash("Ungueltiger Loeschbereich.", "danger")

    except Exception as e:
        flash(f"Fehler beim Loeschen: {str(e)}", "danger")

    return redirect(url_for("rfid_protokoll"))

# ------------------ Reporte ------------------
@app.route("/report")
def report():
    default_start, default_end = current_month_range()
    employees = load_employee_directory()
    return render_template(
        "report.html",
        employees=employees,
        default_start=default_start.isoformat(),
        default_end=default_end.isoformat(),
    )

@app.route("/report/data")
def report_data():
    start_param = request.args.get("start")
    end_param = request.args.get("end")
    employee_param = request.args.get("employee_id")

    start_date = parse_date(start_param) if start_param else None
    end_date = parse_date(end_param) if end_param else None

    if not start_date or not end_date:
        start_date, end_date = current_month_range()

    if end_date < start_date:
        start_date, end_date = end_date, start_date

    employee_id = None
    if employee_param:
        try:
            employee_id = int(employee_param)
        except ValueError:
            return jsonify({"error": "employee_id muss numerisch sein"}), 400

    data = build_report_data(start_date, end_date, employee_id)
    return jsonify(data)

# ------------------ RFID-Ereignis (Kiosk) ------------------
@app.route("/rfid/reset_today", methods=["POST"])
def rfid_reset_today():
    data = request.get_json(silent=True) or {}
    rfid_key = (data.get("rfid_key") or "").strip()
    scope = (data.get("scope") or "today").strip().lower()

    if not rfid_key:
        return jsonify(status="error", msg="rfid_key fehlt"), 400

    emp_id = find_employee_id(rfid_key)
    if emp_id is None:
        return jsonify(
            status="ok",
            cleared=0,
            msg="Keine Buchungen vorhanden - alles sauber.",
        )

    today = now_berlin().strftime("%Y-%m-%d")

    if scope == "all":
        sql = "DELETE FROM events WHERE employee_id=%s"
        params = (emp_id,)
        scope_msg = "gesamten Verlauf"
    else:
        sql = "DELETE FROM events WHERE employee_id=%s AND DATE(timestamp)=%s"
        params = (emp_id, today)
        scope_msg = "heutigen Tag"

    try:
        with get_db() as conn, closing(conn.cursor()) as cur:
            cur.execute(sql, params)
            cleared = cur.rowcount or 0
    except Exception as e:
        return jsonify(status="error", msg=f"Reset fehlgeschlagen: {str(e)}"), 500

    return jsonify(
        status="ok",
        cleared=int(cleared),
        msg=f"Reset fuer {scope_msg} erledigt ({cleared} Buchungen entfernt).",
    )


@app.route("/rfid", methods=["POST"])
def rfid_event():
    data = request.get_json(silent=True) or {}
    rfid_key = (data.get("rfid_key") or "").strip()
    simulate_time = (data.get("simulate_time") or "").strip()

    if not rfid_key:
        return jsonify(status="error", msg="rfid_key fehlt"), 400

    try:
        # Zeit bestimmen (optional simuliert)
        now = now_berlin()
        if simulate_time:
            try:
                hh, mm = map(int, simulate_time.split(":"))
                now = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
            except Exception:
                return jsonify(status="error", msg="simulate_time ungueltig (HH:MM)"), 400

        today = now.strftime("%Y-%m-%d")

        emp_id = get_or_create_employee(rfid_key)

        # Tagesereignisse in Python laden (einmal pro Scan)
        with get_db() as conn, closing(conn.cursor(dictionary=True)) as cur:
            cur.execute(
                """
                SELECT event_type, timestamp
                FROM events
                WHERE employee_id=%s AND DATE(timestamp)=%s
                ORDER BY timestamp
                """,
                (emp_id, today),
            )
            events_today = cur.fetchall()

        def minutes_from_ts(ts: datetime) -> int:
            if isinstance(ts, datetime):
                return ts.hour * 60 + ts.minute
            try:
                parsed = datetime.strptime(str(ts), '%Y-%m-%d %H:%M:%S')
                return parsed.hour * 60 + parsed.minute
            except Exception:
                return -1

        last_event = events_today[-1] if events_today else None
        last_event_type = last_event["event_type"] if last_event else None

        def normalize_state(etype: str | None) -> str:
            if etype is None:
                return OUT
            normalized = str(etype).strip().upper()
            return IN if normalized == IN else OUT

        previous_state = normalize_state(last_event_type)

        now_minutes = now.hour * 60 + now.minute

        insert_event = True

        if previous_state == IN:
            event_type = OUT
            if LATE_FEIERABEND_START_MINUTES <= now_minutes <= FEIERABEND_END_MINUTES:
                msg = (
                    "Sch&ouml;nen Feierabend!<br>"
                )
            elif FEIERABEND_START_MINUTES <= now_minutes < LATE_FEIERABEND_START_MINUTES:
                msg = (
                    "Sie wurden abgemeldet.<br>"
                )
            else:
                msg = (
                    "Sie wurden abgemeldet.<br>"
                )
        else:
            event_type = IN
            default_msg = (
                "Sie wurden angemeldet.<br>"
            )
            if EARLY_START_MINUTES <= now_minutes <= EARLY_END_MINUTES:
                early_count = 0
                for ev in events_today:
                    event_type_today = (ev.get("event_type") or "").strip().upper()
                    if event_type_today != IN:
                        continue
                    minutes = minutes_from_ts(ev.get("timestamp"))
                    if minutes == -1:
                        continue
                    if EARLY_START_MINUTES <= minutes <= EARLY_END_MINUTES:
                        early_count += 1
                if early_count == 0:
                    msg = (
                        "Sch&ouml;n, dass Sie da p&uuml;nktlich sind! &#128077;<br>"
                    )
                else:
                    msg = default_msg
            elif LATE_START_MINUTES <= now_minutes <= LATE_END_MINUTES:
                late_count = 0
                for ev in events_today:
                    event_type_today = (ev.get("event_type") or "").strip().upper()
                    if event_type_today != IN:
                        continue
                    minutes = minutes_from_ts(ev.get("timestamp"))
                    if minutes == -1:
                        continue
                    if LATE_START_MINUTES <= minutes <= LATE_END_MINUTES:
                        late_count += 1
                if late_count == 0:
                    msg = (
                        "<span style='color:#c0392b;'>Sie sind zu sp&auml;t gekommen, seien Sie bitte n&auml;chstes Mal p&uuml;nktlich.</span><br>"
                    )
                else:
                    msg = default_msg
            else:
                msg = default_msg
        # Zeitstempel fuer DB (naiv)
        ts_db = aware_to_naive_local(now)

        # Event speichern
        if insert_event:
            with get_db() as conn, closing(conn.cursor()) as cur:
                cur.execute(
                    "INSERT INTO events (employee_id, timestamp, event_type) VALUES (%s,%s,%s)",
                    (emp_id, ts_db, event_type),
                )

        # Arbeits- und Pausenzeiten berechnen
        work_td, pause_td = calc_work_pause(emp_id, today)

        return jsonify(
            status="ok",
            msg=msg,
            event=event_type,
            work_today=td_human(work_td),
            pause_today=td_human(pause_td),
        )

    except Exception as e:
        return jsonify(status="error", msg=f"Serverfehler: {str(e)}"), 500

# ------------------ Start ------------------
if __name__ == "__main__":
    # use_reloader=False: vermeidet doppeltes Initialisieren des Pools auf Windows
    app.run(debug=True, use_reloader=False, host="127.0.0.1", port=5000)






