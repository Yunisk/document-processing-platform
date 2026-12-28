import sqlite3
from uuid import uuid4
import uuid

import pytest

import database
from models import File

@pytest.fixture
def conn(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "db_path", tmp_path / "test.db")
    database.init_db()
    db_gen = database.get_db_conn()
    try:
        yield next(db_gen)
    finally:
        db_gen.close()



def test_insert_then_get(conn):
    file = File(id=str(uuid4()), filename="contacts.csv", status="pending")
    database.insert_job(conn, file)
    assert database.get_job(conn, file.id) == file.model_dump()


def test_get_unknown_id_returns_none(conn):
    random_uuid = str(uuid.uuid4())
    assert database.get_job(conn, random_uuid) is None


def test_duplicate_id_raises(conn):
    same_file_id = str(uuid4())
    file_one = File(id = same_file_id, filename = "same_file", status = "pending")
    database.insert_job(conn, file_one)
    
    file_two = File(id = same_file_id, filename = "diff_file", status = "pending")
    with pytest.raises(sqlite3.IntegrityError):
        
        database.insert_job(conn, file_two)