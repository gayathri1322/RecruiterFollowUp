"""SQLite persistence and repository functions."""
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

from .logic import validate_candidate, validate_reminder

DEFAULT_DB = Path(__file__).resolve().parent.parent / "recruiter_followup.db"


@contextmanager
def connection(db_path=DEFAULT_DB):
    conn = sqlite3.connect(str(db_path), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def initialize_db(db_path=DEFAULT_DB, seed=True):
    with connection(db_path) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS app_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL DEFAULT '',
                role TEXT NOT NULL,
                stage TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                candidate_id INTEGER NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
                due_date TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT '',
                completed INTEGER NOT NULL DEFAULT 0 CHECK(completed IN (0,1)),
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
        """)
        already_seeded = conn.execute("SELECT 1 FROM app_meta WHERE key='sample_data_seeded'").fetchone()
        if seed and not already_seeded:
            conn.executemany(
                "INSERT INTO candidates(name,email,role,stage) VALUES(?,?,?,?)",
                [
                    ("Demo Candidate 01", "demo01@example.com", "Product Designer", "Interviewed"),
                    ("Demo Candidate 02", "demo02@example.com", "Data Analyst", "Screened"),
                    ("Demo Candidate 03", "demo03@example.com", "Backend Engineer", "Offered"),
                    ("Demo Candidate 04", "demo04@example.com", "Product Manager", "Applied"),
                    ("Demo Candidate 05", "demo05@example.com", "UX Researcher", "Hired"),
                    ("Demo Candidate 06", "demo06@example.com", "QA Engineer", "Rejected"),
                ],
            )
            candidate_ids = {r["name"]: r["id"] for r in conn.execute("SELECT id,name FROM candidates")}
            conn.executemany(
                "INSERT INTO reminders(candidate_id,due_date,note) VALUES(?,?,?)",
                [(candidate_ids["Demo Candidate 01"], (date.today() + timedelta(days=2)).isoformat(), "Share interview feedback"),
                 (candidate_ids["Demo Candidate 02"], (date.today() - timedelta(days=2)).isoformat(), "Send screening recap"),
                 (candidate_ids["Demo Candidate 03"], (date.today() + timedelta(days=7)).isoformat(), "Check in on offer")],
            )
            conn.execute("INSERT INTO app_meta(key,value) VALUES('sample_data_seeded','1')")


def list_candidates(db_path=DEFAULT_DB, query="", stage="All"):
    sql = "SELECT * FROM candidates WHERE 1=1"
    args = []
    if query.strip():
        pattern = f"%{query.strip()}%"
        sql += " AND (name LIKE ? OR email LIKE ? OR role LIKE ?)"
        args.extend([pattern] * 3)
    if stage != "All":
        sql += " AND stage = ?"
        args.append(stage)
    sql += " ORDER BY updated_at DESC, name COLLATE NOCASE"
    with connection(db_path) as conn:
        return [dict(r) for r in conn.execute(sql, args)]


def get_candidate(candidate_id, db_path=DEFAULT_DB):
    with connection(db_path) as conn:
        row = conn.execute("SELECT * FROM candidates WHERE id=?", (candidate_id,)).fetchone()
        return dict(row) if row else None


def add_candidate(name, email, role, stage, db_path=DEFAULT_DB):
    vals = validate_candidate(name, email, role, stage)
    with connection(db_path) as conn:
        cur = conn.execute("INSERT INTO candidates(name,email,role,stage) VALUES(?,?,?,?)", vals)
        return cur.lastrowid


def update_candidate(candidate_id, name, email, role, stage, db_path=DEFAULT_DB):
    vals = validate_candidate(name, email, role, stage)
    with connection(db_path) as conn:
        cur = conn.execute("UPDATE candidates SET name=?,email=?,role=?,stage=?,updated_at=datetime('now') WHERE id=?", (*vals, candidate_id))
        if cur.rowcount == 0:
            raise ValueError("Candidate was not found.")


def delete_candidate(candidate_id, db_path=DEFAULT_DB):
    with connection(db_path) as conn:
        conn.execute("DELETE FROM candidates WHERE id=?", (candidate_id,))


def add_reminder(candidate_id, due_date, note="", db_path=DEFAULT_DB):
    due, note = validate_reminder(due_date, note)
    with connection(db_path) as conn:
        if not conn.execute("SELECT 1 FROM candidates WHERE id=?", (candidate_id,)).fetchone():
            raise ValueError("Choose an existing candidate.")
        cur = conn.execute("INSERT INTO reminders(candidate_id,due_date,note) VALUES(?,?,?)", (candidate_id, due, note))
        return cur.lastrowid


def list_reminders(db_path=DEFAULT_DB, status=None):
    sql = "SELECT r.*, c.name, c.role, c.stage, c.email FROM reminders r JOIN candidates c ON c.id=r.candidate_id"
    if status == "open":
        sql += " WHERE r.completed=0"
    sql += " ORDER BY r.due_date, r.id"
    with connection(db_path) as conn:
        return [dict(r) for r in conn.execute(sql)]


def mark_reminder_complete(reminder_id, completed=True, db_path=DEFAULT_DB):
    with connection(db_path) as conn:
        cur = conn.execute("UPDATE reminders SET completed=? WHERE id=?", (int(completed), reminder_id))
        if cur.rowcount == 0:
            raise ValueError("Reminder was not found.")
