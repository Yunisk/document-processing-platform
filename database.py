import sqlite3
from models import File
import os
from pathlib import Path

db_path = Path(os.getenv("DB_PATH", "app_data.db"))

def init_db():
    conn = sqlite3.connect(db_path)
    with conn:

        conn.execute("Pragma journal_mode = WAL")

        schema = """
        CREATE TABLE IF NOT EXISTS jobs (
        id VARCHAR PRIMARY KEY NOT NULL CHECK(length(id) == 36),
        filename TEXT NOT NULL,
        text TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL,
        summary TEXT
        );
        """

        conn.executescript(schema)
    conn.close()


def get_db_conn():
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def insert_job(conn: sqlite3.Connection, file: File):

    insert_query = "INSERT INTO jobs (id, filename, text, status) VALUES (?, ?, ?, ?)"

    with conn:
        conn.execute(insert_query, (file.id, file.filename, file.text, file.status))


def get_job(conn: sqlite3.Connection, job_id: str):

    get_query = "SELECT id, filename, text, status, summary FROM jobs where id = ?"

    returned_row = conn.execute(get_query, (job_id,)).fetchone()

    return dict(returned_row) if returned_row else None


def save_summary(conn: sqlite3.Connection, job_id: str, status:str, summary: str | None = None):
    update_query = "UPDATE jobs SET status = ?, summary = ? WHERE id =?"

    with conn:
        conn.execute(update_query, (status, summary, job_id))
